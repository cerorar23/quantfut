"""Durable, bounded FCM delivery; notifications never contain protected picks.

Run `python -m qf.comercial.firebase_notificaciones --limit 30` from the trusted
server once configured. Delivery is at least once if the network acknowledgement
or database commit is lost; event_id remains stable across retries.

Reglas de envío (apps/mobile/docs/PLAN_NOTIFICACIONES_PUSH_20261119.md §5, titular 19-nov y 27-dic-2026):
- cada tipo de aviso tiene su canal Android, su nivel de interrupción iOS y su prioridad;
- tope de TOPE_DIARIO envíos de contenido por dispositivo y día local (`general` y `cuenta` no cuentan);
- horas de silencio locales: lo que cae dentro se retrasa al final del silencio o, si el aviso ya
  habrá caducado, se queda solo en la bandeja;
- cada tipo abre su sección de la app (`Tipo.ruta`) y puede salir a una hora concreta (`enviar_en`);
- los avisos de contenido esperan AGRUPAR y los que coinciden en un dispositivo salen en un solo envío;
- los datos de cada tipo están acotados (CLAVES): un aviso VIP no puede llevar el pronóstico, y ninguno
  lleva cuota.
Los productores llaman a `enqueue` solo DESPUÉS de sellar y publicar (no se reordena el pipeline).
"""
from __future__ import annotations

import argparse
import hashlib
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from ..api.mensajes import IDIOMAS, aviso_push
from ..db import conn
from .firebase import admin_app

SPORTS = ("futbol", "nba", "tenis")
ICONOS = {"futbol": "⚽", "nba": "🏀", "tenis": "🎾"}
TOPE_DIARIO = 7                 # decisión del titular, 27-dic-2026 (antes 5)
SILENCIO = (22, 8)              # horas locales; el pick gratis sale a las 08:00
AGRUPAR = timedelta(minutes=5)
ZONA_POR_DEFECTO = "America/Bogota"
# Los partidos de fútbol son «eu.ucl:2627:lille-galatasaray:20261021»; los de NBA y tenis, números.
_MATCH = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9_.:-]{0,119}$")
_CLAVE = re.compile(r"^[a-z_]{1,30}$")
_PROHIBIDO = re.compile(r"cuota|odds|price|precio")


@dataclass(frozen=True)
class Tipo:
    canal: str            # canal Android (la app lo crea; si no existe, FCM usa el de por defecto)
    etiqueta: str         # nombre en el aviso agrupado (clave de AVISOS_PUSH)
    prioridad: int        # menor = más importante al agrupar
    nivel: str = "active"  # interruption-level de iOS
    relevancia: float = 0.5
    contenido: bool = True  # cuenta para el tope y se puede apagar por tipo
    alta: bool = False    # prioridad FCM alta en Android (solo avisos urgentes y visibles)
    ruta: str | None = None  # sección que abre la app; con partido manda el partido
    diario: bool = True   # el siguiente del mismo tipo y día reemplaza al anterior


TIPOS = {
    "general": Tipo("quantfut_predictions", "aviso", 8, contenido=False, diario=False),
    "cuenta": Tipo("qf_cuenta", "cuenta", 0, relevancia=0.6, contenido=False, ruta="profile", diario=False),
    "vip_listos": Tipo("qf_vip", "VIP", 1, relevancia=0.9, ruta="high"),
    "pick_gratis": Tipo("qf_pick_gratis", "pick gratis", 2, relevancia=0.8, ruta="high"),
    "escalera": Tipo("qf_escalera_parley", "escalera", 3, relevancia=0.7, ruta="ladder"),
    "parley": Tipo("qf_escalera_parley", "parley", 4, relevancia=0.7, ruta="parley"),
    "inicio_partido": Tipo("qf_partidos", "inicio de partido", 5, relevancia=0.6, alta=True, ruta="high", diario=False),
    "resumen_resultados": Tipo("qf_resultados", "resultados", 6, nivel="passive", relevancia=0.3, ruta="history"),
    "recordatorio_monedas": Tipo("qf_monedas", "asistencia", 7, nivel="passive", relevancia=0.2, ruta="coins"),
}
POR_DEFECTO = ["pick_gratis", "escalera", "parley", "vip_listos", "resumen_resultados"]
ELEGIBLES = [k for k, t in TIPOS.items() if t.contenido]
SIEMPRE = [k for k, t in TIPOS.items() if not t.contenido]

# Datos que admite cada tipo. Nada más entra en el aviso (ni en la pantalla de bloqueo).
CLAVES = {
    "general": set(),
    "cuenta": {"motivo", "dias"},
    "pick_gratis": {"partido", "seleccion", "prob", "sellado_en"},
    "escalera": {"escalon", "anterior", "resultado"},
    "parley": {"patas", "prob"},
    "vip_listos": {"n"},
    "resumen_resultados": {"aciertos", "total"},
    "inicio_partido": {"partido", "minutos"},
    "recordatorio_monedas": {"monedas"},
}

# Condición SQL (alias n = aviso, p = preferencias) de que la cuenta quiere este aviso.
_PERMITIDO = """(n.sport IS NULL OR p.push_sports IS NULL OR n.sport = ANY(p.push_sports))
    AND (n.kind = ANY(%(siempre)s::text[])
         OR (p.push_kinds IS NULL AND n.kind = ANY(%(defecto)s::text[]))
         OR n.kind = ANY(p.push_kinds))
    AND (n.kind <> 'recordatorio_monedas' OR p.push_promo_consent_at IS NOT NULL)"""


def _zona(nombre: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(nombre or ZONA_POR_DEFECTO)
    except (ZoneInfoNotFoundError, ValueError):
        return ZoneInfo(ZONA_POR_DEFECTO)


def _entero(valor, minimo: int, maximo: int) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or not minimo <= valor <= maximo:
        raise ValueError("Invalid params")
    return valor


def textos(kind: str, params: dict, lang: str, zona: str | None = None,
           sport: str | None = None) -> tuple[str, str]:
    """(título, cuerpo) del aviso en `lang`, con las horas en la zona del dispositivo."""
    p = {k: (v.get(lang) or v["es"]) if isinstance(v, dict) else v for k, v in params.items()}

    def t(plantilla, **datos):
        return aviso_push(plantilla, lang, **datos)

    if kind == "general":
        return t("Nuevo aviso"), t("Abre la app para consultar la información disponible.")
    if kind == "pick_gratis":
        sellado = datetime.fromisoformat(p["sellado_en"])
        if sellado.tzinfo is None:
            raise ValueError("Invalid params")
        hora = sellado.astimezone(_zona(zona)).strftime("%H:%M")
        return (t("{icono} Pick gratis de hoy", icono=ICONOS.get(sport or "", "⚽")),
                t("{partido}: {seleccion} · Prob. {prob} % · sellado {hora}", partido=p["partido"],
                  seleccion=p["seleccion"], prob=_entero(p["prob"], 1, 99), hora=hora))
    if kind == "escalera":
        escalon, anterior, resultado = p.get("escalon"), p.get("anterior"), p.get("resultado")
        partes = []
        if escalon is not None:
            partes.append(t("Ya está sellado el siguiente escalón."))
        if resultado is not None:
            if resultado not in ("acierto", "fallo"):
                raise ValueError("Invalid params")
            plantilla = "Escalón {anterior}: acertado." if resultado == "acierto" else "Escalón {anterior}: fallado."
            partes.append(t(plantilla, anterior=_entero(anterior, 1, 99)))
        if not partes:
            raise ValueError("Invalid params")
        titulo = (t("🪜 Escalera · escalón {escalon}", escalon=_entero(escalon, 1, 99))
                  if escalon is not None else t("🪜 Escalera"))
        return titulo, " ".join(partes)
    if kind == "parley":
        return (t("🎯 Parley del día listo"),
                t("{patas} partidos · prob. conjunta {prob} %", patas=_entero(p["patas"], 2, 20),
                  prob=_entero(p["prob"], 1, 99)))
    if kind == "vip_listos":
        return (t("👑 Pronósticos VIP sellados"),
                t("Tus {n} pronósticos VIP de hoy ya están sellados.", n=_entero(p["n"], 1, 500)))
    if kind == "resumen_resultados":
        total = _entero(p["total"], 1, 500)
        return (t("📊 Resultados del día"),
                t("{aciertos} de {total} acertados.", aciertos=_entero(p["aciertos"], 0, total), total=total))
    if kind == "inicio_partido":
        if not isinstance(p["partido"], str) or not p["partido"]:
            raise ValueError("Invalid params")
        return t("Empieza en {minutos} min", minutos=_entero(p["minutos"], 1, 180)), p["partido"]
    if kind == "recordatorio_monedas":
        return (t("Asistencia pendiente"),
                t("Marca tu asistencia de hoy: +{monedas} monedas.", monedas=_entero(p["monedas"], 1, 100000)))
    if kind == "cuenta":
        motivo = p["motivo"]
        if motivo == "vip_caduca":
            return (t("Tu VIP caduca en {dias} días", dias=_entero(p["dias"], 1, 60)),
                    t("Revisa tu suscripción en la tienda."))
        if motivo == "vip_no_renovado":
            return t("No se pudo renovar tu VIP"), t("Revisa tu suscripción en la tienda.")
        if motivo == "cuenta_verificada":
            return t("Cuenta verificada"), t("Ya puedes usar todas las funciones.")
    raise ValueError("Invalid params")


def _validar(kind: str, params: dict, sport: str | None) -> None:
    if not isinstance(params, dict) or set(params) - CLAVES[kind]:
        raise ValueError("Invalid params")
    for clave, valor in params.items():
        if not _CLAVE.fullmatch(clave) or _PROHIBIDO.search(clave):
            raise ValueError("Invalid params")
        if isinstance(valor, dict) and ("es" not in valor or set(valor) - set(IDIOMAS)):
            raise ValueError("Invalid params")
        for v in (valor.values() if isinstance(valor, dict) else [valor]):
            if not (v is None or isinstance(v, (bool, int, float)) or (isinstance(v, str) and len(v) <= 160)):
                raise ValueError("Invalid params")
    try:
        for lang in IDIOMAS:
            textos(kind, params, lang, None, sport)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError("Invalid params") from exc


def enqueue(account_id: int, event_key: str, expires_at: datetime,
            match_id: str | None = None, sport: str | None = None, *,
            kind: str = "general", params: dict | None = None, enviar_en: datetime | None = None) -> int:
    """Only trusted server code may enqueue an already-authorized publication.

    `sport` ('futbol'|'nba'|'tenis') respeta `firebase_preferences.push_sports`; sin deporte el aviso es
    general y no se filtra. `kind` respeta `push_kinds` (NULL = POR_DEFECTO). El aviso queda en la
    bandeja aunque el push de ese deporte o tipo esté apagado. `enviar_en` retrasa el envío (no la bandeja)."""
    params = params or {}
    if sport is not None and sport not in SPORTS:
        raise ValueError("Invalid sport")
    if kind not in TIPOS:
        raise ValueError("Invalid kind")
    if not event_key or len(event_key) > 200:
        raise ValueError("Invalid event key")
    if expires_at.tzinfo is None or expires_at <= datetime.now(timezone.utc):
        raise ValueError("Notification must expire in the future")
    if match_id is not None and not _MATCH.fullmatch(match_id):
        raise ValueError("Invalid match identifier")
    _validar(kind, params, sport)
    from psycopg.types.json import Jsonb
    with conn() as c:
        prefs = c.execute(
            """SELECT p.language, (SELECT d.timezone FROM push_devices d WHERE d.account_id=p.account_id
                                    ORDER BY d.updated_at DESC LIMIT 1) AS timezone
               FROM firebase_preferences p WHERE p.account_id=%s""", (account_id,)).fetchone()
        title, body = textos(kind, params, prefs["language"] if prefs else "es",
                             prefs["timezone"] if prefs else None, sport)
        notification = c.execute(
            """INSERT INTO account_notifications (account_id,event_key,title,body,match_id,expires_at,sport,kind,params)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (account_id,event_key)
               DO NOTHING RETURNING notification_id""",
            (account_id, event_key, title, body, match_id, expires_at, sport, kind, Jsonb(params))).fetchone()
        if not notification:
            return c.execute("SELECT notification_id FROM account_notifications WHERE account_id=%s AND event_key=%s",
                             (account_id, event_key)).fetchone()["notification_id"]
        notification_id = notification["notification_id"]
        c.execute(
            f"""INSERT INTO notification_outbox (notification_id,installation_id,account_id,next_attempt_at)
                SELECT n.notification_id,d.installation_id,d.account_id,
                       GREATEST(now()+%(espera)s, coalesce(%(enviar_en)s::timestamptz, now()))
                FROM account_notifications n
                JOIN push_devices d ON d.account_id=n.account_id
                JOIN firebase_preferences p ON p.account_id=n.account_id
                JOIN accounts a ON a.account_id=n.account_id
                WHERE n.notification_id=%(id)s AND d.enabled AND p.push_enabled AND a.status='active'
                AND {_PERMITIDO}
                ON CONFLICT DO NOTHING""",
            {"id": notification_id, "espera": AGRUPAR if TIPOS[kind].contenido else timedelta(0),
             "siempre": SIEMPRE, "defecto": POR_DEFECTO, "enviar_en": enviar_en})
        return notification_id


def _colapso(kind: str, notification_id: int, local: datetime) -> str:
    """Mismo identificador = el aviso nuevo reemplaza al anterior (tag Android, apns-collapse-id)."""
    if TIPOS[kind].diario:
        return f"{kind}:{local:%Y-%m-%d}"
    return f"{kind}:{hashlib.sha1(str(notification_id).encode()).hexdigest()[:16]}"


def _mensaje(token: str, titulo: str, cuerpo: str, data: dict, tipo: Tipo, hilo: str,
             expira: datetime, colapso: str):
    from firebase_admin import messaging
    ttl = max(0, int((expira - datetime.now(timezone.utc)).total_seconds()))
    return messaging.Message(
        token=token, data=data,
        notification=messaging.Notification(title=titulo, body=cuerpo),
        android=messaging.AndroidConfig(
            ttl=timedelta(seconds=ttl), priority="high" if tipo.alta else "normal",
            notification=messaging.AndroidNotification(channel_id=tipo.canal, tag=colapso)),
        apns=messaging.APNSConfig(
            headers={"apns-expiration": str(int(expira.timestamp())), "apns-collapse-id": colapso,
                     "apns-priority": "5" if tipo.nivel == "passive" else "10"},
            payload=messaging.APNSPayload(aps=messaging.Aps(
                thread_id=hilo,
                custom_data={"interruption-level": tipo.nivel, "relevance-score": tipo.relevancia}))),
    )


def message_for(row: dict, ahora: datetime | None = None):
    """Un aviso para un dispositivo, en su idioma y su hora local."""
    kind = row.get("kind") or "general"
    local = (ahora or datetime.now(timezone.utc)).astimezone(_zona(row.get("timezone")))
    title, body = textos(kind, row.get("params") or {}, row["language"], row.get("timezone"), row.get("sport"))
    data = {"event_id": str(row["notification_id"])}
    if kind != "general":
        data["kind"] = kind
    if row["match_id"]:
        data.update(route="match", match_id=row["match_id"])
    elif TIPOS[kind].ruta:
        data["route"] = TIPOS[kind].ruta
    return _mensaje(row["token"], title, body, data, TIPOS[kind], kind, row["expires_at"],
                    _colapso(kind, row["notification_id"], local))


def grouped_message_for(device: dict, rows: list[dict], ahora: datetime | None = None):
    """Varios avisos que coinciden en un dispositivo salen en un solo envío que abre la bandeja."""
    rows = sorted(rows, key=lambda r: TIPOS[r["kind"]].prioridad)
    lang = device["language"]
    local = (ahora or datetime.now(timezone.utc)).astimezone(_zona(device.get("timezone")))
    etiquetas = list(dict.fromkeys(aviso_push(TIPOS[r["kind"]].etiqueta, lang) for r in rows))
    return _mensaje(device["token"], aviso_push("Novedades de hoy", lang),
                    aviso_push("{n} avisos nuevos: {lista}.", lang, n=len(rows), lista=", ".join(etiquetas)),
                    {"event_id": str(rows[0]["notification_id"]), "kind": "varios", "route": "inbox"},
                    TIPOS[rows[0]["kind"]], "varios", max(r["expires_at"] for r in rows),
                    f"varios:{local:%Y-%m-%d}")


def en_silencio(hora: int, inicio: int, fin: int) -> bool:
    if inicio == fin:
        return False
    return inicio <= hora < fin if inicio < fin else (hora >= inicio or hora < fin)


def fin_del_silencio(local: datetime, fin: int) -> datetime:
    salida = local.replace(hour=fin, minute=0, second=0, microsecond=0)
    if salida <= local:
        salida += timedelta(days=1)
    return salida.astimezone(timezone.utc)


def _descartar(c, ids: list[int], motivo: str) -> None:
    if ids:
        c.execute("UPDATE notification_outbox SET attempts=8,last_error=%s WHERE outbox_id = ANY(%s)", (motivo, ids))


def deliver(limit: int = 30, ahora: datetime | None = None) -> dict:
    """Hasta `limit` envíos FCM. Cada envío lleva todos los avisos pendientes de un dispositivo."""
    from firebase_admin import messaging
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    summary = {"sent": 0, "grouped": 0, "retry": 0, "postponed": 0, "discarded": 0}
    for _ in range(limit):
        with conn() as c:
            item = c.execute(
                """SELECT o.installation_id FROM notification_outbox o WHERE sent_at IS NULL AND attempts<8
                   AND next_attempt_at<=now() ORDER BY next_attempt_at, outbox_id LIMIT 1
                   FOR UPDATE SKIP LOCKED""").fetchone()
            if not item:
                break
            # Lock the device until delivery is acknowledged; ownership/preferences are rechecked
            # for every attempt.
            device = c.execute(
                """SELECT d.installation_id,d.account_id,d.token,d.language,d.timezone,p.quiet_start,p.quiet_end
                   FROM push_devices d JOIN firebase_preferences p USING(account_id)
                   JOIN accounts a USING(account_id)
                   WHERE d.installation_id=%s AND d.enabled AND p.push_enabled AND a.status='active'
                   FOR UPDATE OF d,p,a""", (item["installation_id"],)).fetchone()
            rows = c.execute(
                f"""SELECT o.outbox_id,o.attempts,n.notification_id,n.kind,n.params,n.sport,n.match_id,
                           n.expires_at,
                           (n.expires_at>now() AND o.account_id=%(account)s AND {_PERMITIDO}) AS valid
                    FROM notification_outbox o
                    JOIN account_notifications n ON n.notification_id=o.notification_id AND n.account_id=o.account_id
                    JOIN firebase_preferences p ON p.account_id=o.account_id
                    WHERE o.installation_id=%(installation)s AND o.sent_at IS NULL AND o.attempts<8
                    AND o.next_attempt_at<=now()
                    FOR UPDATE OF o SKIP LOCKED""",
                {"installation": item["installation_id"], "account": device["account_id"] if device else None,
                 "siempre": SIEMPRE, "defecto": POR_DEFECTO}).fetchall()
            valid = [r for r in rows if device and r["valid"]]
            invalid = [r["outbox_id"] for r in rows if not (device and r["valid"])]
            _descartar(c, invalid, "expired_or_disabled")
            summary["discarded"] += len(invalid)
            if not valid:
                continue
            now = ahora or datetime.now(timezone.utc)
            local = now.astimezone(_zona(device["timezone"]))
            if en_silencio(local.hour, device["quiet_start"], device["quiet_end"]):
                salida = fin_del_silencio(local, device["quiet_end"])
                later = [r["outbox_id"] for r in valid if r["expires_at"] > salida]
                if later:
                    c.execute("UPDATE notification_outbox SET next_attempt_at=%s WHERE outbox_id = ANY(%s)",
                              (salida, later))
                _descartar(c, [r["outbox_id"] for r in valid if r["expires_at"] <= salida], "quiet_hours")
                summary["postponed"] += len(later)
                summary["discarded"] += len(valid) - len(later)
                continue
            content = [r for r in valid if TIPOS[r["kind"]].contenido]
            if content:
                day_start = local.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(timezone.utc)
                used = c.execute(
                    """SELECT count(DISTINCT o.push_id) AS n FROM notification_outbox o
                       JOIN account_notifications n USING (notification_id)
                       WHERE o.installation_id=%s AND o.sent_at>=%s AND NOT (n.kind = ANY(%s::text[]))""",
                    (item["installation_id"], day_start, SIEMPRE)).fetchone()["n"]
                if used >= TOPE_DIARIO:
                    # Siguen en la bandeja de la app; solo no suenan.
                    _descartar(c, [r["outbox_id"] for r in content], "daily_cap")
                    summary["discarded"] += len(content)
                    valid = [r for r in valid if not TIPOS[r["kind"]].contenido]
                    if not valid:
                        continue
            ids = [r["outbox_id"] for r in valid]
            if len(valid) == 1:
                message = message_for({**device, **valid[0]}, now)
            else:
                message = grouped_message_for(device, valid, now)
            try:
                messaging.send(message, app=admin_app())
            except (messaging.UnregisteredError, messaging.SenderIdMismatchError):
                c.execute("UPDATE push_devices SET enabled=false WHERE installation_id=%s AND account_id=%s",
                          (device["installation_id"], device["account_id"]))
                _descartar(c, ids, "invalid_token")
                summary["discarded"] += len(ids)
            except Exception:
                # Do not store exception text: provider messages can contain tokens.
                for r in valid:
                    delay = min(3600, 30 * 2 ** r["attempts"])
                    c.execute("UPDATE notification_outbox SET attempts=attempts+1,last_error='delivery_failed',"
                              "next_attempt_at=now()+make_interval(secs=>%s) WHERE outbox_id=%s",
                              (delay, r["outbox_id"]))
                summary["retry"] += len(valid)
            else:
                c.execute("UPDATE notification_outbox SET sent_at=now(),attempts=attempts+1,last_error=NULL,"
                          "push_id=%s WHERE outbox_id = ANY(%s)", (uuid.uuid4(), ids))
                summary["sent"] += 1
                summary["grouped"] += len(valid) - 1
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=30)
    print(deliver(parser.parse_args().limit))
