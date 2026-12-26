"""Partidos de fútbol que la pasada normal de resultados ya no mira: córners que llegaron tarde y partidos sin cerrar.

`propline_partidos.resultados` solo mira 72 h atrás. Un partido que en ese tiempo no recibió marcador quedaba abierto
para siempre: casi siempre un cruce que PropLine publicó y nunca se jugó (River–Belgrano, 19-dic-2026). Aquí se cierra
solo con pruebas: el calendario mundial de SportsAPIPro ya archivado (o pedido, dos al día como mucho) o, si no hay, que
PropLine lo dé por expirado o anulado. Sin pruebas sigue abierto y lo avisa el chequeo diario. «Aplazado» no es definitivo.
"""
from __future__ import annotations

import gzip
import json
import logging
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from ..config import settings
from ..db import execute, query
from . import propline_marcador as pm
from . import propline_partidos as pp
from .sofascore_carga import LIGA_DE_TORNEO, PARECIDO_MIN, VENTANA, _nombres, parecido

log = logging.getLogger(__name__)
UTC = timezone.utc
NUEVA_YORK = ZoneInfo("America/New_York")  # SportsAPIPro agrupa los partidos por este día
VENTANA_CORNERS = timedelta(hours=72)      # `alta_prob_datos.MARGEN_SIN_CORNERS`: después la pata ya es nula
DESDE, HASTA = timedelta(hours=72), timedelta(days=60)
CALENDARIO_TRAS = timedelta(hours=24)      # un calendario pedido antes puede no traer aún el resultado
CALENDARIO_MIN = 50                        # eventos: por debajo el recibo está incompleto y su silencio no prueba nada
EXPIRADO_TRAS = timedelta(days=7)
PEDIR_HORA, PEDIR = 4, 2                   # sin calendario archivado se piden como mucho 2 al día, de madrugada
RESERVA = 30                               # del plan de 100 al día, compartido con onces, xG y tenis
NO_JUGADO = {"canceled", "cancelled", "postponed", "suspended", "interrupted"}


def completar_corners(now: datetime) -> int:
    """El box score llega ≥3 h después del saque, cuando el partido ya está cerrado: rellena los córners que faltan."""
    ligas = {l["league_id"]: l for l in pp._ligas()}
    n = 0
    for p in query("""SELECT m.match_id, m.league_id, m.home_team_id, m.away_team_id,
                             m.external_ids ->> 'propline' AS propline_id
                      FROM matches m WHERE m.status = 'finished' AND m.home_corners IS NULL AND m.away_corners IS NULL
                        AND m.external_ids ? 'propline' AND m.kickoff_utc BETWEEN %s AND %s""",
                   (now - VENTANA_CORNERS, now)):
        liga = ligas.get(p["league_id"])
        if liga is None:
            continue
        hc, ac = pp._corners(liga["sport"], p["propline_id"], now)
        if hc is None:
            continue
        doc, _ = pp.read_stats(pp._archivo(), liga["sport"], p["propline_id"], now)
        if pp.al_reves(liga, doc, p["home_team_id"], p["away_team_id"]):
            hc, ac = ac, hc
        n += execute("""UPDATE matches SET home_corners = %s, away_corners = %s
                        WHERE match_id = %s AND home_corners IS NULL AND away_corners IS NULL""",
                     (hc, ac, p["match_id"])) or 0
    return n


def leer_calendario(dia, tras: datetime) -> list[dict] | None:
    """Eventos del último calendario de ese día recibido después de `tras`, o None si no hay uno completo."""
    for carpeta in ("sportsapipro", "sportsapipro_relleno"):
        raiz = Path(settings.artifact_dir) / carpeta
        indice = raiz / "index.sqlite"
        if not indice.is_file():
            continue
        db = sqlite3.connect(f"file:{indice.resolve().as_posix()}?mode=ro", uri=True, timeout=10)
        try:
            fila = db.execute("""SELECT body_path FROM receipts WHERE kind = 'calendario' AND ref = ? AND status = 200
                                   AND received_at >= ? ORDER BY received_at DESC LIMIT 1""",
                              (dia.isoformat(), tras.isoformat())).fetchone()
        finally:
            db.close()
        if fila:
            eventos = json.loads(gzip.decompress((raiz / fila[0]).read_bytes())).get("events") or []
            if len(eventos) >= CALENDARIO_MIN:
                return eventos
    return None


def pedir_calendario(dia) -> int | None:
    """Pide y archiva el calendario de ese día. Devuelve las peticiones que quedan hoy."""
    from . import sportsapipro_alineaciones as sp
    from .sportsapipro_relleno import http
    raiz = Path(settings.artifact_dir) / "sportsapipro_relleno"
    status, body, quedan = http(sp.API + "/schedule/%s" % dia.isoformat(), settings.sportsapipro_key)
    db = sp.abrir(raiz)
    try:
        sp.archivar(raiz, db, "calendario", dia.isoformat(), status, body, datetime.now(UTC))
    finally:
        db.close()
    return quedan


def buscar(partido: dict, eventos: list[dict], nombres: dict, torneos: dict = LIGA_DE_TORNEO,
           basta=all) -> list[dict]:
    """Eventos de la misma liga, a ±36 h, con los dos nombres parecidos (o alguno, con `basta=any`)."""
    out = {}
    for e in eventos:
        torneo = ((e.get("tournament") or {}).get("uniqueTournament") or {}).get("id")
        if torneos.get(torneo) != partido["league_id"] or not e.get("startTimestamp"):
            continue
        if abs(datetime.fromtimestamp(int(e["startTimestamp"]), UTC) - partido["kickoff_utc"]) > VENTANA:
            continue
        if basta(parecido((e.get(lado) or {}).get("name") or "", nombres[partido[eq]]) >= PARECIDO_MIN
                 for lado, eq in (("homeTeam", "home_team_id"), ("awayTeam", "away_team_id"))):
            out[e["id"]] = e
    return list(out.values())


def veredicto(partido: dict, calendario: list[dict] | None, estado_propline: str | None, nombres: dict,
              now: datetime, torneos: dict = LIGA_DE_TORNEO) -> tuple[str, tuple[int, int] | None] | None:
    """('finished', goles de los 90 min), ('postponed', None) o None si no hay pruebas."""
    expirado = estado_propline in pp.ANULADOS | {"expired"} and partido["kickoff_utc"] < now - EXPIRADO_TRAS
    if calendario is not None:
        hallados = buscar(partido, calendario, nombres, torneos)
        if len(hallados) > 1:
            return None
        if not hallados:
            # Si uno de los dos sí jugó esos días, el otro puede estar escrito de una forma que no reconocemos.
            dudoso = estado_propline in pp.FINAL or (
                buscar(partido, calendario, nombres, torneos, any) and not expirado)
            return None if dudoso else ("postponed", None)
        e = hallados[0]
        estado = e.get("status") or {}
        if estado.get("type") in NO_JUGADO or "abandon" in str(estado.get("description") or "").lower():
            return "postponed", None
        goles = tuple((e.get(k) or {}).get("normaltime", (e.get(k) or {}).get("current")) for k in ("homeScore", "awayScore"))
        if estado.get("type") == "finished" and all(isinstance(g, int) and not isinstance(g, bool) for g in goles):
            return "finished", goles
        return None
    return ("postponed", None) if expirado else None


def cerrar(partido: dict, veredicto_: tuple) -> int:
    estado, goles = veredicto_
    if estado == "finished":
        return execute("""UPDATE matches SET status = 'finished', home_goals = %s, away_goals = %s,
                                 result_recorded_at = now()
                          WHERE match_id = %s AND status IN ('scheduled', 'live')""", (*goles, partido["match_id"])) or 0
    from .results import _void_picks
    n = execute("UPDATE matches SET status = 'postponed' WHERE match_id = %s AND status IN ('scheduled', 'live')",
                (partido["match_id"],)) or 0
    if n:
        _void_picks(partido["match_id"])
    return n


def cerrar_no_jugados(now: datetime, pedir: int = 0, ligas: dict | None = None, torneos: dict = LIGA_DE_TORNEO,
                      hasta: timedelta = HASTA) -> dict:
    """Cierra los partidos abiertos de hace 3 a 60 días cuyo desenlace está probado."""
    ligas = ligas or {l["league_id"]: l for l in pp._ligas()}
    abiertos = [p for p in query(
        """SELECT match_id, league_id, kickoff_utc, home_team_id, away_team_id, external_ids ->> 'propline' AS propline_id
           FROM matches WHERE status IN ('scheduled', 'live') AND kickoff_utc BETWEEN %s AND %s""",
        (now - hasta, now - DESDE)) if p["league_id"] in ligas]
    out = {"jugados": 0, "no_jugados": 0, "sin_pruebas": 0}
    if not abiertos:
        return out
    nombres = _nombres(list({p[k] for p in abiertos for k in ("home_team_id", "away_team_id")}))
    for p in abiertos:
        dia, tras = p["kickoff_utc"].astimezone(NUEVA_YORK).date(), p["kickoff_utc"] + CALENDARIO_TRAS
        calendario = leer_calendario(dia, tras)
        if calendario is None and pedir > 0:
            pedir -= 1
            quedan = pedir_calendario(dia)
            if quedan is not None and quedan <= RESERVA:
                pedir = 0
            calendario = leer_calendario(dia, tras)
        if calendario is not None:       # el día siguiente, si está, por si el partido se movió unas horas
            calendario = calendario + (leer_calendario(dia + timedelta(days=1), tras) or [])
        ev = p["propline_id"] and pm.leer(pp._archivo(), ligas[p["league_id"]]["sport"], p["propline_id"],
                                          p["kickoff_utc"], now)
        v = veredicto(p, calendario, (ev or {}).get("status"), nombres, now, torneos)
        if v is None:
            out["sin_pruebas"] += 1
        elif cerrar(p, v):
            out["jugados" if v[0] == "finished" else "no_jugados"] += 1
            log.warning("Partido rezagado %s cerrado como %s %s", p["match_id"], *v)
    return out


def correr(now: datetime | None = None) -> dict:
    now = now or datetime.now(UTC)
    out = {"corners": completar_corners(now), 
           **cerrar_no_jugados(now, PEDIR if settings.sportsapipro_key and now.hour == PEDIR_HORA and now.minute < 30 else 0)}
    if out["corners"] or out["jugados"] or out["no_jugados"]:
        from ..eval.clv import settle_pending
        settle_pending()
    return out
