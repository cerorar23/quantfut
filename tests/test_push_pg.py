"""Avisos push contra un Postgres real con db/*.sql aplicados: tipos, consentimiento, agrupación,
horas de silencio y tope diario (P1 de apps/mobile/docs/PLAN_NOTIFICACIONES_PUSH_20261119.md).

Se omite sin `QF_TEST_PG_DSN`. Nunca apuntarlo a producción.
"""
import os
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from psycopg_pool import ConnectionPool

from qf import db
from qf.comercial import cuentas
from qf.comercial import firebase_notificaciones as notif

DSN = os.getenv("QF_TEST_PG_DSN")
pytestmark = pytest.mark.skipif(not DSN, reason="sin QF_TEST_PG_DSN")
BOGOTA = notif._zona("America/Bogota")


@pytest.fixture(scope="module", autouse=True)
def _pool():
    pool = ConnectionPool(DSN, min_size=1, max_size=2, open=True)
    old, db._pool = db._pool, pool
    yield
    db._pool = old
    pool.close()


@pytest.fixture
def envios(monkeypatch):
    """Sin red: cada envío FCM se guarda en la lista."""
    from firebase_admin import messaging
    enviados = []
    monkeypatch.setattr(messaging, "send", lambda message, app=None: enviados.append(message) or "id")
    monkeypatch.setattr(notif, "admin_app", lambda: None)
    monkeypatch.setattr(notif, "AGRUPAR", timedelta(0))
    return enviados


def _cuenta(push_kinds=None, consent=False):
    acc = cuentas.create_account(f"push-{uuid.uuid4().hex[:10]}@ejemplo.com", "clave-de-prueba-1", None)
    installation = uuid.uuid4()
    with db.conn() as c:
        c.execute("""INSERT INTO firebase_preferences (account_id, push_enabled, push_kinds, push_promo_consent_at)
                     VALUES (%s, true, %s, CASE WHEN %s THEN now() END)""",
                  (acc["account_id"], push_kinds, consent))
        c.execute("""INSERT INTO push_devices (installation_id, account_id, token, platform, language, timezone)
                     VALUES (%s,%s,%s,'android','es','America/Bogota')""",
                  (installation, acc["account_id"], f"token-{uuid.uuid4().hex}"))
    return acc["account_id"], installation


def _outbox(account_id):
    with db.conn() as c:
        return c.execute("""SELECT o.*, n.kind FROM notification_outbox o JOIN account_notifications n
                            USING (notification_id) WHERE o.account_id=%s ORDER BY o.outbox_id""",
                         (account_id,)).fetchall()


def _hoy(hora):
    return datetime.now(BOGOTA).replace(hour=hora, minute=0, second=0, microsecond=0).astimezone(timezone.utc)


def _vaciar_cola(ahora):
    # Solo esta prueba: los pendientes de otras cuentas no deben enviarse con su reloj.
    return notif.deliver(100, ahora)


def test_tipos_por_defecto_y_consentimiento_de_monedas(envios):
    expira = datetime.now(timezone.utc) + timedelta(days=2)
    account, _ = _cuenta()
    notif.enqueue(account, "monedas-1", expira, kind="recordatorio_monedas", params={"monedas": 50})
    notif.enqueue(account, "resumen-1", expira, kind="resumen_resultados", params={"aciertos": 1, "total": 2})
    notif.enqueue(account, "parley-1", expira, kind="parley", params={"patas": 3, "prob": 41})
    assert [r["kind"] for r in _outbox(account)] == ["resumen_resultados", "parley"]    # monedas, solo con consentimiento

    sin_consentimiento, _ = _cuenta(push_kinds=["recordatorio_monedas"])
    notif.enqueue(sin_consentimiento, "monedas-2", expira, kind="recordatorio_monedas", params={"monedas": 50})
    assert _outbox(sin_consentimiento) == []
    con_consentimiento, _ = _cuenta(push_kinds=["recordatorio_monedas"], consent=True)
    notif.enqueue(con_consentimiento, "monedas-3", expira, kind="recordatorio_monedas", params={"monedas": 50})
    assert [r["kind"] for r in _outbox(con_consentimiento)] == ["recordatorio_monedas"]
    with db.conn() as c:
        bandeja = c.execute("SELECT kind, title FROM account_notifications WHERE account_id=%s ORDER BY 1",
                            (account,)).fetchall()
    assert [b["kind"] for b in bandeja] == ["parley", "recordatorio_monedas", "resumen_resultados"]


def test_agrupa_avisos_coincidentes_en_un_solo_envio(envios):
    expira = datetime.now(timezone.utc) + timedelta(days=2)
    account, _ = _cuenta()
    notif.enqueue(account, "parley-g", expira, kind="parley", params={"patas": 3, "prob": 41})
    notif.enqueue(account, "pick-g", expira, "m-1", "futbol", kind="pick_gratis",
                  params={"partido": "A – B", "seleccion": "A", "prob": 64,
                          "sellado_en": datetime.now(timezone.utc).isoformat()})
    _vaciar_cola(_hoy(15))
    filas = _outbox(account)
    assert all(f["sent_at"] for f in filas) and len({f["push_id"] for f in filas}) == 1
    mio = [m for m in envios if m.data.get("kind") == "varios" and m.data["event_id"] == str(filas[1]["notification_id"])]
    assert len(mio) == 1 and mio[0].notification.body == "2 avisos nuevos: pick gratis, parley."


def test_horas_de_silencio_retrasan_o_dejan_en_la_bandeja(envios):
    account, _ = _cuenta(push_kinds=["parley", "inicio_partido"])
    largo = datetime.now(timezone.utc) + timedelta(days=2)
    notif.enqueue(account, "parley-s", largo, kind="parley", params={"patas": 2, "prob": 50})
    corto = _hoy(23) + timedelta(hours=2)          # caduca antes de las 08:00
    notif.enqueue(account, "inicio-s", max(corto, datetime.now(timezone.utc) + timedelta(minutes=5)),
                  kind="inicio_partido", params={"partido": "A – B", "minutos": 30})
    _vaciar_cola(_hoy(23))
    por_tipo = {f["kind"]: f for f in _outbox(account)}
    assert por_tipo["parley"]["sent_at"] is None
    assert por_tipo["parley"]["next_attempt_at"] == _hoy(8) + timedelta(days=1)
    if corto > datetime.now(timezone.utc) + timedelta(minutes=5):
        assert por_tipo["inicio_partido"]["last_error"] == "quiet_hours"


def test_tope_diario_y_los_de_cuenta_no_cuentan(envios):
    expira = datetime.now(timezone.utc) + timedelta(days=2)
    account, _ = _cuenta(push_kinds=["pick_gratis", "escalera", "parley", "vip_listos", "resumen_resultados",
                                     "inicio_partido"])
    for i in range(notif.TOPE_DIARIO):
        notif.enqueue(account, f"inicio-{i}", expira, kind="inicio_partido",
                      params={"partido": f"Partido {i}", "minutos": 30})
        _vaciar_cola(_hoy(15))
    notif.enqueue(account, "parley-t", expira, kind="parley", params={"patas": 3, "prob": 41})
    notif.enqueue(account, "cuenta-t", expira, kind="cuenta", params={"motivo": "cuenta_verificada"})
    _vaciar_cola(_hoy(15))
    por_tipo = {f["kind"]: f for f in _outbox(account)}
    assert sum(1 for f in _outbox(account) if f["sent_at"]) == notif.TOPE_DIARIO + 1
    assert por_tipo["parley"]["last_error"] == "daily_cap" and por_tipo["parley"]["sent_at"] is None
    assert por_tipo["cuenta"]["sent_at"] is not None


def test_enviar_en_espera_a_su_hora(envios):
    account, _ = _cuenta()
    ahora = datetime.now(timezone.utc)
    cuando = ahora + timedelta(hours=3)
    notif.enqueue(account, "parley-h", ahora + timedelta(days=1), kind="parley", params={"patas": 2, "prob": 60}, enviar_en=cuando)
    assert _outbox(account)[0]["next_attempt_at"] == cuando
    _vaciar_cola(_hoy(15))
    assert _outbox(account)[0]["sent_at"] is None


def test_productor_no_repite_y_respeta_el_interruptor(envios, monkeypatch):
    from qf.api import mobile
    from qf.comercial import avisos_push
    account, _ = _cuenta()
    futuro = datetime.now(timezone.utc) + timedelta(hours=9)
    monkeypatch.setattr(avisos_push, "PRODUCTORES", (lambda ahora, cuentas: [
        avisos_push._aviso(c, "parley", "hoy", futuro, ahora, {"patas": 2, "prob": 60})
        for c in cuentas if c["account_id"] == account],))
    monkeypatch.setattr(mobile, "features", lambda: {"notificaciones": {"enabled": False}})
    assert avisos_push.producir() == {"estado": "apagado"} and _outbox(account) == []
    monkeypatch.setattr(mobile, "features", lambda: {"notificaciones": {"enabled": True}})
    assert avisos_push.producir()["avisos"] == {"parley": 1}
    assert avisos_push.producir()["avisos"] == {} and len(_outbox(account)) == 1
