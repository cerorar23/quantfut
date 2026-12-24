"""Resultados y box score desde PropLine, respaldo de la caja oficial (ESPN bloquea desde el 2-dic-2026 y Scrapfly es caro).

A diferencia de las cuotas (`propline.py`), sí pide al proveedor: `/scores` una vez y `/events/{id}/stats` por cada partido
terminado que aún no tenga caja de jugadores: el marcador solo no basta (del 23 al 28-nov-2026 lo trajo ESPN, la oficial respondió 403
y 30 partidos se quedaron sin jugadores). La prioridad de `propline` es la más baja: cuando llega la caja oficial, gana ella.
No trae titulares, árbitros ni asistencia. Todo se guarda con la hora real de recepción.
"""
from datetime import date, datetime, timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from .. import carga, equipos, identidad
from ..carga import DatoNuevo
from .propline import NOMBRES

FUENTE = "propline"
ET = ZoneInfo("America/New_York")
BASE = "https://api.prop-line.com"
RUTA = "/v1/sports/basketball_nba"
# estadística de PropLine → métrica canónica
JUGADOR = {"points": "puntos", "rebounds": "rebotes", "assists": "asistencias", "steals": "robos", "blocks": "tapones",
           "turnovers": "perdidas", "personal_fouls": "faltas", "field_goals_made": "tiros_campo_anotados",
           "field_goals_attempted": "tiros_campo_intentados", "threes": "triples_anotados",
           "threes_attempted": "triples_intentados", "free_throws_made": "tiros_libres_anotados",
           "free_throws_attempted": "tiros_libres_intentados", "offensive_rebounds": "rebotes_ofensivos",
           "defensive_rebounds": "rebotes_defensivos", "minutes": "minutos"}


def _leer(caja: dict, evento: dict):
    """(marcador por lado, {player_id: (nombre, tricode, stats)}, parciales); ValueError si la caja no cuadra."""
    if caja.get("status") != "final" or str(caja.get("id")) != str(evento["id"]):
        raise ValueError("la caja no es el final de este partido")
    total = {lado: caja[f"{lado}_score"] for lado in ("home", "away")}
    if total != {lado: evento[f"{lado}_score"] for lado in ("home", "away")}:
        raise ValueError("el marcador de la caja no coincide con /scores")
    partido = {s["stat_type"]: s["stat_value"] for s in caja["stats"] if not s.get("player_id")}
    jugadores: dict = {}
    for s in caja["stats"]:
        pid = s.get("player_id") or ""
        if pid.startswith("nba:") and s["stat_type"] in JUGADOR:
            tri = equipos.canonico(FUENTE, s["team_abbr"])
            jugadores.setdefault(pid[4:], (s["player_name"], tri, {}))[2][JUGADOR[s["stat_type"]]] = float(s["stat_value"])
    prorrogas = int(partido["overtime_periods"])
    cuartos = {lado: [partido[f"period_q{q}_{lado}"] for q in range(1, 5)] for lado in ("home", "away")}
    for lado in ("home", "away"):
        tri = NOMBRES[evento[f"{lado}_team"]]
        anotados = sum(j[2].get("puntos", 0) for j in jugadores.values() if j[1] == tri)
        if anotados != total[lado]:
            raise ValueError(f"los puntos de los jugadores de {tri} ({anotados:g}) no suman {total[lado]}")
        if sum(cuartos[lado]) > total[lado] or (prorrogas == 0 and sum(cuartos[lado]) != total[lado]):
            raise ValueError(f"los cuartos de {tri} no cuadran con el marcador")
    return total, jugadores, (cuartos, prorrogas)


def capturar(db, obtener, raiz: Path, ahora: datetime, dias: int = 3, desde: date | None = None, hasta: date | None = None) -> dict:
    """`obtener(ruta)` devuelve (estado, cuerpo). Solo pide cajas de partidos finales que aún no tienen minutos de ningún jugador.
    `desde`/`hasta` recuperan un tramo antiguo (fechas UTC); la recepción guardada sigue siendo `ahora`, nunca la del partido."""
    resumen = {"ok": True, "cargados": 0, "ya_tenian": 0, "fallidos": 0, "datos": 0}
    desde, hasta = desde or (ahora - timedelta(days=dias)).date(), hasta or ahora.date()
    if desde > hasta:
        raise ValueError(f"tramo vacío: {desde} > {hasta}")
    ruta = f"{RUTA}/scores?date_from={desde}&date_to={hasta}"

    def fallo(objetivo: str, error: str, estado: int | None = None):
        carga.registrar_captura(db, fuente=FUENTE, objetivo=objetivo, fase="final", solicitado_en=ahora, ok=False,
                                recibido_en=ahora, http_status=estado, error=error[:300])
        resumen["fallidos"] += 1
        resumen["ok"] = False
        db.commit()

    estado, cuerpo = obtener(ruta)
    if estado != 200:
        fallo(ruta, f"HTTP {estado}", estado)
        return resumen
    for e in json.loads(cuerpo):
        if e.get("status") != "final" or e.get("home_team") not in NOMBRES or e.get("away_team") not in NOMBRES:
            continue
        fecha = datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00")).astimezone(ET).date()
        local, visitante = (identidad.equipo(db, NOMBRES[e[k]]) for k in ("home_team", "away_team"))
        partido = identidad.partido(db, FUENTE, str(e["id"]), fecha, local, visitante, identidad.temporada(fecha))
        if db.execute("SELECT EXISTS (SELECT 1 FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE d.partido_id = %s "
                      "AND m.nombre = 'minutos' AND d.fase = 'final' AND d.valor > 0)", (partido,)).fetchone()[0]:
            resumen["ya_tenian"] += 1
            continue
        objetivo = f"{RUTA}/events/{e['id']}/stats"
        estado, cuerpo = obtener(objetivo)
        if estado != 200:
            fallo(objetivo, f"HTTP {estado}", estado)
            continue
        try:
            total, jugadores, (cuartos, prorrogas) = _leer(json.loads(cuerpo), e)
        except (KeyError, ValueError, TypeError) as error:
            fallo(objetivo, f"{type(error).__name__}: {error}", 200)
            continue
        original, huella = carga.guardar_original(raiz, FUENTE, cuerpo, ahora)
        captura = carga.registrar_captura(db, fuente=FUENTE, objetivo=objetivo, fase="final", solicitado_en=ahora, ok=True,
                                          recibido_en=ahora, http_status=200, sha256=huella, bytes_=len(cuerpo), ruta=original)
        base = dict(partido_id=partido, fase="final", fuente=FUENTE, recibido_en=ahora, captura_id=captura)
        filas = [DatoNuevo(entidad_id=partido, metrica="estado_partido", etiqueta="final", **base),
                 DatoNuevo(entidad_id=partido, metrica="prorrogas", valor=float(prorrogas), **base)]
        for lado, equipo in (("home", local), ("away", visitante)):
            filas.append(DatoNuevo(entidad_id=equipo, metrica="puntos", valor=float(total[lado]), **base))
            filas += [DatoNuevo(entidad_id=equipo, metrica="puntos", periodo=q, valor=float(v), **base)
                      for q, v in enumerate(cuartos[lado], start=1)]
        for pid, (nombre, tri, stats) in jugadores.items():
            jugador = identidad.jugador(db, "nba_oficial", pid, nombre)
            jugo = stats.get("minutos", 0) > 0
            suyo = dict(base, entidad_id=jugador)
            filas.append(DatoNuevo(metrica="equipo_del_jugador", valor=float(identidad.equipo(db, tri)), **suyo))
            filas.append(DatoNuevo(metrica="jugo", valor=1.0 if jugo else 0.0, **suyo))
            if jugo:
                filas += [DatoNuevo(metrica=m, valor=v, **suyo) for m, v in stats.items()]
        resumen["datos"] += carga.guardar_datos(db, filas)
        resumen["cargados"] += 1
        db.commit()                                 # cada partido por separado: un fallo no pierde los anteriores
    return resumen


def obtener_http(clave: str):
    """La clave solo se envía a `BASE`; las rutas son siempre relativas."""
    import httpx

    def obtener(ruta: str) -> tuple[int, bytes]:
        r = httpx.get(BASE + ruta, headers={"X-API-Key": clave, "Accept": "application/json",
                                            "User-Agent": "QuantFut-NBA/1"}, timeout=120)
        return r.status_code, r.content

    return obtener


def leer_clave(ruta: Path) -> str:
    texto = ruta.read_text(encoding="utf-8-sig").strip()
    if "=" not in texto:
        return texto
    pares = dict(x.split("=", 1) for x in texto.splitlines() if "=" in x and not x.lstrip().startswith("#"))
    return pares.get("PROPLINE_API_KEY", pares.get("PROPLINE_KEY", "")).strip().strip("\"'")
