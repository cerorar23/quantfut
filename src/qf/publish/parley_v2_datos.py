"""Lote propio del parley v2 (fase 3): barrera de fuentes, selección a las 03:35 y sellado.

Orden: predecir → sellar (lote diario, 09:00 UTC) → ESTE módulo: seleccionar → sellar (cadena propia).
No modifica ``seal()``, ``prediction_batches`` ni el cron diario; cada lote guarda el hash del
lote diario que lo precede. Está apagado salvo ``PARLEY_V2_ENABLED=1``.

* Decisión a las 03:35 America/Mexico_City = 09:35 UTC (México no tiene horario de verano). Si la
  barrera de fuentes no se cumple, reintenta cada 5 minutos hasta las 04:00 (10:00 UTC).
* Estrategia publicada (``estrategia_publica``): el parley por probabilidad (``parley_prob``, auditoría del
  24-dic-2026). ``PARLEY_ESTRATEGIA=parley_objetivo`` vuelve al v2.1 de cuotas fijas sin tocar código.
* Barrera: artefacto de calibración aprobado y al menos un deporte listo. Cada deporte depende SOLO de su
  fuente: fútbol, lote diario sellado y cuotas vigentes; tenis y NBA, su recibo del archivo de PropLine.
  Antes del límite se espera a que estén TODAS; en el límite se publica con las que llegaron, o se abstiene.
* Pasado el límite más ``GRACIA`` no se sella nada, salvo rescate manual con ``PARLEY_V2_TARDIO=1``. El cron
  del servidor va en hora de Berlín y se programa a dos horas distintas por el cambio de hora.
* Sin artefacto aprobado y con ``PARLEY_V2_REFERENCIA=1`` se sella igual, pero todo ticket queda
  ``solo_referencia`` (evidencia en sombra); sin esa bandera no se selecciona nada.
* Idempotente: una sola fila por estrategia, versión y día; un lote sellado no se recalcula.
"""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from typing import Callable

from ..db import conn, query, query_one
from . import hashchain
from . import parley_prob as prob
from . import parley_v2 as v2
from .escalera import Opcion

log = logging.getLogger(__name__)

HORA_DECISION = time(9, 35)          # UTC = 03:35 America/Mexico_City
LIMITE = time(10, 0)                 # UTC = 04:00 America/Mexico_City
REINTENTO = timedelta(minutes=5)
GRACIA = timedelta(minutes=15)       # después del límite el lote ya no se sella solo
# El v2.1 no lleva NBA en el lote diario (va en `nba_dia`); el parley por probabilidad sí.
DEPORTES = {v2.ESTRATEGIA: ("futbol", "tenis"), prob.ESTRATEGIA: ("futbol", "tenis", "nba")}


def estrategia_publica() -> str:
    """La estrategia que se publica: ``parley_probabilidad`` salvo que ``PARLEY_ESTRATEGIA`` diga ``parley_objetivo``."""
    return v2.ESTRATEGIA if os.getenv("PARLEY_ESTRATEGIA", "").strip() == v2.ESTRATEGIA else prob.ESTRATEGIA


@dataclass(frozen=True)
class Recibo:
    fuente: str
    estado: str                      # 'complete' solo si el productor terminó íntegro
    termino: datetime | None
    job_id: str = ""
    version: str = ""

    def valido(self, now: datetime) -> bool:
        return self.estado == "complete" and self.termino is not None and self.termino <= now


@dataclass
class Barrera:
    ok: bool
    razones: list[str] = field(default_factory=list)
    deportes: tuple[str, ...] = ()
    completa: bool = False           # todas las fuentes esperadas llegaron

    def como_dict(self) -> dict:
        return {"ok": self.ok, "razones": self.razones, "deportes": list(self.deportes), "completa": self.completa}


def ventana(dia: date) -> tuple[datetime, datetime]:
    base = datetime.combine(dia, time(0, 0), tzinfo=timezone.utc)
    return base.replace(hour=HORA_DECISION.hour, minute=HORA_DECISION.minute), base.replace(hour=LIMITE.hour, minute=LIMITE.minute)


def siguiente_intento(now: datetime) -> datetime | None:
    """Próximo reintento (cada 5 min) hasta el límite de las 04:00 de México; None si ya pasó."""
    inicio, limite = ventana(now.astimezone(timezone.utc).date())
    if now >= limite:
        return None
    if now < inicio:
        return inicio
    pasos = int((now - inicio) / REINTENTO) + 1
    return min(inicio + pasos * REINTENTO, limite)


def barrera(now: datetime, recibos: dict[str, Recibo], lote_diario: str | None,
            artefacto: dict | None, modo_referencia: bool = False,
            esperados: tuple[str, ...] = DEPORTES[v2.ESTRATEGIA]) -> Barrera:
    """``recibos``: {"futbol", "tenis", "nba"}. Hasta el 24-dic-2026 el recibo «de cuotas» era el de TENIS repetido:
    sin tenis no había parley aunque el fútbol estuviera completo."""
    razones: list[str] = []
    deportes = []

    def llego(fuente: str) -> bool:
        r = recibos.get(fuente)
        return r is not None and r.valido(now)

    if "futbol" in esperados:
        if not lote_diario:
            razones.append("lote diario de fútbol sin sellar")
        elif not llego("futbol"):
            razones.append("sin cuotas vigentes de fútbol")
        else:
            deportes.append("futbol")
    for d in ("tenis", "nba"):
        if d in esperados:
            if llego(d):
                deportes.append(d)
            else:
                razones.append(f"recibo íntegro de {d} ausente o incompleto")
    aprobado = bool(artefacto and artefacto.get("aprobado"))
    if not aprobado and not modo_referencia:
        razones.append("artefacto de calibración no aprobado")
    ok = bool(deportes) and (aprobado or modo_referencia)
    return Barrera(ok, razones, tuple(deportes), completa=ok and len(deportes) == len(esperados))


# ------------------------------------------------------------------ lote
def _pata(o: Opcion) -> dict:
    evento = getattr(o, "evento", None) or ()
    jugador = getattr(o, "jugador", None) or ()
    deporte = getattr(o, "deporte", None) or "futbol"
    # El id de fútbol es el match_id completo (lleva ':'); en tenis y NBA el prefijo es el deporte.
    evento_id = o.match_id if deporte == "futbol" else o.match_id.split(":", 1)[-1]
    inicio_utc = None
    if len(evento) > 2 and evento[2]:
        inicio_utc = evento[2].isoformat() if hasattr(evento[2], "isoformat") else str(evento[2])
    elif deporte == "futbol":
        fila = query_one("SELECT kickoff_utc FROM matches WHERE match_id = %s", (evento_id,))
        if fila and fila.get("kickoff_utc"):
            inicio_utc = fila["kickoff_utc"].isoformat()
    return {"deporte": deporte, "evento_id": evento_id,
            "match_id": o.match_id, "mercado": o.cand.market, "seleccion": o.cand.selection, "linea": o.cand.line,
            "jugador_id": jugador[0] if jugador else None, "jugador": jugador[1] if jugador else None,
            "prob": round(o.cand.prob, 6), "cuota": o.price, "casa": o.book, "fuente_cuota": o.odds_source,
            "cuota_en": o.odds_as_of.isoformat() if o.odds_as_of else None,
            "inicio_utc": inicio_utc,
            "n_casas_ref": getattr(o, "n_casas_ref", 0) or None, "referencia": getattr(o, "referencia", "") or None,
            "evento": list(map(str, evento)) if evento else []}


def construir_lote(plan: v2.Plan, now: datetime, dia: date, br: Barrera, lote_diario: str | None,
                   prev: str, ambito: str = "diario", evento_id: str | None = None,
                   estrategia: str = v2.ESTRATEGIA, version: str = v2.VERSION) -> dict:
    """Lote sellable: carga canónica, hashes y clave de idempotencia. No toca la base de datos."""
    tickets = []
    for t in sorted(plan.tickets, key=lambda x: x.target):
        r = v2.resumen(t)
        r["patas"] = [_pata(o) for o in t.legs]
        tickets.append(r)
    clave = f"{estrategia}|{version}|{ambito}|{evento_id or dia.isoformat()}"
    payload = {"estrategia": estrategia, "version": version, "dia": dia.isoformat(), "ambito": ambito,
               "evento_id": evento_id, "decidido_at": now.astimezone(timezone.utc).isoformat(),
               "barrera": br.como_dict(), "lote_diario_sha256": lote_diario, "tickets": tickets,
               "abstenciones": [{"target": a.target, "motivo": a.motivo} for a in plan.abstenciones]}
    cuerpo = hashchain.canonical_json(payload)
    payload_sha = hashchain.sha256_hex(cuerpo)
    return {"clave": clave, "dia": dia, "ambito": ambito, "evento_id": evento_id, "decidido_at": now,
            "payload": payload, "payload_sha256": payload_sha, "prev_sha256": prev,
            "chain_sha256": hashchain.sha256_hex(prev + payload_sha), "lote_diario_sha256": lote_diario}


# ------------------------------------------------------------------ base de datos (se parchean en pruebas)
def _lote_diario(dia: date) -> str | None:
    fila = query_one("SELECT chain_sha256 FROM prediction_batches WHERE batch_date = %s", (dia,))
    return fila["chain_sha256"] if fila else None


def _existe(clave: str) -> bool:
    return query_one("SELECT 1 AS x FROM parley_v2_lotes WHERE clave = %s", (clave,)) is not None


def _prev() -> str:
    fila = query_one("SELECT chain_sha256 FROM parley_v2_lotes ORDER BY sellado_at DESC, lote_id DESC LIMIT 1")
    return fila["chain_sha256"] if fila else hashchain.GENESIS


def _guardar(lote: dict) -> bool:
    """Lote, tickets y patas en UNA transacción con candado por clave. False si otro proceso ya lo selló."""
    p = lote["payload"]
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (lote["clave"],))
        cur.execute("SELECT 1 AS x FROM parley_v2_lotes WHERE clave = %s", (lote["clave"],))
        if cur.fetchone():
            return False
        cur.execute(
            """INSERT INTO parley_v2_lotes (dia, estrategia, version, clave, ambito, evento_id, decidido_at, barrera,
                                           lote_diario_sha256, payload_sha256, prev_sha256, chain_sha256)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING lote_id""",
            (lote["dia"], p["estrategia"], p["version"], lote["clave"], lote["ambito"], lote["evento_id"],
             lote["decidido_at"], json.dumps(p["barrera"]), lote["lote_diario_sha256"], lote["payload_sha256"],
             lote["prev_sha256"], lote["chain_sha256"]))
        lote_id = cur.fetchone()["lote_id"]
        for t in p["tickets"]:
            cur.execute(
                """INSERT INTO parley_v2_tickets (lote_id, target, tipo, estado, n_patas, cuota_total, prob_conjunta,
                                                  prob_prudente, p_bajo, p_alto, motivos)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING ticket_id""",
                (lote_id, t["target"], t["tipo"], t["estado"], t["n_patas"], t["cuota_total"],
                 t["probabilidad_conjunta"], t.get("probabilidad_prudente"),
                 (t["incertidumbre"] or [None, None])[0], (t["incertidumbre"] or [None, None])[1],
                 json.dumps(t["motivos"])))
            ticket_id = cur.fetchone()["ticket_id"]
            for pt in t["patas"]:
                cur.execute(
                    """INSERT INTO parley_v2_patas (ticket_id, deporte, evento_id, mercado, seleccion, linea, jugador_id,
                                                    jugador, prob, price, book, odds_source, odds_as_of, inicio_utc,
                                                    n_casas_ref, referencia, evento)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (ticket_id, pt["deporte"], pt["evento_id"], pt["mercado"], pt["seleccion"], pt["linea"],
                     pt["jugador_id"], pt["jugador"], pt["prob"], pt["cuota"], pt["casa"], pt["fuente_cuota"],
                     pt["cuota_en"], pt["inicio_utc"] or lote["decidido_at"], pt["n_casas_ref"], pt["referencia"],
                     json.dumps(pt["evento"])))
    return True


# ------------------------------------------------------------------ lectura pública (API, web y app)
def _texto(mercado: str, sel: str, linea, local: str | None, visita: str | None, jugador: str | None) -> str:
    """Texto en español de respaldo; la app redacta el suyo en cada idioma desde mercado/selección/línea."""
    lado = {"home": local or "Local", "away": visita or "Visitante", "draw": "Empate", "over": "Más de",
            "under": "Menos de", "yes": "Sí", "no": "No"}.get(sel, sel)
    suf = "" if linea is None else f" {float(linea):g}"
    if jugador:
        return f"{jugador} · {mercado.replace('player_', '')}: {lado}{suf}"
    return f"{mercado}: {lado}{suf}" if sel in ("over", "under") else f"{lado}{suf}"


# Lo que se enseña en /parley (web y app). Fuera, sellado pero sin publicar: el same-game NBA (`partido`, siempre
# `solo_referencia`: sin cuota del paquete ni modelo conjunto; 76 de 124 boletos hasta el 19-nov-2026) y la sombra
# (`sombra*`). Lo publicado con la estrategia anterior sigue en el historial: las perdidas no se borran al cambiar.
AMBITOS_PUBLICOS = ("diario", "nba_dia")


def _escalones() -> dict[str, list[dict]]:
    """Escalones de cada estrategia: índice, rango de cuota público y, en el parley por probabilidad, nivel y p mínima."""
    t = v2.TARGET_TOLERANCE
    return {v2.ESTRATEGIA: [{"escalon": i, "cuota_min": round(x * (1 - t), 3), "cuota_max": round(x * (1 + t), 3), "target": x}
                            for i, x in enumerate(v2.TARGETS, 1)],
            prob.ESTRATEGIA: [{"escalon": n.indice, "cuota_min": n.cuota_min, "cuota_max": n.cuota_max, "target": n.cuota_min,
                               "nivel": n.nombre, "p_min": n.p_min, "patas_max": n.patas_max} for n in prob.NIVELES]}


def _estado_hoy(dias: list[dict], now: datetime) -> str:
    """'elegido', 'pendiente' o 'sin_parley': la web no enseña como de hoy un parley de hace días.

    Un lote vale hasta la decisión siguiente: en la tarde de México ya es otro día UTC y el vigente es el de ayer.
    """
    hoy = now.astimezone(timezone.utc).date()
    diarios = {str(d["dia"]) for d in dias if d["ambito"] == "diario"}
    antes_del_corte = now < ventana(hoy)[1] + GRACIA
    if hoy.isoformat() in diarios or (antes_del_corte and (hoy - timedelta(days=1)).isoformat() in diarios):
        return "elegido"
    return "pendiente" if antes_del_corte else "sin_parley"


def informe_publico_v2(dias: int = 30) -> dict:
    """Tickets sellados y publicados, de la estrategia vigente y de la anterior (escalón = índice del target)."""
    reglas = _escalones()
    publica = estrategia_publica()
    por_target = {(e, round(x["target"], 2)): x for e, xs in reglas.items() for x in xs}
    filas = query(
        """SELECT l.lote_id, l.dia, l.estrategia, l.ambito, l.evento_id AS lote_evento, l.chain_sha256, l.lote_diario_sha256, l.decidido_at,
                  t.ticket_id, t.target, t.tipo, t.estado, t.n_patas, t.cuota_total, t.prob_conjunta, t.prob_prudente,
                  t.p_bajo, t.p_alto, t.motivos, r.outcome, r.factor_pago
           FROM parley_v2_lotes l JOIN parley_v2_tickets t ON t.lote_id = l.lote_id
           LEFT JOIN parley_v2_resultados r ON r.ticket_id = t.ticket_id
           WHERE l.dia >= CURRENT_DATE - %s AND l.ambito = ANY(%s)
           ORDER BY l.dia DESC, l.ambito, t.target""", (dias, list(AMBITOS_PUBLICOS)))
    patas = query(
        """SELECT p.ticket_id, p.deporte, p.evento_id, p.mercado, p.seleccion, p.linea, p.jugador, p.prob, p.price,
                  p.book, p.inicio_utc, p.evento, rp.outcome, rp.valor,
                  COALESCE(th.display_name, th.canonical_name) AS local_f, COALESCE(ta.display_name, ta.canonical_name) AS visita_f
           FROM parley_v2_patas p
           JOIN parley_v2_tickets t ON t.ticket_id = p.ticket_id
           JOIN parley_v2_lotes l ON l.lote_id = t.lote_id
           LEFT JOIN matches m ON p.deporte = 'futbol' AND m.match_id = p.evento_id
           LEFT JOIN teams th ON th.team_id = m.home_team_id LEFT JOIN teams ta ON ta.team_id = m.away_team_id
           LEFT JOIN parley_v2_resultados_pata rp ON rp.pata_id = p.pata_id
           WHERE l.dia >= CURRENT_DATE - %s AND l.ambito = ANY(%s)
           ORDER BY p.inicio_utc, p.evento_id""", (dias, list(AMBITOS_PUBLICOS)))
    por_ticket: dict = {}
    for p in patas:
        ev = p["evento"] if isinstance(p["evento"], list) else json.loads(p["evento"] or "[]")
        local = p["local_f"] or (ev[3] if len(ev) > 3 else None)
        visita = p["visita_f"] or (ev[4] if len(ev) > 4 else None)
        por_ticket.setdefault(p["ticket_id"], []).append({
            "deporte": p["deporte"], "evento_id": p["evento_id"], "kickoff_utc": p["inicio_utc"], "local": local,
            "visitante": visita, "market": p["mercado"], "selection": p["seleccion"],
            "line": None if p["linea"] is None else float(p["linea"]), "jugador": p["jugador"],
            "texto": _texto(p["mercado"], p["seleccion"], p["linea"], local, visita, p["jugador"]),
            "prob": round(float(p["prob"]), 2), "price": float(p["price"]), "book": p["book"],
            "outcome": p["outcome"], "valor": p["valor"]})
    salida: list[dict] = []
    for t in filas:
        clave = (t["dia"], t["ambito"], t["lote_evento"])
        if not salida or salida[-1]["_k"] != clave:
            salida.append({"_k": clave, "dia": t["dia"], "ambito": t["ambito"], "evento_id": t["lote_evento"],
                           "chain_sha256": t["chain_sha256"], "lote_diario_sha256": t["lote_diario_sha256"], "tickets": []})
        regla = por_target.get((t["estrategia"], round(float(t["target"]), 2)), {})
        salida[-1]["tickets"].append({
            "escalon": regla.get("escalon", 0), "nivel": regla.get("nivel"), "estrategia": t["estrategia"],
            "rango": [regla["cuota_min"], regla["cuota_max"]] if regla else None,
            "target": float(t["target"]), "tipo": t["tipo"],
            "estado": t["estado"], "n_patas": t["n_patas"], "cuota_total": float(t["cuota_total"]),
            "prob_total": None if t["prob_conjunta"] is None else round(float(t["prob_conjunta"]), 4),
            "prob_prudente": None if t["prob_prudente"] is None else round(float(t["prob_prudente"]), 4),
            "incertidumbre": None if t["p_bajo"] is None else [round(float(t["p_bajo"]), 4), round(float(t["p_alto"]), 4)],
            "motivos": t["motivos"], "outcome": t["outcome"],
            "factor_pago": None if t["factor_pago"] is None else float(t["factor_pago"]),
            "patas": por_ticket.get(t["ticket_id"], [])})
    for d in salida:
        d.pop("_k")
    return {"activo": habilitado(), "estrategia": publica,
            "version": prob.VERSION if publica == prob.ESTRATEGIA else v2.VERSION,
            "estado_hoy": _estado_hoy(salida, datetime.now(timezone.utc)),
            "reglas": {"escalones": reglas[publica]}, "dias": salida}


def _bloque_resumen(ts: list[dict]) -> dict:
    n = len(ts)
    if not n:
        return {"n": 0, "aciertos": 0, "prob_media": None, "acierto_real": None, "unidades": 0.0, "roi": None}
    aciertos = sum(1 for t in ts if t["outcome"] == "ganado")
    unidades = sum(float(t.get("factor_pago") or 0.0) - 1.0 for t in ts)
    pm = [float(t["prob_total"]) for t in ts if t.get("prob_total") is not None]
    return {"n": n, "aciertos": aciertos,
            "prob_media": round(sum(pm) / len(pm) * 100, 1) if pm else None,
            "acierto_real": round(aciertos / n * 100, 1),
            "unidades": round(unidades, 2), "roi": round(unidades / n * 100, 1)}


def resumen_publico_v2(info: dict) -> dict:
    """
    Resumen del informe v2 a 1 unidad por parlay. Cuenta SOLO los parlays `publicado` ya liquidados
    (`ganado`/`perdido`): los `solo_referencia` (same game sin cuota real del paquete), las abstenciones
    y los nulos no son apuestas y no entran. ``total`` es TODO lo publicado: cambiar de regla no borra las perdidas.
    ``vigente`` y ``anterior`` lo separan por estrategia, y ``por_escalon`` es solo de la vigente (sus escalones).
    """
    vigente = info.get("estrategia")
    liq = [t for d in info.get("dias", []) for t in d.get("tickets", [])
           if not t.get("locked") and t.get("estado") == "publicado"
           and t.get("outcome") in ("ganado", "perdido")]
    def es_vigente(t: dict) -> bool:
        return not vigente or t.get("estrategia") in (None, vigente)

    actuales = [t for t in liq if es_vigente(t)]
    escalones = sorted({int(t.get("escalon") or 0) for t in actuales})
    return {"total": _bloque_resumen(liq), "vigente": _bloque_resumen(actuales),
            "anterior": _bloque_resumen([t for t in liq if not es_vigente(t)]),
            "por_escalon": {str(e): _bloque_resumen([t for t in actuales if int(t.get("escalon") or 0) == e])
                            for e in escalones}}


def comparar(dias: int = 30) -> list[dict]:
    """Parley publicado frente a la sombra por probabilidad: boletos liquidados, acierto prometido y real, unidades.

    Con 30 días o más, el acierto real de cada nivel tiene que quedar dentro de lo prometido. Uso: ``python -m qf.publish.parley_v2_datos comparar [días]``.
    """
    return query(
        """SELECT l.estrategia, l.ambito, t.target, count(*) AS boletos,
                  count(*) FILTER (WHERE r.outcome = 'ganado') AS ganados,
                  round(avg(coalesce(t.prob_prudente, t.prob_conjunta))::numeric * 100, 1) AS prometido,
                  round(avg((r.outcome = 'ganado')::int)::numeric * 100, 1) AS real,
                  round(avg(t.cuota_total)::numeric, 2) AS cuota_media,
                  round(sum(r.factor_pago - 1)::numeric, 2) AS unidades
           FROM parley_v2_lotes l JOIN parley_v2_tickets t ON t.lote_id = l.lote_id
           JOIN parley_v2_resultados r ON r.ticket_id = t.ticket_id AND r.outcome IN ('ganado', 'perdido')
           WHERE l.dia >= CURRENT_DATE - %s AND l.ambito <> 'partido'
           GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""", (dias,))


# ------------------------------------------------------------------ orquestación
def habilitado() -> bool:
    return os.getenv("PARLEY_V2_ENABLED", "0") == "1"


def ejecutar(now: datetime, cargar_ops: Callable[[datetime, tuple[str, ...]], list[Opcion]],
             recibos: dict[str, Recibo], artefacto: dict | None = None, modo_referencia: bool | None = None,
             dry_run: bool = False) -> dict:
    """Un intento de las 03:35. ``cargar_ops(now, deportes)`` entrega las patas de los deportes disponibles."""
    from ..eval.parley_calibracion import Calibrador, filtrar_calibradas
    if not habilitado() and not dry_run:
        return {"estado": "desactivado"}
    now = now.astimezone(timezone.utc)
    dia = now.date()
    inicio, limite = ventana(dia)
    if now < inicio:
        return {"estado": "antes_de_hora", "siguiente_intento": inicio.isoformat()}
    if now > limite + GRACIA and not dry_run and os.getenv("PARLEY_V2_TARDIO", "0") != "1":
        return {"estado": "fuera_de_hora", "dia": dia.isoformat()}
    publica = estrategia_publica()
    por_prob = publica == prob.ESTRATEGIA
    version = prob.VERSION if por_prob else v2.VERSION
    # Un solo lote diario publicado por día, sea cual sea la estrategia: cambiarla a media mañana no publica dos.
    if not dry_run and any(_existe(f"{e}|{ver}|diario|{dia.isoformat()}")
                           for e, ver in ((prob.ESTRATEGIA, prob.VERSION), (v2.ESTRATEGIA, v2.VERSION))):
        return {"estado": "ya_elegido", "dia": dia.isoformat()}
    ref = os.getenv("PARLEY_V2_REFERENCIA", "0") == "1" if modo_referencia is None else modo_referencia
    diario = _lote_diario(dia)
    br = barrera(now, recibos, diario, artefacto, ref, DEPORTES[publica])
    en_limite = now >= limite
    if not br.ok or (not br.completa and not en_limite):
        sig = siguiente_intento(now)
        if sig is None and not br.ok:
            return {"estado": "abstencion", "razones": br.razones, "dia": dia.isoformat()}
        if sig is not None:
            return {"estado": "esperando", "razones": br.razones, "siguiente_intento": sig.isoformat()}
    ops = todas = cargar_ops(now, br.deportes)
    aprobado = bool(artefacto and artefacto.get("aprobado"))
    if por_prob:
        plan = prob.a_plan(ops, estado="publicado" if aprobado else "solo_referencia")
    else:
        calibracion = None
        if aprobado:
            calibracion = Calibrador(artefacto).para_opciones(ops)
            ops = filtrar_calibradas(ops, calibracion)          # abstención por categoría
        plan = v2.armar_plan(ops, calibracion=calibracion, ahora=now)
    resumen = {"estado": "elegido" if plan.tickets else "abstencion", "dia": dia.isoformat(),
               "deportes": list(br.deportes), "completa": br.completa, "candidatas": len(ops),
               "tickets": [{"target": t.target, "estado": t.estado, "patas": len(t.legs)} for t in plan.tickets],
               "estrategia": publica,
               "abstenciones": [a.target for a in plan.abstenciones]}
    if dry_run:
        return resumen
    if not plan.tickets and not en_limite:                     # un lote vacío no se sella mientras quede ventana
        return {"estado": "esperando", "razones": ["sin combinación que cumpla la regla"],
                "siguiente_intento": siguiente_intento(now).isoformat()}
    lote = construir_lote(plan, now, dia, br, diario, _prev(), estrategia=publica, version=version)
    if not _guardar(lote):
        return {"estado": "ya_elegido", "dia": dia.isoformat()}
    log.info("Parley v2 sellado: %s", {k: v for k, v in resumen.items() if k != "tickets"})
    salida = {**resumen, "chain": lote["chain_sha256"][:16]}
    return salida if por_prob else {**salida, "sombra": sellar_sombra(todas, now, dia, br, diario, "sombra")}


def sellar_sombra(ops: list[Opcion], now: datetime, dia: date, br: Barrera,
                  lote_diario: str | None, ambito: str) -> dict:
    """Con el v2.1 publicado: lote del parley por probabilidad con las patas que recibió el v2. No se publica.

    ``ops`` va ANTES del filtro por categoría del artefacto: la doble oportunidad y los goles por equipo no tienen
    categoría propia («sin_medir») y el v2 los descarta, aunque cumplen lo prometido. Va después del v2 y en su
    propio lote: si falla, el v2 ya está sellado y no cambia.
    """
    try:
        plan = prob.a_plan(ops)
        lote = construir_lote(plan, now, dia, br, lote_diario, _prev(), ambito=ambito,
                              estrategia=prob.ESTRATEGIA, version=prob.VERSION)
        guardado = _guardar(lote)
    except Exception:                              # la sombra nunca tumba el parley publicado
        log.exception("Parley por probabilidad (sombra): no se pudo sellar")
        return {"estado": "error"}
    return {"estado": "elegido" if guardado else "ya_elegido",
            "tickets": [{"nivel": t.target, "patas": len(t.legs), "p": round(t.p_prudente or 0, 3)} for t in plan.tickets],
            "abstenciones": [a.target for a in plan.abstenciones]}


def _recibo_futbol(now: datetime) -> Recibo:
    """Última cuota recibida de los partidos de fútbol del día, con la misma antigüedad máxima que cada pata."""
    from .escalera import MAX_EDAD_PRECIO
    fila = query_one(
        """SELECT max(o.captured_at) AS ultima FROM matches m JOIN odds_snapshots o ON o.match_id = m.match_id
           WHERE m.status = 'scheduled' AND m.kickoff_utc BETWEEN %s AND %s
             AND o.source = 'propline' AND o.captured_at BETWEEN %s AND %s""",
        (now, now + timedelta(hours=24), now - MAX_EDAD_PRECIO, now))
    ultima = fila["ultima"] if fila else None
    return Recibo("futbol", "complete" if ultima else "ausente", ultima, "", "propline")


def main() -> None:                                   # pragma: no cover - cableado de producción
    """Cron: ``python -m qf.publish.parley_v2_datos`` cada 5 min entre 09:35 y 10:00 UTC."""
    from ..config import settings
    from ..eval.parley_calibracion import Calibrador  # noqa: F401
    from ..ingest import propline_shared as ps
    from . import parley as pl
    from . import parley_datos as pd_
    from . import parley_ext as ext
    now = datetime.now(timezone.utc)
    ruta = os.getenv("PARLEY_V2_ARTEFACTO")
    artefacto = json.loads(open(ruta, encoding="utf-8").read()) if ruta and os.path.isfile(ruta) else None

    def recibo(sport: str, fuente: str) -> Recibo:
        _, rc = ps.newest(settings.propline_archive, f"/v1/sports/{sport}/odds", now)
        if not rc:
            return Recibo(fuente, "ausente", None)
        return Recibo(fuente, "complete", ps.parse_time(rc["received_at"]), str(rc.get("request_id", "")), "propline")

    recibos = {"futbol": _recibo_futbol(now), "tenis": recibo("tennis", "tenis"), "nba": recibo("basketball_nba", "nba")}

    def cargar(ahora, deportes):
        ops = []
        if "futbol" in deportes:
            # Un mercado bloqueado por el control de alta probabilidad tampoco entra al parley (decisión del
            # titular, 14-oct-2026); el v2 se lo saltaba.
            ops += v2.consolidar(pl.sin_bloqueados(pd_.candidatas(ahora, v2_activo=True)[0], pd_.mercados_bloqueados()))
        otros = [d for d in ("tenis", "nba") if d in deportes]
        if otros:
            datos = ext.cargar(ahora)
            ops += ext.candidatos({d: datos[d] for d in otros}, ahora)
        return ops

    print(json.dumps(ejecutar(now, cargar, recibos, artefacto), ensure_ascii=False, default=str))


if __name__ == "__main__":                            # pragma: no cover
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "comparar":
        print(json.dumps(comparar(int(sys.argv[2]) if len(sys.argv) > 2 else 30), ensure_ascii=False, indent=1, default=str))
    else:
        main()
