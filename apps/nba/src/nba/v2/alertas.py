"""Alertas operativas del motor por el canal privado existente (Telegram, `TG_ALERT_CHAT`; decisión del titular del 2-oct-2026).

Solo avisan de lo que requiere atención: un partido que falló, un partido que empezó sin sello, la historia atrasada (captura caída) y
la salud de la captura (`salud`), que se mira aparte porque sin partidos que sellar el motor no tiene nada que reportar.
Cada alerta se manda una vez por (tipo, partido) y día: el estado se guarda en un JSON para que el cron de cada 5 minutos no repita.
Sin canal configurado (`NBA_ALERTA_TG_TOKEN` y `NBA_ALERTA_CHAT`) no envía nada y devuelve los mensajes para el registro.
"""
from datetime import datetime, timedelta, UTC
import json
from pathlib import Path
import urllib.parse
import urllib.request

RAZONES = {"ya_empezo_sin_sello": "empezó sin pronóstico sellado", "historia_atrasada": "no se sella: la captura de resultados está atrasada",
          "equipo_sin_resultados_recientes": "no se sella: a uno de sus equipos le faltan resultados recientes"}

HORAS_SIN_CAPTURA = 6
# El parte oficial no existe hasta que la NBA lo publica (10 h de 403 en una noche normal); los finales solo se piden tras los partidos.
HORAS_PROPIAS = {("nba_oficial", "pre"): 14, ("nba_oficial", "final"): 36, ("propline", "final"): 36}
SIEMPRE_ACTIVOS = (("rotowire", "pre"), ("propline", "pre"), ("nba_oficial", "pre"))  # con partidos cerca piden aunque no haya nada nuevo
DIAS_SIN_RESULTADO = 7   # ventana hacia atrás: un hueco viejo no avisa para siempre


def salud(db, ahora: datetime) -> list[tuple[str, str]]:
    """[(clave, texto)]: colectores sin captura correcta desde hace horas y partidos terminados sin resultado hace más de un día."""
    return _colectores_caidos(db, ahora) + _sin_resultado(db, ahora)


def _colectores_caidos(db, ahora: datetime) -> list[tuple[str, str]]:
    """Cuenta desde el primer fallo posterior al último éxito (un parón sin peticiones no es una caída). Los `SIEMPRE_ACTIVOS` avisan
    además si dejan de pedir habiendo partidos entre ayer y mañana: así se ve un cron muerto."""
    hay_partidos = db.execute("SELECT EXISTS (SELECT 1 FROM nba.entidad WHERE tipo = 'partido' AND canonica_id = entidad_id "
                              "AND fecha_juego_et BETWEEN %s AND %s)",
                              ((ahora - timedelta(days=1)).date(), (ahora + timedelta(days=1)).date())).fetchone()[0]
    filas = db.execute(
        "WITH c AS (SELECT fuente, fase, ok, solicitado_en AS t, http_status FROM nba.captura "
        "           WHERE fase IN ('pre','cierre','final') AND solicitado_en <= %(ahora)s), "
        "u AS (SELECT fuente, fase, max(t) FILTER (WHERE ok) AS exito, max(t) AS peticion FROM c GROUP BY fuente, fase) "
        "SELECT u.fuente, u.fase, u.exito, u.peticion, min(c.t), (array_agg(c.http_status ORDER BY c.t DESC))[1] "
        "FROM u LEFT JOIN c ON c.fuente = u.fuente AND c.fase = u.fase AND NOT c.ok AND (u.exito IS NULL OR c.t > u.exito) "
        "WHERE u.peticion > %(ahora)s - interval '7 days' GROUP BY u.fuente, u.fase, u.exito, u.peticion ORDER BY 1, 2",
        {"ahora": ahora}).fetchall()
    salida = []
    for fuente, fase, exito, peticion, primer_fallo, http in filas:
        limite = timedelta(hours=HORAS_PROPIAS.get((fuente, fase), HORAS_SIN_CAPTURA))
        fallando = primer_fallo is not None and ahora - primer_fallo >= limite and ahora - peticion < timedelta(hours=24)
        callado = hay_partidos and (fuente, fase) in SIEMPRE_ACTIVOS and ahora - peticion >= limite
        if not (fallando or callado):
            continue
        desde = f"hace {int((ahora - exito).total_seconds() // 3600)} h" if exito else "nunca"
        detalle = "no está pidiendo" if not fallando else f"falla (HTTP {http})" if http else "falla"
        salida.append((f"captura:{fuente}:{fase}",
                       f"NBA captura: {fuente} ({fase}) {detalle}; última captura correcta: {desde}"))
    return salida


def _sin_resultado(db, ahora: datetime) -> list[tuple[str, str]]:
    """Fin estimado: salto + 3 h; sin hora, las 06:00 ET del día siguiente. Aplazados y cancelados no cuentan."""
    filas = db.execute(
        "SELECT p.fecha_juego_et, p.atributos->>'visitante', p.atributos->>'local' FROM nba.entidad p "
        "CROSS JOIN LATERAL (SELECT coalesce((SELECT to_timestamp(d.valor) + interval '3 hours' FROM nba.dato d "
        "  JOIN nba.metrica m USING (metrica_id) WHERE d.partido_id = p.entidad_id AND m.nombre = 'inicio_programado_utc' "
        "  ORDER BY d.recibido_en DESC, d.dato_id DESC LIMIT 1), "
        "  ((p.fecha_juego_et + 1)::timestamp + interval '6 hours') AT TIME ZONE 'America/New_York') AS fin) t "
        "WHERE p.tipo = 'partido' AND p.canonica_id = p.entidad_id AND p.fecha_juego_et >= %(desde)s "
        "AND t.fin < %(ahora)s - interval '1 day' "
        "AND NOT EXISTS (SELECT 1 FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE d.partido_id = p.entidad_id "
        "  AND d.fase = 'final' AND m.nombre = 'puntos') "
        "AND coalesce((SELECT d.etiqueta FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE d.partido_id = p.entidad_id "
        "  AND m.nombre = 'estado_partido' ORDER BY d.recibido_en DESC, d.dato_id DESC LIMIT 1), '') "
        "  NOT IN ('aplazado', 'cancelado') "
        "ORDER BY p.fecha_juego_et, 2",
        {"desde": (ahora - timedelta(days=DIAS_SIN_RESULTADO)).date(), "ahora": ahora}).fetchall()
    if not filas:
        return []
    ejemplos = ", ".join(f"{visitante} en {local} ({fecha:%d-%m})" for fecha, visitante, local in filas[:5])
    resto = f" y {len(filas) - 5} más" if len(filas) > 5 else ""
    return [("sin_resultado", f"NBA: {len(filas)} partidos terminados hace más de un día siguen sin resultado: {ejemplos}{resto}")]


def mensajes(resumen: dict) -> list[tuple[str, str]]:
    """[(clave de deduplicación, texto)] para lo que merece alerta en un resumen del motor."""
    salida = list(resumen.get("salud", []))
    for e in resumen.get("errores", []):
        salida.append((f"error:{e['partido']}", f"NBA motor: error en el partido {e['partido']}: {e['error'][:200]}"))
    for o in resumen.get("omitidos", []):
        salida.append((f"{o['razon']}:{o['partido']}", f"NBA motor: el partido {o['partido']} {RAZONES.get(o['razon'], o['razon'])}"))
    return salida


def _enviar_telegram(token: str, chat: str, texto: str) -> None:
    datos = urllib.parse.urlencode({"chat_id": chat, "text": texto}).encode()
    urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=datos), timeout=15).read()


def procesar(resumen: dict, estado: Path | None, token: str | None, chat: str | None, enviar=None, ahora: datetime | None = None) -> list[str]:
    """Manda las alertas nuevas del día y devuelve los textos (enviados o pendientes de canal)."""
    dia = (ahora or datetime.now(UTC)).date().isoformat()
    vistos = {}
    if estado and estado.exists():
        try:
            vistos = json.loads(estado.read_text(encoding="utf8"))
        except ValueError:
            vistos = {}
    nuevos = []
    for clave, texto in mensajes(resumen):
        if vistos.get(clave) == dia:
            continue
        nuevos.append(texto)
        if token and chat:
            (enviar or _enviar_telegram)(token, chat, texto)
        vistos[clave] = dia
    if estado and nuevos:
        estado.write_text(json.dumps({k: v for k, v in vistos.items() if v == dia}), encoding="utf8")
    return nuevos
