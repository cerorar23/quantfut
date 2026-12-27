"""
Qué avisos push toca enviar y a qué hora (decisiones del titular, 19-nov y 27-dic-2026).

Lee lo YA sellado y publicado, nunca lo decide ni lo toca: corre aparte del lote diario, cada 5 minutos, y es
idempotente porque cada aviso lleva una clave estable. Un fallo en un tipo no quita los demás.

Cada tipo tiene su hora local (`HORAS`): el lote se sella de madrugada en América y, sin ella, todo saldría a la vez
al acabar el silencio, en un único aviso agrupado que abre la bandeja en lugar de su sección.

    docker exec quantfut-api-1 python -m qf.comercial.avisos_push            # crea y envía
    docker exec quantfut-api-1 python -m qf.comercial.avisos_push --simular  # enseña lo que saldría, sin crear avisos
    docker exec quantfut-api-1 python -m qf.comercial.avisos_push --resumen  # enviados y abiertos por tipo

Interruptor general: la sección «Notificaciones» de `/control/configuracion-app`.
"""
from __future__ import annotations

import argparse
import json
import logging
from datetime import date, datetime, time, timedelta, timezone

from ..api.mensajes import IDIOMAS
from ..db import query
from . import firebase_notificaciones as fn

log = logging.getLogger(__name__)
HORAS = {"pick_gratis": time(8, 0), "vip_listos": time(8, 0), "escalera": time(10, 30), "parley": time(12, 0),
         "recordatorio_monedas": time(19, 0), "resumen_resultados": time(20, 30)}
DE_MADRUGADA = time(9, 30)               # lo que se resuelve de noche no sale pegado al pronóstico de las 08:00
MARGEN = timedelta(hours=1)               # el parley y la escalera llegan al menos 1 h antes de su primer partido
ANTES_DEL_PARTIDO = timedelta(minutes=35)

# Orden: es, en, pt, fr, it, de. {n} = línea; {l}, {v}, {x} = local, visitante y el equipo del pronóstico.
_ORDEN = ("es", "en", "pt", "fr", "it", "de")
_PICK = {
    "gana": ("Gana {x}", "{x} to win", "Vitória de {x}", "Victoire de {x}", "Vince {x}", "{x} gewinnt"),
    "empate": ("Empate", "Draw", "Empate", "Match nul", "Pareggio", "Unentschieden"),
    "doble": ("{x} o empate", "{x} or draw", "{x} ou empate", "{x} ou nul", "{x} o pareggio", "{x} oder Remis"),
    "sin_empate": ("{l} o {v} (sin empate)", "{l} or {v} (no draw)", "{l} ou {v} (sem empate)", "{l} ou {v} (pas de nul)",
                   "{l} o {v} (senza pareggio)", "{l} oder {v} (kein Remis)"),
    "btts_yes": ("Marcan los dos", "Both teams to score", "Ambas marcam", "Les deux équipes marquent", "Entrambe segnano",
                 "Beide Teams treffen"),
    "btts_no": ("No marcan los dos", "Both teams to score: no", "Ambas não marcam", "Les deux équipes ne marquent pas",
                "Non segnano entrambe", "Nicht beide Teams treffen"),
    "goles_over": ("Más de {n} goles", "Over {n} goals", "Mais de {n} gols", "Plus de {n} buts", "Più di {n} gol",
                   "Über {n} Tore"),
    "goles_under": ("Menos de {n} goles", "Under {n} goals", "Menos de {n} gols", "Moins de {n} buts", "Meno di {n} gol",
                    "Unter {n} Tore"),
    "equipo_over": ("Más de {n} goles de {x}", "{x}: over {n} goals", "{x}: mais de {n} gols", "{x} : plus de {n} buts",
                    "{x}: più di {n} gol", "{x}: über {n} Tore"),
    "equipo_under": ("Menos de {n} goles de {x}", "{x}: under {n} goals", "{x}: menos de {n} gols",
                     "{x} : moins de {n} buts", "{x}: meno di {n} gol", "{x}: unter {n} Tore"),
    "corners_over": ("Más de {n} córners", "Over {n} corners", "Mais de {n} escanteios", "Plus de {n} corners",
                     "Più di {n} calci d’angolo", "Über {n} Ecken"),
    "corners_under": ("Menos de {n} córners", "Under {n} corners", "Menos de {n} escanteios", "Moins de {n} corners",
                      "Meno di {n} calci d’angolo", "Unter {n} Ecken"),
    "corners_equipo_over": ("Más de {n} córners de {x}", "{x}: over {n} corners", "{x}: mais de {n} escanteios",
                            "{x} : plus de {n} corners", "{x}: più di {n} calci d’angolo", "{x}: über {n} Ecken"),
    "corners_equipo_under": ("Menos de {n} córners de {x}", "{x}: under {n} corners", "{x}: menos de {n} escanteios",
                             "{x} : moins de {n} corners", "{x}: meno di {n} calci d’angolo", "{x}: unter {n} Ecken"),
    "marca": ("Marca {x}", "{x} to score", "{x} marca", "{x} marque", "{x} segna", "{x} trifft"),
    "sin_apuesta": ("Gana {x} (empate devuelve)", "{x} to win (draw refunds)", "Vitória de {x} (empate devolve)",
                    "Victoire de {x} (nul remboursé)", "Vince {x} (pareggio rimborsato)", "{x} gewinnt (Remis: Einsatz zurück)"),
    "handicap": ("{x} {n} (hándicap)", "{x} {n} (handicap)", "{x} {n} (handicap)", "{x} {n} (handicap)",
                 "{x} {n} (handicap)", "{x} {n} (Handicap)"),
}


def _clave(mercado: str, seleccion: str, linea: float | None) -> tuple[str, str] | None:
    """(plantilla, lado del equipo) de un pronóstico; None si el mercado no tiene texto traducido."""
    if mercado == "h2h":
        return ("empate", "") if seleccion == "draw" else ("gana", seleccion)
    if mercado == "double_chance":
        return {"1X": ("doble", "home"), "X2": ("doble", "away"), "12": ("sin_empate", "")}.get(seleccion)
    if mercado == "btts":
        return f"btts_{seleccion}", ""
    if mercado == "spreads":
        return ("handicap" if linea else "sin_apuesta"), seleccion
    if mercado.startswith("team_totals_") and seleccion == "over" and linea in (None, .5):
        return "marca", mercado.removeprefix("team_totals_")
    for prefijo, base in (("team_totals_", "equipo"), ("corners_", "corners_equipo")):
        if mercado.startswith(prefijo):
            return f"{base}_{seleccion}", mercado.removeprefix(prefijo)
    base = {"totals": "goles", "corners": "corners"}.get(mercado)
    return (f"{base}_{seleccion}", "") if base else None


def texto_pick(fila: dict) -> dict[str, str] | None:
    """El pronóstico en los 6 idiomas; None si no se sabe traducir (entonces no se avisa de él)."""
    numero = None if fila.get("line") is None else float(fila["line"])
    clave = _clave(fila["market"], fila["selection"], numero)
    if clave is None or clave[0] not in _PICK:
        return None
    equipo = {"home": fila["local"], "away": fila["visitante"]}.get(clave[1], "")
    linea = "" if numero is None else f"{numero:{'+' if clave[0] == 'handicap' else ''}g}"
    return {lang: _PICK[clave[0]][i].format(l=fila["local"], v=fila["visitante"], x=equipo,
                                            n=linea if lang == "en" else linea.replace(".", ","))
            for i, lang in enumerate(_ORDEN)}


def hora_de_envio(ahora: datetime, zona: str | None, kind: str, dia: date, limite: datetime | None = None) -> datetime:
    """La hora local del tipo en el día del lote; ya, si pasó. Con `limite` se adelanta para no llegar después."""
    cuando = datetime.combine(dia, HORAS[kind], fn._zona(zona)).astimezone(timezone.utc)
    if limite is not None:
        cuando = min(cuando, limite)
    return max(cuando, ahora)


def sin_despertar(cuando: datetime, zona: str | None) -> datetime:
    """Si cae en el silencio por defecto, a las 09:30 locales siguientes."""
    local = cuando.astimezone(fn._zona(zona))
    if not fn.en_silencio(local.hour, *fn.SILENCIO):
        return cuando
    dia = local.date() + timedelta(days=local.hour >= fn.SILENCIO[0])
    return datetime.combine(dia, DE_MADRUGADA, local.tzinfo).astimezone(timezone.utc)


def destinatarios() -> list[dict]:
    """Cuentas con avisos activados y algún dispositivo, con su zona y si son VIP."""
    from .suscripciones import active_subscription
    filas = query("""SELECT DISTINCT ON (d.account_id) d.account_id, d.timezone, p.push_promo_consent_at IS NOT NULL AS promo
                     FROM push_devices d JOIN firebase_preferences p USING (account_id) JOIN accounts a USING (account_id)
                     WHERE d.enabled AND p.push_enabled AND a.status='active' ORDER BY d.account_id, d.updated_at DESC""")
    return [{**f, "vip": active_subscription(f["account_id"]) is not None} for f in filas]


def _aviso(cuenta: dict, kind: str, clave: str, expira: datetime, enviar: datetime, params: dict,
           match_id: str | None = None, sport: str | None = None) -> dict:
    return {"account_id": cuenta["account_id"], "event_key": f"{kind}:{clave}", "expires_at": expira, "enviar_en": enviar,
            "kind": kind, "params": params, "match_id": match_id, "sport": sport}


def pick_y_vip(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """El mejor pronóstico gratis del lote de hoy que aún no haya empezado a la hora del aviso. Al VIP, los suyos."""
    from ..api import mobile
    if not mobile.features()["alta_probabilidad"]["enabled"]:
        return []
    filas = mobile.high_rows()
    libres = mobile.cap_free(filas, mobile.allocations(filas, "alta_probabilidad"), ahora)
    hoy = [r for r in filas if r["batch_date"] == ahora.date() and r["kickoff_utc"] > ahora]
    if not hoy:
        return []
    sellado = query("SELECT created_at FROM prediction_batches WHERE chain_sha256=%s", (hoy[0]["chain_sha256"],))[0]["created_at"]
    gratis = sorted((r for r in hoy if mobile.pick_key(r) in libres), key=mobile._free_rank)
    out = []
    for c in cuentas:
        if c["vip"]:
            enviar = hora_de_envio(ahora, c["timezone"], "vip_listos", ahora.date())
            n = sum(r["kickoff_utc"] > enviar for r in hoy)
            if n:
                out.append(_aviso(c, "vip_listos", str(ahora.date()), max(r["kickoff_utc"] for r in hoy), enviar, {"n": n},
                                  sport="futbol"))
            continue
        enviar = hora_de_envio(ahora, c["timezone"], "pick_gratis", ahora.date())
        for r in gratis:
            texto = texto_pick(r)
            if texto and r["kickoff_utc"] > enviar + timedelta(minutes=15):
                out.append(_aviso(c, "pick_gratis", str(ahora.date()), r["kickoff_utc"], enviar, {
                    "partido": f"{r['local']} – {r['visitante']}", "seleccion": texto,
                    "prob": round(float(r["prob"]) * 100), "sellado_en": sellado.isoformat()},
                    r["match_id"], "futbol"))
                break
    return out


def escalera(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """El escalón gratis de hoy y, cuando termina, su resultado. Sin contenido: qué es se ve en la app."""
    from ..api import mobile
    informe = mobile.ladder()
    pasos = {f"{r['reto_id']}:{p['paso']}": (r, p) for r in informe["actuales"] for p in r["pasos"]}
    out = []
    for r, p in pasos.values():
        if p["outcome"] is not None or str(p.get("batch_date")) != str(ahora.date()) or p["kickoff_utc"] <= ahora:
            continue
        for c in cuentas:
            enviar = hora_de_envio(ahora, c["timezone"], "escalera", ahora.date(), p["kickoff_utc"] - MARGEN)
            out.append(_aviso(c, "escalera", str(ahora.date()), p["kickoff_utc"], enviar, {"escalon": p["paso"]}))
        break
    # Resultado del último escalón que se regaló: también si se falló.
    regalados = query("""SELECT f.pick_key, r.outcome, r.settled_at FROM mobile_free_allocations f
                         JOIN escalera_pasos p ON p.reto_id::text = split_part(f.pick_key, ':', 1)
                                              AND p.paso::text = split_part(f.pick_key, ':', 2)
                         JOIN escalera_resultados r ON r.paso_id = p.paso_id
                         WHERE f.stream='escalera' AND r.outcome IN ('win','loss') AND r.settled_at > %s
                         ORDER BY r.settled_at DESC LIMIT 1""", (ahora - timedelta(hours=6),))
    for f in regalados:
        params = {"anterior": int(f["pick_key"].split(":")[1]), "resultado": "acierto" if f["outcome"] == "win" else "fallo"}
        out += [_aviso(c, "escalera", f"resultado:{f['pick_key']}", f["settled_at"] + timedelta(hours=18),
                       sin_despertar(ahora, c["timezone"]), params)
                for c in cuentas]
    return out


def parley(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """El parley del día. Las cifras solo si ese ticket es gratis: con uno solo, es VIP (`parley_acceso`)."""
    from ..api.parley_acceso import aplicar_acceso
    from ..publish import parley_v2_datos
    informe = aplicar_acceso(parley_v2_datos.informe_publico_v2(1), False)
    if not informe["activo"]:
        return []
    for dia in informe["dias"]:
        if dia["ambito"] != "diario" or str(dia["dia"]) != str(ahora.date()):
            continue
        gratis = next((t for t in dia["tickets"] if t.get("gratis") and t.get("outcome") is None), None)
        if gratis is None or not gratis["patas"]:
            return []
        inicio = min(p["kickoff_utc"] for p in gratis["patas"])
        if inicio <= ahora:
            return []
        params = {"patas": len(gratis["patas"]), "prob": round(float(gratis["prob_total"]) * 100)}
        return [_aviso(c, "parley", str(dia["dia"]), inicio, 
                       hora_de_envio(ahora, c["timezone"], "parley", dia["dia"], inicio - MARGEN), params) for c in cuentas]
    return []


def resultados(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """Aciertos y total del lote, cuando está resuelto. Se avisa igual si fue un mal día."""
    from ..api import mobile
    out, filas = [], mobile.high_rows()
    for dia in (ahora.date() - timedelta(days=1), ahora.date()):
        lote = [r for r in filas if r["batch_date"] == dia]
        abiertos = sum(r["outcome"] is None for r in lote)
        # Un partido aplazado puede tardar días en anularse: al día siguiente basta con el 80 %.
        if not lote or (abiertos and (dia == ahora.date() or abiertos > len(lote) * .2)):
            continue
        cuentan = [r for r in lote if r["outcome"] in ("win", "loss")]
        if cuentan:
            params = {"aciertos": sum(r["outcome"] == "win" for r in cuentan), "total": len(cuentan)}
            expira = datetime.combine(dia, time(18), timezone.utc) + timedelta(days=1)
            out += [_aviso(c, "resumen_resultados", str(dia), expira, 
                           sin_despertar(hora_de_envio(ahora, c["timezone"], "resumen_resultados", dia), c["timezone"]), params, sport="futbol") for c in cuentas if expira > ahora]
    return out


def inicio_partido(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """Partidos que empiezan pronto y cuyo pronóstico desbloqueó esa persona."""
    from ..api import mobile
    pronto = {mobile.pick_key(r): r for r in mobile.high_rows()
              if ahora + timedelta(minutes=5) < r["kickoff_utc"] <= ahora + ANTES_DEL_PARTIDO}
    if not pronto or not cuentas:
        return []
    por_id, out = {c["account_id"]: c for c in cuentas}, {}
    for u in query("""SELECT account_id, pick_key FROM reward_unlocks WHERE stream='alta_probabilidad'
                      AND account_id = ANY(%s) AND pick_key = ANY(%s)""", (list(por_id), list(pronto))):
        r = pronto[u["pick_key"]]
        out[(u["account_id"], r["match_id"])] = _aviso(
            por_id[u["account_id"]], "inicio_partido", r["match_id"], r["kickoff_utc"], ahora,
            {"partido": f"{r['local']} – {r['visitante']}",
             "minutos": max(1, round((r["kickoff_utc"] - ahora).total_seconds() / 60))}, r["match_id"], "futbol")
    return list(out.values())


def monedas(ahora: datetime, cuentas: list[dict]) -> list[dict]:
    """Asistencia sin marcar a las 19:00 locales. Solo con consentimiento propio (Apple 4.5.4)."""
    from ..api import rewards
    cfg = rewards.settings()
    if not cfg["enabled"] or not cfg["attendance_enabled"]:
        return []
    out = []
    for c in cuentas:
        local = ahora.astimezone(fn._zona(c["timezone"]))
        if not c["promo"] or local.hour != HORAS["recordatorio_monedas"].hour:
            continue
        # El día de la asistencia es el UTC, igual que en `rewards.attendance`.
        for w in query("""SELECT w.last_attendance, w.streak FROM accounts a LEFT JOIN reward_wallets w USING (account_id)
                          WHERE a.account_id=%s AND a.email_verified_at IS NOT NULL""", (c["account_id"],)):
            if w["last_attendance"] == ahora.date():
                continue
            racha = (w["streak"] or 0) if w["last_attendance"] == ahora.date() - timedelta(days=1) else 0
            premio = cfg["attendance_coins"][racha % len(cfg["attendance_coins"])]
            out.append(_aviso(c, "recordatorio_monedas", str(local.date()), ahora + timedelta(hours=2), ahora,
                              {"monedas": int(premio)}))
    return out


PRODUCTORES = (pick_y_vip, escalera, parley, resultados, inicio_partido, monedas)


def producir(ahora: datetime | None = None, simular: bool = False, cuentas: list[dict] | None = None) -> dict:
    from ..api import mobile
    ahora = ahora or datetime.now(timezone.utc)
    if not simular and not mobile.features()["notificaciones"]["enabled"]:
        return {"estado": "apagado"}
    cuentas = destinatarios() if cuentas is None else cuentas
    out: dict = {"estado": "simulado" if simular else "activo", "cuentas": len(cuentas), "avisos": {}, "fallos": []}
    if not cuentas:
        return out
    hechos = set() if simular else {(r["account_id"], r["event_key"]) for r in query(
        """SELECT account_id, event_key FROM account_notifications
           WHERE account_id = ANY(%s) AND created_at > now()-interval '4 days'""", ([c["account_id"] for c in cuentas],))}
    for productor in PRODUCTORES:
        try:
            avisos = [a for a in productor(ahora, cuentas) if (a["account_id"], a["event_key"]) not in hechos]
            for a in avisos:
                fn._validar(a["kind"], a["params"], a["sport"])
                if not simular:
                    fn.enqueue(a["account_id"], a["event_key"], a["expires_at"], a["match_id"], a["sport"],
                               kind=a["kind"], params=a["params"], enviar_en=a["enviar_en"])
                out["avisos"][a["kind"]] = out["avisos"].get(a["kind"], 0) + 1
            if simular:
                out.setdefault("detalle", []).extend(avisos)
        except Exception as exc:  # noqa: BLE001 - un tipo roto no quita los demás
            log.exception("Avisos push: %s", productor.__name__)
            out["fallos"].append(f"{productor.__name__}: {type(exc).__name__}")
    return out


def resumen(dias: int = 28) -> list[dict]:
    """Enviados y abiertos (o leídos en la bandeja) por tipo, para quitar los que no funcionen."""
    return query("""SELECT n.kind, count(DISTINCT o.outbox_id) AS enviados,
                           count(DISTINCT n.notification_id) FILTER (WHERE n.read_at IS NOT NULL) AS abiertos
                    FROM account_notifications n JOIN notification_outbox o USING (notification_id)
                    WHERE o.sent_at > now()-make_interval(days=>%s) GROUP BY 1 ORDER BY 1""", (dias,))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--simular", action="store_true")
    parser.add_argument("--resumen", action="store_true")
    args = parser.parse_args()
    if args.resumen:
        print(json.dumps(resumen(), ensure_ascii=False))
        return
    if args.simular:
        prueba = [{"account_id": 0, "timezone": "America/Mexico_City", "promo": True, "vip": False},
                  {"account_id": 0, "timezone": "America/Mexico_City", "promo": False, "vip": True}]
        s = producir(simular=True, cuentas=prueba)
        for a in s.pop("detalle", []):
            print(a["enviar_en"].isoformat()[:16], a["kind"], "|".join(fn.textos(a["kind"], a["params"], "es", None, a["sport"])))
        print(json.dumps(s, ensure_ascii=False))
        return
    hecho = producir()
    if hecho["estado"] == "activo":
        hecho["envio"] = []
        for _ in range(20):                   # hasta 2.000 envíos por pasada
            hecho["envio"].append(fn.deliver(100))
            if not any(hecho["envio"][-1].values()):
                break
    print(json.dumps(hecho, ensure_ascii=False))
    if hecho.get("fallos"):
        raise SystemExit(1)                   # `firebase_operations.py deliver` avisa al titular


if __name__ == "__main__":
    main()
