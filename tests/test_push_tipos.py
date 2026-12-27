"""Avisos push por tipo (P1 de apps/mobile/docs/PLAN_NOTIFICACIONES_PUSH_20261119.md), sin base de datos."""
import inspect
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from qf.api import firebase as api
from qf.api.mensajes import IDIOMAS
from qf.comercial import firebase_notificaciones as notif
from qf.comercial.firebase_notificaciones import enqueue, message_for, textos

FUTURO = datetime.now(timezone.utc) + timedelta(hours=3)
PICK = {"partido": "Ecuador – Bolivia", "seleccion": {"es": "Bolivia +2,5", "en": "Bolivia +2.5"},
        "prob": 71, "sellado_en": "2026-11-19T15:02:00+00:00"}


class _Cur:
    def __init__(self, log, row=None):
        self.log, self.row = log, row

    def execute(self, sql, params=()):
        self.log.append((" ".join(sql.split()), params))
        return self

    def fetchone(self):
        return self.row


class _Conn:
    def __init__(self, log, row=None):
        self.cur = _Cur(log, row)

    def __enter__(self):
        return self.cur

    def __exit__(self, *exc):
        return False


def test_cada_tipo_tiene_canal_y_los_de_contenido_se_eligen():
    assert set(notif.CLAVES) == set(notif.TIPOS)
    assert set(notif.POR_DEFECTO) <= set(notif.ELEGIBLES)
    assert set(notif.ELEGIBLES) == set(api.PushKind.__args__)
    assert notif.SIEMPRE == ["general", "cuenta"]
    assert notif.TOPE_DIARIO == 7                      # decisión del titular, 27-dic-2026
    assert [k for k, t in notif.TIPOS.items() if t.alta] == ["inicio_partido"]


def test_pick_gratis_completo_en_hora_local_y_sin_cuota():
    titulo, cuerpo = textos("pick_gratis", PICK, "es", "America/Bogota", "futbol")
    assert titulo == "⚽ Pick gratis de hoy"
    assert cuerpo == "Ecuador – Bolivia: Bolivia +2,5 · Prob. 71 % · sellado 10:02"
    assert textos("pick_gratis", PICK, "en", "Europe/Madrid", "nba") == (
        "🏀 Today’s free pick", "Ecuador – Bolivia: Bolivia +2.5 · Prob. 71% · sealed 16:02")
    # Sin traducción de la selección: se usa la española.
    assert "Bolivia +2,5" in textos("pick_gratis", PICK, "de", None, "tenis")[1]
    with pytest.raises(ValueError):
        enqueue(7, "k", FUTURO, kind="pick_gratis", params={**PICK, "cuota": 1.53})
    with pytest.raises(ValueError):
        enqueue(7, "k", FUTURO, kind="pick_gratis", params={**PICK, "prob": 100})
    with pytest.raises(ValueError):
        enqueue(7, "k", FUTURO, kind="pick_gratis", params={**PICK, "sellado_en": "2026-11-19T15:02:00"})


def test_vip_no_admite_el_pronostico():
    with pytest.raises(ValueError):
        enqueue(7, "k", FUTURO, kind="vip_listos", params={"n": 4, "partido": "A – B"})
    assert textos("vip_listos", {"n": 4}, "es") == (
        "👑 Pronósticos VIP sellados", "Tus 4 pronósticos VIP de hoy ya están sellados.")


def test_escalera_une_escalon_nuevo_y_resultado_anterior():
    assert textos("escalera", {"escalon": 3, "anterior": 2, "resultado": "acierto"}, "es") == (
        "🪜 Escalera · escalón 3", "Ya está sellado el siguiente escalón. Escalón 2: acertado.")
    assert textos("escalera", {"anterior": 4, "resultado": "fallo"}, "pt") == (
        "🪜 Escada", "Degrau 4: errado.")
    with pytest.raises(ValueError):
        textos("escalera", {}, "es")


@pytest.mark.parametrize("kind,params", [
    ("general", {}), ("parley", {"patas": 3, "prob": 41}), ("resumen_resultados", {"aciertos": 3, "total": 4}),
    ("inicio_partido", {"partido": "Flamengo – Athletico-PR", "minutos": 30}),
    ("recordatorio_monedas", {"monedas": 50}), ("cuenta", {"motivo": "vip_caduca", "dias": 3}),
    ("cuenta", {"motivo": "vip_no_renovado"}), ("cuenta", {"motivo": "cuenta_verificada"}),
])
def test_todos_los_tipos_en_los_seis_idiomas(kind, params):
    vistos = {textos(kind, params, lang) for lang in IDIOMAS}
    assert all(t and c for t, c in vistos)
    assert len(vistos) > 1 or kind == "cuenta"


def test_mensaje_por_tipo_canal_ios_y_reemplazo_del_mismo_dia():
    ahora = datetime(2026, 11, 19, 20, 0, tzinfo=timezone.utc)
    row = {"token": "device-token-123456789", "language": "es", "timezone": "America/Bogota",
           "notification_id": 41, "match_id": "m-1", "expires_at": FUTURO, "kind": "pick_gratis",
           "params": PICK, "sport": "futbol"}
    m = message_for(row, ahora)
    assert m.data == {"event_id": "41", "kind": "pick_gratis", "route": "match", "match_id": "m-1"}
    assert m.android.notification.channel_id == "qf_pick_gratis"
    assert m.android.notification.tag == "pick_gratis:2026-11-19"
    assert m.android.priority == "normal"
    assert m.apns.headers["apns-collapse-id"] == "pick_gratis:2026-11-19"
    assert m.apns.payload.aps.thread_id == "pick_gratis"
    assert m.apns.payload.aps.custom_data == {"interruption-level": "active", "relevance-score": 0.8}
    futbol = message_for({**row, "match_id": "eu.ucl:2627:lille-galatasaray:20261021"}, ahora)
    assert futbol.data["match_id"] == "eu.ucl:2627:lille-galatasaray:20261021"
    pasivo = message_for({**row, "kind": "resumen_resultados", "params": {"aciertos": 1, "total": 2}}, ahora)
    assert pasivo.apns.headers["apns-priority"] == "5"
    assert pasivo.apns.payload.aps.custom_data["interruption-level"] == "passive"
    inicio = message_for({**row, "kind": "inicio_partido", "params": {"partido": "A – B", "minutos": 30}}, ahora)
    assert inicio.android.priority == "high" and inicio.android.notification.channel_id == "qf_partidos"


def test_cada_aviso_abre_su_seccion():
    base = {"token": "device-token-123456789", "language": "es", "timezone": None, "notification_id": 41,
            "match_id": None, "expires_at": FUTURO, "sport": None}
    datos = {"escalera": {"escalon": 2}, "parley": {"patas": 2, "prob": 67}, "vip_listos": {"n": 4},
             "resumen_resultados": {"aciertos": 1, "total": 2}, "recordatorio_monedas": {"monedas": 5}}
    rutas = {k: message_for({**base, "kind": k, "params": p}).data["route"] for k, p in datos.items()}
    assert rutas == {"escalera": "ladder", "parley": "parley", "vip_listos": "high",
                     "resumen_resultados": "history", "recordatorio_monedas": "coins"}


@pytest.mark.parametrize("malo", ["https://fuera.example", "../private", "a/b", ":x", "a b", "x" * 121])
def test_match_id_solo_admite_identificadores(malo):
    with pytest.raises(ValueError, match="match"):
        enqueue(7, "k", FUTURO, malo, "futbol")


def test_aviso_agrupado_ordena_por_prioridad_y_abre_la_bandeja():
    device = {"token": "device-token-123456789", "language": "es", "timezone": None}
    rows = [{"notification_id": 5, "kind": "parley", "expires_at": FUTURO},
            {"notification_id": 6, "kind": "pick_gratis", "expires_at": FUTURO + timedelta(hours=1)}]
    m = notif.grouped_message_for(device, rows)
    assert (m.notification.title, m.notification.body) == ("Novedades de hoy", "2 avisos nuevos: pick gratis, parley.")
    assert m.data == {"event_id": "6", "kind": "varios", "route": "inbox"}
    assert m.android.notification.channel_id == "qf_pick_gratis"


def test_horas_de_silencio():
    assert notif.en_silencio(23, 22, 9) and notif.en_silencio(3, 22, 9) and not notif.en_silencio(9, 22, 9)
    assert notif.en_silencio(14, 13, 15) and not notif.en_silencio(15, 13, 15)
    assert not notif.en_silencio(3, 0, 0)
    local = datetime(2026, 11, 19, 23, 30, tzinfo=notif._zona("America/Bogota"))
    assert notif.fin_del_silencio(local, 9) == datetime(2026, 11, 20, 14, 0, tzinfo=timezone.utc)
    temprano = datetime(2026, 11, 19, 6, 0, tzinfo=notif._zona("America/Bogota"))
    assert notif.fin_del_silencio(temprano, 9) == datetime(2026, 11, 19, 14, 0, tzinfo=timezone.utc)


def test_enqueue_filtra_por_deporte_tipo_y_consentimiento(monkeypatch):
    with pytest.raises(ValueError, match="sport"):
        enqueue(7, "k", FUTURO, sport="cricket")
    with pytest.raises(ValueError, match="kind"):
        enqueue(7, "k", FUTURO, kind="promo")
    log = []
    monkeypatch.setattr(notif, "conn", lambda: _Conn(log, {"notification_id": 9, "language": "es", "timezone": None}))
    assert enqueue(7, "k", FUTURO, "match-1", sport="nba", kind="parley", params={"patas": 3, "prob": 41}) == 9
    insert_notif, insert_outbox = log[1], log[2]
    assert insert_notif[1][-3:-1] == ("nba", "parley")
    sql, params = insert_outbox
    assert "p.push_sports IS NULL OR n.sport = ANY(p.push_sports)" in sql
    assert "p.push_kinds IS NULL AND n.kind = ANY" in sql and "n.kind = ANY(p.push_kinds)" in sql
    assert "push_promo_consent_at IS NOT NULL" in sql
    assert params["espera"] == notif.AGRUPAR and params["defecto"] == notif.POR_DEFECTO
    enqueue(7, "c", FUTURO, kind="cuenta", params={"motivo": "cuenta_verificada"})
    assert log[-1][1]["espera"] == timedelta(0)        # los de cuenta no esperan a agruparse


def test_entrega_vuelve_a_comprobar_permisos_silencio_y_tope():
    fuente = " ".join(inspect.getsource(notif.deliver).split())
    assert "{_PERMITIDO}" in fuente and "en_silencio(" in fuente and "TOPE_DIARIO" in fuente


def test_preferencias_validan_y_no_pisan_apps_antiguas(monkeypatch):
    assert api.PreferencesIn().push_sports is None and api.PreferencesIn().push_kinds is None
    with pytest.raises(ValidationError):
        api.PreferencesIn(push_sports=["cricket"])
    with pytest.raises(ValidationError):
        api.PreferencesIn(push_kinds=["general"])
    with pytest.raises(ValidationError):
        api.PreferencesIn(quiet_start=24)
    log = []
    monkeypatch.setattr(api, "conn", lambda: _Conn(log))
    account = {"account_id": 7}
    api.save_preferences(api.PreferencesIn(push_enabled=True), account)
    p = log[0][1]
    assert (p["set_sports"], p["set_kinds"], p["promo"], p["quiet_start"]) == (False, False, False, None)
    api.save_preferences(api.PreferencesIn(push_enabled=True, push_sports=["tenis", "nba", "nba"],
                                           push_kinds=["parley", "recordatorio_monedas", "parley"],
                                           quiet_start=23, quiet_end=8), account)
    p = log[1][1]
    assert p["sports"] == ["nba", "tenis"] and p["kinds"] == ["parley", "recordatorio_monedas"]
    assert p["promo"] is True and (p["quiet_start"], p["quiet_end"]) == (23, 8)
    api.save_preferences(api.PreferencesIn(push_enabled=True, push_kinds=[]), account)
    assert log[2][1]["kinds"] == [] and log[2][1]["promo"] is False   # quitarlo retira el consentimiento


def test_preferencias_get_por_defecto(monkeypatch):
    seen = []
    monkeypatch.setattr(api, "query_one", lambda sql, params: seen.append(params) or None)
    out = api.preferences({"account_id": 7})
    assert out["push_sports"] == ["futbol", "nba", "tenis"]
    assert out["push_kinds"] == notif.POR_DEFECTO and out["push_promo_consent"] is False
    assert (out["quiet_start"], out["quiet_end"]) == (22, 8) == notif.SILENCIO
    assert seen[0][:2] == (["futbol", "nba", "tenis"], notif.POR_DEFECTO)


def test_dispositivo_valida_la_zona_horaria():
    base = {"installation_id": "6f1c5a52-1b1e-4f7e-9d1e-3c5a0b8b2a10", "token": "x" * 30, "platform": "android"}
    assert api.DeviceIn(**base).timezone is None
    assert api.DeviceIn(**base, timezone="America/Argentina/Buenos_Aires").timezone == "America/Argentina/Buenos_Aires"
    for mala in ("Marte/Olympus", "../etc/passwd", "GMT0"):
        assert api.DeviceIn(**base, timezone=mala).timezone is None     # se registra igual, con la zona por defecto
