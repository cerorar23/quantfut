"""Liquidación de las patas y tickets del parley v2 (fútbol, tenis y NBA).

* Fútbol: las mismas reglas que el parley actual (``escalera_datos.resultado`` contra la hora ORIGINAL
  del partido, nulo a las 48 h si no se jugó).
* Tenis y NBA: la calificación de PropLine (``resolution``) para la casa de la pata; si esa casa no la
  trae, la mayoría de las demás casas; sin acuerdo no se liquida. En tenis, si PropLine aún no calificó
  y pasaron ≥2 h 30 min desde el inicio, consulta como respaldo SportsAPIPro (``Ended``, ``Canceled`` o
  ``Walkover``; en retiradas espera la calificación por casa o revisión manual).
* Ganador de tenis: manda el marcador por sets (SportsAPIPro). PropLine lo ha calificado por juegos totales y ha dado
  «push», imposible en un ganador (auditoría del 24-dic-2026: 2 de 2 comprobados eran falsos). Su «push» se ignora, su
  calificación sola vale a las ``ESPERA_SETS`` del inicio, y si las dos fuentes se contradicen no se liquida.
* Sin calificación, vale el marcador final o el box score que PropLine ya archivó (``propline_marcador``): NBA entera y
  tenis cuando el ganador no admite duda.
* Pasadas ``MARGEN_SIN_RESULTADO`` sin resultado avisa por Telegram. A los ``CIERRE_SIN_RESULTADO`` (ninguna fuente lo
  traerá ya: retiradas, partidos que PropLine da por expirados o fuentes que se contradicen) la pata se cierra nula con
  fuente ``sin_resultado`` y el boleto entero es ``nulo``: no cuenta como ganado ni como perdido.
* Un ticket se cierra de inmediato como ``perdido`` en cuanto alguna pata pierde (el resto de patas sigue
  liquidándose por separado); si ninguna pierde, espera a todas y paga las devueltas (push/void) a cuota 1.

Las filas inmutables las escribe esta función; el resolutor de PropLine es puro y se prueba aparte.
"""
from __future__ import annotations

import logging
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Callable

from ..config import settings
from ..db import execute, query
from ..ingest import propline_marcador as pm
from . import parley as pl
from . import picks as pk

log = logging.getLogger(__name__)

MARGEN_SIN_RESULTADO = timedelta(hours=72)
CIERRE_SIN_RESULTADO = timedelta(days=5)
SIN_RESULTADO = "sin_resultado"
ESPERA_SETS = timedelta(hours=12)      # tiempo para que llegue el marcador por sets antes de fiarse solo de PropLine
RESOLUCION = {"won": "win", "win": "win", "lost": "loss", "loss": "loss", "push": "push", "void": "void",
              "cancelled": "void", "refund": "void"}
_CLAVE_PROPLINE = {"h2h": "h2h", "spreads": "spreads", "handicap_games": "spreads", "totals": "totals",
                   "total_games": "totals"}


def _igual(a, b) -> bool:
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return False


def resolver_propline(pata: dict, filas: list[dict]) -> str | None:
    """win / loss / push / void de una pata de tenis o NBA, o None si aún no hay calificación.

    ``pata``: mercado, seleccion, linea, jugador_id, casa y evento (id, sport_key, inicio, local, visitante).
    """
    mercado = pata["mercado"]
    clave = _CLAVE_PROPLINE.get(mercado, mercado)
    evento = pata.get("evento") or []
    local, visitante = (evento[3], evento[4]) if len(evento) >= 5 else (None, None)
    lado = {"home": local, "away": visitante, "over": "Over", "under": "Under"}.get(pata["seleccion"])
    por_casa: dict[str, str] = {}
    for f in filas or []:
        if f.get("market") != clave or f.get("period") is not None or f.get("team") is not None:
            continue
        if f.get("name") != lado or f.get("resolution") is None:
            continue
        if clave == "h2h" and f.get("point") is not None:
            continue
        if clave != "h2h" and not _igual(f.get("point"), pata["linea"]):
            continue
        if pata.get("jugador_id") and str(f.get("player_id")) != str(pata["jugador_id"]):
            continue
        res = RESOLUCION.get(str(f["resolution"]).lower())
        if res:
            por_casa.setdefault(pk.canonical_book(f["bookmaker"]), res)
    propia = por_casa.get(pk.canonical_book(pata["casa"]))
    if propia:
        return propia
    cuentas = Counter(por_casa.values()).most_common(2)
    if cuentas and (len(cuentas) == 1 or cuentas[0][1] > cuentas[1][1]):
        return cuentas[0][0]
    return None


def resultado_pata(pata: dict, now: datetime, filas_propline: list[dict] | None = None,
                   fila_futbol: dict | None = None,
                   resolver_respaldo: Callable[[dict, datetime], str | None] | None = None,
                   marcador: dict | None = None, box: dict | None = None) -> tuple[str, float | None, str] | None:
    """(outcome, valor, fuente) o None si aún no se puede liquidar."""
    if pata["deporte"] == "futbol":
        from . import parley_datos as pd_
        if fila_futbol is None:
            return None
        res = pd_._resultado_pata(dict(fila_futbol, market=pata["mercado"], selection=pata["seleccion"],
                                       line=pata["linea"]), now)
        return None if res is None else (res[0], res[3], "matches")
    outcome = resolver_propline(pata, filas_propline or [])
    directo = pm.calificar(marcador, pata["deporte"], pata["mercado"], pata["seleccion"], pata["linea"])
    if pata["deporte"] == "tenis" and pata["mercado"] == "h2h":
        if directo and outcome in (None, "push", directo):
            return directo, None, "propline_marcador"
        return _ganador_tenis(pata, now, None if outcome == "push" else outcome, resolver_respaldo)
    if outcome:
        return outcome, None, "propline"
    if directo:
        return directo, None, "propline_marcador"
    if pata["deporte"] == "nba":
        prop = pm.calificar_prop(box, pata["mercado"], pata["seleccion"], pata["linea"], pata.get("jugador_id"),
                                 pata.get("jugador"))
        return (prop, None, "propline_box") if prop else None
    if pata["deporte"] == "tenis" and resolver_respaldo is not None:
        respaldo = resolver_respaldo(pata, now)
        if respaldo:
            return respaldo, None, "sportsapipro"
    return None


def _ganador_tenis(pata: dict, now: datetime, propline: str | None,
                   resolver_respaldo: Callable[[dict, datetime], str | None] | None) -> tuple[str, None, str] | None:
    sets = resolver_respaldo(pata, now) if resolver_respaldo is not None else None
    if sets and propline and sets != propline:
        log.error("Parley v2: ganador de tenis contradictorio (sets %s, PropLine %s) en %s", sets, propline, pata.get("evento"))
        return None
    if sets:
        return sets, None, "sportsapipro"
    inicio = pata.get("inicio_utc")
    if propline and (inicio is None or _utc(now) >= _utc(inicio) + ESPERA_SETS):
        return propline, None, "propline"
    return None


def liquidar_ticket(patas: list[tuple[str | None, float]], sin_resultado: bool = False) -> dict | None:
    """[(outcome, cuota)] → {'outcome': ganado|perdido|nulo, 'factor_pago'} o None si aún falta decidir.

    ``sin_resultado``: alguna pata se cerró sin saber qué pasó; el boleto no puede darse por ganado.
    """
    if patas and any(o == "loss" for o, _ in patas):
        return {"outcome": "perdido", "factor_pago": 0.0}
    if sin_resultado and all(o is not None for o, _ in patas):
        return {"outcome": "nulo", "factor_pago": 1.0}
    r = pl.liquidar([(o, p, 0.5) for o, p in patas])
    return None if r is None else {"outcome": r["outcome"], "factor_pago": r["factor_pago"]}


# ------------------------------------------------------------------ base de datos (se parchean en pruebas)
def _pendientes(now: datetime) -> list[dict]:
    return query(
        """SELECT p.pata_id, p.deporte, p.evento_id, p.mercado, p.seleccion, p.linea, p.jugador_id, p.jugador, p.book AS casa,
                  p.inicio_utc, p.evento,
                  m.status, m.kickoff_utc, p.inicio_utc AS kickoff_original, m.home_goals, m.away_goals,
                  m.home_corners, m.away_corners, m.home_yellow, m.away_yellow, m.home_red, m.away_red
           FROM parley_v2_patas p
           LEFT JOIN matches m ON p.deporte = 'futbol' AND m.match_id = p.evento_id
           LEFT JOIN parley_v2_resultados_pata r ON r.pata_id = p.pata_id
           WHERE r.pata_id IS NULL AND p.inicio_utc < %s""", (now,))


def _guardar_pata(pata_id, outcome: str, valor, fuente: str) -> int:
    return execute("""INSERT INTO parley_v2_resultados_pata (pata_id, outcome, valor, fuente)
                      VALUES (%s, %s, %s, %s) ON CONFLICT (pata_id) DO NOTHING""",
                   (pata_id, outcome, valor, fuente)) or 0


def _tickets_pendientes() -> list[dict]:
    return query(
        """SELECT t.ticket_id, p.price, rp.outcome, rp.fuente
           FROM parley_v2_tickets t
           JOIN parley_v2_patas p ON p.ticket_id = t.ticket_id
           LEFT JOIN parley_v2_resultados_pata rp ON rp.pata_id = p.pata_id
           LEFT JOIN parley_v2_resultados r ON r.ticket_id = t.ticket_id
           WHERE r.ticket_id IS NULL ORDER BY t.ticket_id""")


def _guardar_ticket(ticket_id, outcome: str, factor: float) -> int:
    return execute("""INSERT INTO parley_v2_resultados (ticket_id, outcome, factor_pago)
                      VALUES (%s, %s, %s) ON CONFLICT (ticket_id) DO NOTHING""", (ticket_id, outcome, factor)) or 0


def leer_filas_propline(sport: str, evento_id: str, now: datetime) -> list[dict]:
    """Calificación de PropLine desde el archivo compartido (solo en una base con `read_results`)."""
    from ..ingest import propline_shared as ps
    if not hasattr(ps, "read_results"):
        raise RuntimeError("propline_shared de esta base no trae read_results")
    filas, _ = ps.read_results(settings.propline_archive, sport, evento_id, now)
    return filas or []


def leer_marcador(pata: dict, now: datetime) -> tuple[dict | None, dict | None]:
    """(evento con marcador, box score) del archivo compartido; el box solo para props de NBA."""
    from ..ingest import propline_shared as ps
    ev = pm.evento(settings.propline_archive, pata["deporte"], pata["evento_id"], _utc(pata["inicio_utc"]), _utc(now))
    if pata["deporte"] != "nba" or pata["mercado"] not in pm.PROPS:
        return ev, None
    return ev, ps.read_stats(settings.propline_archive, _SPORT["nba"], pata["evento_id"], _utc(now))[0]


_SPORT = {"tenis": "tennis", "nba": "basketball_nba"}


def _utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def _avisar_cerradas(cerradas: list[dict]) -> None:
    if not cerradas:
        return
    from . import telegram as tg
    tg.alert(f"Parley v2: {len(cerradas)} patas cerradas sin resultado tras {CIERRE_SIN_RESULTADO.days} días; sus boletos "
             "sin fallos quedan nulos (ni ganados ni perdidos):\n"
             + "\n".join(f"- {r['deporte']}: evento {r['evento_id']}, inicio {r['inicio_utc']:%Y-%m-%d %H:%M UTC}"
                         for r in cerradas[:8]))


def _alertar_pendientes(sin_calificar: list[dict], respaldo, now: datetime) -> None:
    if not sin_calificar:
        return
    avisables = [r for r in sin_calificar if respaldo.debe_alertar(f"parley_v2:{r['pata_id']}", now)]
    if not avisables:
        return
    from . import telegram as tg
    lineas = []
    for r in avisables[:5]:
        ev = r.get("evento") or []
        partido = f"{ev[3]} vs {ev[4]}" if len(ev) >= 5 else f"evento {r['evento_id']}"
        lineas.append(f"- {r['deporte']}: {partido} ({r['evento_id']}, inicio {r['inicio_utc']:%Y-%m-%d %H:%M UTC})")
    extra = f"\n(+{len(avisables) - 5} más)" if len(avisables) > 5 else ""
    tg.alert("Parley v2: patas >72h sin resultado o con fuentes que se contradicen (NO anuladas):\n"
             + "\n".join(lineas) + extra)


def liquidar_pendientes(now: datetime | None = None,
                        leer_filas: Callable[[str, str, datetime], list[dict]] = leer_filas_propline,
                        resolver_respaldo: Callable[[dict, datetime], str | None] | None = None,
                        marcador: Callable[[dict, datetime], tuple[dict | None, dict | None]] = leer_marcador) -> dict:
    """Liquida las patas con resultado y luego los tickets completos o ya perdidos. Idempotente."""
    from ..ingest import tenis_resultados as tr
    now = now or datetime.now(timezone.utc)
    now_utc = _utc(now)
    n_patas = 0
    sin_calificar: list[dict] = []
    cerradas: list[dict] = []
    with tr.RespaldoTenis() as respaldo:
        fn_respaldo = resolver_respaldo or respaldo.resolver_pata
        for r in _pendientes(now):
            pata = {"deporte": r["deporte"], "mercado": r["mercado"], "seleccion": r["seleccion"], "linea": r["linea"],
                    "jugador_id": r["jugador_id"], "jugador": r.get("jugador"), "casa": r["casa"],
                    "inicio_utc": r["inicio_utc"], "evento": r["evento"], "evento_id": r["evento_id"]}
            try:
                if r["deporte"] == "futbol":
                    res = resultado_pata(pata, now, fila_futbol=r)
                else:
                    ev, box = marcador(pata, now)
                    res = resultado_pata(pata, now, filas_propline=leer_filas(_SPORT[r["deporte"]], r["evento_id"], now),
                                         resolver_respaldo=fn_respaldo, marcador=ev, box=box)
            except Exception:                      # un evento sin archivo no debe frenar a los demás
                log.exception("Parley v2: no se pudo liquidar la pata %s", r["pata_id"])
                continue
            if res is not None:
                n_patas += _guardar_pata(r["pata_id"], *res)
            elif _utc(r["inicio_utc"]) < now_utc - CIERRE_SIN_RESULTADO:
                if _guardar_pata(r["pata_id"], "void", None, SIN_RESULTADO):
                    n_patas += 1
                    cerradas.append(r)
            elif _utc(r["inicio_utc"]) < now_utc - MARGEN_SIN_RESULTADO:
                sin_calificar.append(r)
        _alertar_pendientes(sin_calificar, respaldo, now)
        _avisar_cerradas(cerradas)
    por_ticket: dict = {}
    dudosos = set()
    for f in _tickets_pendientes():
        if f.get("fuente") == SIN_RESULTADO:
            dudosos.add(f["ticket_id"])
        por_ticket.setdefault(f["ticket_id"], []).append((f["outcome"], float(f["price"])))
    n_tickets = 0
    for ticket_id, patas in por_ticket.items():
        liq = liquidar_ticket(patas, ticket_id in dudosos)
        if liq is not None:
            n_tickets += _guardar_ticket(ticket_id, liq["outcome"], liq["factor_pago"])
    return {"patas": n_patas, "tickets": n_tickets}


if __name__ == "__main__":                              # pragma: no cover - cron de producción
    import json
    print(json.dumps(liquidar_pendientes()))
