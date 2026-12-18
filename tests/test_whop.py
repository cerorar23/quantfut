"""Cobro web con Whop: firma, rutas y Conversions API web. Las pruebas con base real
(`QF_TEST_PG_DSN`, esquema aislado con db/*.sql) están al final."""
import base64
import hashlib
import hmac
import json
import os
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from qf.api import whop as api
from qf.comercial import meta_capi, whop

SECRET = "ws_secreto_de_prueba"


def sign(body: bytes, msg_id="msg_1", stamp=None, secret=SECRET) -> dict:
    stamp = str(stamp if stamp is not None else int(time.time()))
    mac = hmac.new(secret.encode(), f"{msg_id}.{stamp}.".encode() + body, hashlib.sha256).digest()
    return {"webhook-id": msg_id, "webhook-timestamp": stamp,
            "webhook-signature": "v1," + base64.b64encode(mac).decode()}


def test_firma_valida_y_rechazos():
    body = b'{"type":"payment.succeeded"}'
    whop.verify_signature(SECRET, sign(body), body)
    with pytest.raises(whop.WhopError) as e:
        whop.verify_signature(SECRET, sign(body), body + b" ")
    assert e.value.code == "firma_invalida"
    with pytest.raises(whop.WhopError) as e:
        whop.verify_signature(SECRET, sign(body, secret="otro"), body)
    assert e.value.code == "firma_invalida"
    with pytest.raises(whop.WhopError) as e:
        whop.verify_signature(SECRET, sign(body, stamp=int(time.time()) - 301), body)
    assert e.value.code == "firma_caducada"
    with pytest.raises(whop.WhopError) as e:
        whop.verify_signature(SECRET, {}, body)
    assert e.value.code == "firma_ausente"


def test_firma_acepta_varias_firmas_en_la_cabecera():
    body = b"{}"
    h = sign(body)
    h["webhook-signature"] = "v1,AAAA " + h["webhook-signature"]
    whop.verify_signature(SECRET, h, body)


def _client(monkeypatch):
    monkeypatch.setenv("ACCOUNTS_ENABLED", "1")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    app = FastAPI()
    app.include_router(api.webhooks)
    return TestClient(app)


def test_webhook_rechaza_firma_mala_y_procesa_la_buena(monkeypatch):
    client = _client(monkeypatch)
    seen = []
    monkeypatch.setattr(whop, "handle_event",
                        lambda wid, ev, modo="live": seen.append((wid, ev["type"])) or {"estado": "concedido"})
    body = json.dumps({"type": "payment.succeeded", "data": {}}).encode()
    bad = client.post("/webhooks/whop", content=body, headers={**sign(body), "webhook-signature": "v1,xx"})
    assert bad.status_code == 400 and seen == []
    ok = client.post("/webhooks/whop", content=body, headers=sign(body, msg_id="msg_9"))
    assert ok.status_code == 200 and ok.json() == {"ok": True, "estado": "concedido"}
    assert seen == [("msg_9", "payment.succeeded")]


def test_webhook_cerrado_sin_secreto(monkeypatch):
    client = _client(monkeypatch)
    monkeypatch.delenv("WHOP_WEBHOOK_SECRET")
    assert client.post("/webhooks/whop", content=b"{}").status_code == 503


def test_evento_web_de_meta_lleva_los_parametros_de_emq():
    row = {"event_name": "Purchase", "event_id": "purchase:ch_1", "action_source": "website",
           "event_time": datetime(2026, 10, 18, 12, tzinfo=timezone.utc),
           "custom_data": {"currency": "USD", "value": 33.99, "_country": "MX"},
           "web_context": {"fbp": "fb.1.1.2", "fbc": "fb.1.1.AbC", "client_ip": "203.0.113.9",
                           "user_agent": "UA/1.0", "source_url": "https://pronosticosdeportivos.pro/#checkout"}}
    account = {"account_id": 7, "email": "Ana@Ejemplo.com", "display_name": "Ana Pérez"}
    event = meta_capi.build_event(row, account, None)
    user = event["user_data"]
    assert event["action_source"] == "website" and event["event_id"] == "purchase:ch_1"
    assert event["event_source_url"].endswith("#checkout") and "app_data" not in event
    assert user["client_ip_address"] == "203.0.113.9" and user["client_user_agent"] == "UA/1.0"
    assert user["fbp"] == "fb.1.1.2" and user["fbc"] == "fb.1.1.AbC"
    assert user["em"] == [hashlib.sha256(b"ana@ejemplo.com").hexdigest()]
    assert user["fn"] == [hashlib.sha256("ana".encode()).hexdigest()]
    assert user["country"] == [hashlib.sha256(b"mx").hexdigest()]
    assert "external_id" in user and "_country" not in event["custom_data"]


# --- Con Postgres real -------------------------------------------------------------------------------

DSN = os.getenv("QF_TEST_PG_DSN")
pg = pytest.mark.skipif(not DSN, reason="sin QF_TEST_PG_DSN")


@pytest.fixture
def pool():
    from psycopg_pool import ConnectionPool
    from qf import db
    p = ConnectionPool(DSN, min_size=1, max_size=2, open=True)
    old, db._pool = db._pool, p
    yield p
    db._pool = old
    p.close()


def _cuenta():
    from qf.comercial import cuentas
    return cuentas.create_account(f"w-{uuid.uuid4().hex[:10]}@ejemplo.com", "clave-de-prueba-1", "Ana Pérez")


def _plan(plan_code="plus_1m"):
    from qf import db
    plan_id = "plan_" + uuid.uuid4().hex[:10]
    with db.conn() as c:
        c.execute("UPDATE plans SET whop_plan_id = %s WHERE plan_code = %s", (plan_id, plan_code))
    return plan_id


def _pago(plan_id, account_id, pay, **extra):
    return {"id": pay, "status": "paid", "plan_id": plan_id, "currency": "usd",
            "total": {"amount": "14.99", "currency": "usd"}, "membership_id": "mem_" + uuid.uuid4().hex[:8],
            "paid_at": datetime.now(timezone.utc).isoformat(),
            "metadata": {"qf_account_id": str(account_id)}, **extra}


def _evento(tipo, data):
    return "wh_" + uuid.uuid4().hex, {"type": tipo, "data": data}


@pg
def test_pago_concede_una_vez_y_encadena_renovaciones(pool):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay = "pay_" + uuid.uuid4().hex[:8]
    first = whop.handle_event(*_evento("payment.succeeded", _pago(plan_id, acc["account_id"], pay)))
    assert first["estado"] == "concedido"
    dup = whop.handle_event(*_evento("payment.succeeded", _pago(plan_id, acc["account_id"], pay)))
    assert dup["estado"] == "duplicado"
    assert suscripciones.active_subscription(acc["account_id"])["plan_code"] == "plus_1m"
    renewal = whop.handle_event(*_evento("payment.succeeded", _pago(plan_id, acc["account_id"], pay + "r")))
    assert renewal["ends_at"] - first["ends_at"] == timedelta(days=30)


@pg
def test_misma_entrega_dos_veces_no_duplica(pool):
    acc, plan_id = _cuenta(), _plan()
    wid, event = _evento("payment.succeeded",
                         _pago(plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8]))
    assert whop.handle_event(wid, event)["estado"] == "concedido"
    assert whop.handle_event(wid, event)["estado"] == "duplicado"


@pg
def test_pago_sin_cuenta_o_plan_desconocido_no_concede(pool, monkeypatch):
    alerts = []
    monkeypatch.setattr(whop, "_alert", lambda t: alerts.append(t))
    plan_id = _plan()
    nobody = _pago(plan_id, 0, "pay_" + uuid.uuid4().hex[:8])
    assert whop.handle_event(*_evento("payment.succeeded", nobody))["estado"] == "sin_cuenta"
    acc = _cuenta()
    unknown = _pago("plan_inexistente", acc["account_id"], "pay_" + uuid.uuid4().hex[:8])
    assert whop.handle_event(*_evento("payment.succeeded", unknown))["estado"] == "plan_desconocido"
    assert len(alerts) == 2


@pg
def test_membresia_cancelada_revoca_el_acceso(pool):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    mem = "mem_" + uuid.uuid4().hex[:8]
    whop.handle_event(*_evento("payment.succeeded", _pago(
        plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8], membership_id=mem)))
    assert suscripciones.active_subscription(acc["account_id"])
    out = whop.handle_event(*_evento("membership.updated", {"id": mem, "status": "canceled"}))
    assert out["periodos"] == 1 and suscripciones.active_subscription(acc["account_id"]) is None


@pg
def test_membresia_desactivada_revoca_y_activa_no(pool):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    mem = "mem_" + uuid.uuid4().hex[:8]
    whop.handle_event(*_evento("payment.succeeded", _pago(
        plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8], membership_id=mem)))
    assert whop.handle_event(*_evento("membership.updated", {"id": mem, "status": "active"}))["estado"] == "ignorado"
    assert suscripciones.active_subscription(acc["account_id"])
    out = whop.handle_event(*_evento("membership.deactivated", {"id": mem}))
    assert out["periodos"] == 1 and suscripciones.active_subscription(acc["account_id"]) is None


class _Resp:
    def __init__(self, data): self._d = data
    def raise_for_status(self): pass
    def json(self): return self._d


class _Http:
    def __init__(self): self.calls = []
    def post(self, url, json, headers, timeout):
        self.calls.append((url, json, headers))
        return _Resp({"id": "ch_" + uuid.uuid4().hex[:10]})


@pg
def test_checkout_lo_crea_el_servidor_y_el_purchase_comparte_event_id(pool, monkeypatch):
    from qf import db
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    monkeypatch.setenv("META_CAPI_ENABLED", "1")
    acc, plan_id = _cuenta(), _plan()
    http = _Http()
    out = whop.create_checkout(acc, "plus_1m", fbp="fb.1.1.2", fbc="fb.1.1.AbC", client_ip="203.0.113.9",
                               user_agent="UA/1.0", source_url="https://x.test/#checkout", client=http)
    url, body, headers = http.calls[0]
    assert url.endswith("/checkout_configurations") and headers["Authorization"] == "Bearer clave"
    assert body["plan_id"] == plan_id and body["metadata"]["qf_account_id"] == str(acc["account_id"])
    assert body["redirect_url"].endswith("/?checkout=1")  # sin esto Whop deja al comprador en su página
    assert out["event_id"] == f"purchase:{out['checkout_id']}"
    whop.handle_event(*_evento("payment.succeeded", {
        **_pago(plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8]),
        "checkout_configuration_id": out["checkout_id"], "billing_address": {"country": "MX"}}))
    with db.conn() as c:
        rows = c.execute("SELECT event_name, event_id, action_source, web_context, custom_data "
                         "FROM meta_events WHERE account_id = %s ORDER BY event_name",
                         (acc["account_id"],)).fetchall()
    purchase = next(r for r in rows if r["event_name"] == "Purchase")
    assert purchase["event_id"] == out["event_id"] and purchase["action_source"] == "website"
    assert purchase["web_context"]["fbp"] == "fb.1.1.2" and purchase["custom_data"]["_country"] == "MX"
    assert {"Purchase", "Subscribe"} <= {r["event_name"] for r in rows}


@pg
def test_checkout_sin_consentimiento_no_guarda_datos_del_navegador_ni_envia_nada_a_meta(pool, monkeypatch):
    from qf import db
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    monkeypatch.setenv("META_CAPI_ENABLED", "1")
    acc, plan_id = _cuenta(), _plan()
    out = whop.create_checkout(acc, "plus_1m", fbp="fb.1.1.2", fbc="fb.1.1.AbC", client_ip="203.0.113.9",
                               user_agent="UA/1.0", source_url="https://x.test/#checkout", ads_consent=False,
                               client=_Http())
    with db.conn() as c:
        fila = c.execute("SELECT ads_consent, fbp, fbc, client_ip, user_agent, source_url FROM whop_checkouts "
                         "WHERE checkout_id = %s", (out["checkout_id"],)).fetchone()
    assert fila == {"ads_consent": False, "fbp": None, "fbc": None, "client_ip": None,
                    "user_agent": None, "source_url": None}
    # El webhook llega sin navegador: la decisión del checkout es lo único que impide el Purchase.
    whop.handle_event(*_evento("payment.succeeded", {
        **_pago(plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8]),
        "checkout_configuration_id": out["checkout_id"], "billing_address": {"country": "ES"}}))
    # La renovación no trae checkout: hereda la decisión del último.
    whop.handle_event(*_evento("payment.succeeded", {
        **_pago(plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8], billing_reason="subscription_cycle")}))
    with db.conn() as c:
        nombres = {r["event_name"] for r in c.execute(
            "SELECT event_name FROM meta_events WHERE account_id = %s", (acc["account_id"],)).fetchall()}
        concedido = c.execute("SELECT count(*) AS n FROM subscriptions WHERE account_id = %s",
                              (acc["account_id"],)).fetchone()["n"]
    assert not nombres & {"InitiateCheckout", "Purchase", "Subscribe"}
    assert concedido >= 1          # rechazar la medición no quita el acceso que se pagó


@pg
def test_checkout_rechaza_plan_sin_whop_y_pagos_apagados(pool, monkeypatch):
    acc = _cuenta()
    monkeypatch.delenv("WHOP_API_KEY", raising=False)
    with pytest.raises(whop.WhopError) as e:
        whop.create_checkout(acc, "plus_1m", fbp=None, fbc=None, client_ip=None, user_agent=None, source_url=None)
    assert e.value.code == "pagos_deshabilitados"
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    with pytest.raises(whop.WhopError) as e:
        whop.create_checkout(acc, "plus_6m_sin_whop", fbp=None, fbc=None, client_ip=None, user_agent=None, source_url=None)
    assert e.value.code == "plan_inexistente"


def _request(headers: dict, cookies: str | None = None):
    from starlette.requests import Request
    raw = [(k.lower().encode(), v.encode()) for k, v in headers.items()]
    if cookies:
        raw.append((b"cookie", cookies.encode()))
    return Request({"type": "http", "headers": raw, "client": ("203.0.113.9", 4000), "method": "POST", "path": "/"})


def test_contexto_web_sale_de_cookies_y_cabeceras_solo_en_la_web():
    from qf.api import cuentas as accounts_api
    # cf-ipcountry: sin país la visita cuenta como europea y no mide hasta aceptar (test_meta_consent.py).
    web = _request({"x-qf-client": "web", "user-agent": "UA/1.0", "cf-ipcountry": "MX",
                    "referer": "https://pronosticosdeportivos.pro/#acceso"},
                   "_fbp=fb.1.1.2; _fbc=fb.1.1.AbC")
    ctx = accounts_api.web_context(web)
    assert ctx["fbp"] == "fb.1.1.2" and ctx["fbc"] == "fb.1.1.AbC" and ctx["user_agent"] == "UA/1.0"
    assert ctx["source_url"].endswith("#acceso") and ctx["client_ip"]
    assert accounts_api.web_context(_request({"user-agent": "app"}, "_fbp=fb.1.1.2")) is None
    assert meta_capi.web_kwargs(None) == {}
    assert meta_capi.web_kwargs(ctx)["action_source"] == "website"


@pg
def test_registro_web_encola_evento_website_y_el_de_la_app_no(pool, monkeypatch):
    from qf import db
    from qf.comercial import cuentas
    monkeypatch.setenv("META_CAPI_ENABLED", "1")
    ctx = {"fbp": "fb.1.1.2", "client_ip": "203.0.113.9", "user_agent": "UA/1.0", "source_url": "https://x.test/#acceso"}
    web = cuentas.create_account(f"w-{uuid.uuid4().hex[:10]}@ejemplo.com", "clave-de-prueba-1", "Ana Pérez", web_context=ctx)
    app = cuentas.create_account(f"a-{uuid.uuid4().hex[:10]}@ejemplo.com", "clave-de-prueba-1", "Beto")
    with db.conn() as c:
        w = c.execute("SELECT action_source, web_context, event_id FROM meta_events WHERE account_id = %s",
                      (web["account_id"],)).fetchone()
        a = c.execute("SELECT action_source, web_context FROM meta_events WHERE account_id = %s",
                      (app["account_id"],)).fetchone()
    assert w["action_source"] == "website" and w["web_context"]["fbp"] == "fb.1.1.2"
    assert w["event_id"] == f"reg:{web['account_id']}"
    assert a["action_source"] == "app" and a["web_context"] is None


@pg
def test_reembolso_exitoso_revoca_el_periodo_y_pendiente_no(pool):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay = "pay_" + uuid.uuid4().hex[:8]
    whop.handle_event(*_evento("payment.succeeded", _pago(plan_id, acc["account_id"], pay)))
    assert suscripciones.active_subscription(acc["account_id"])
    rf = "rf_" + uuid.uuid4().hex[:8]
    pending = whop.handle_event(*_evento("refund.created", {"id": rf, "payment_id": pay, "status": "pending"}))
    assert pending["estado"] == "ignorado" and suscripciones.active_subscription(acc["account_id"])
    done = whop.handle_event(*_evento("refund.updated", {"id": rf, "payment_id": pay, "status": "succeeded"}))
    assert done["estado"] == "revocado" and suscripciones.active_subscription(acc["account_id"]) is None
    again = whop.handle_event(*_evento("refund.updated", {"id": rf, "payment_id": pay, "status": "succeeded"}))
    assert again["estado"] == "ya_revocado"


@pg
def test_reembolso_de_pago_desconocido_alerta(pool, monkeypatch):
    alerts = []
    monkeypatch.setattr(whop, "_alert", lambda t: alerts.append(t))
    out = whop.handle_event(*_evento("refund.created", {"id": "rf_9", "payment_id": "pay_nope", "status": "succeeded"}))
    assert out["estado"] == "pago_desconocido" and len(alerts) == 1


def test_purchase_web_lleva_ciudad_estado_zip_y_telefono_cifrados():
    row = {"event_name": "Purchase", "event_id": "purchase:ch_2", "action_source": "website",
           "event_time": datetime(2026, 10, 18, 12, tzinfo=timezone.utc),
           "custom_data": {"currency": "USD", "value": 14.99, "_country": "MX", "_ct": "Monterrey", "_st": "NL",
                           "_zp": "64000", "_ph": "+52 81 1234 5678"},
           "web_context": {"client_ip": "203.0.113.9", "user_agent": "UA/1.0"}}
    event = meta_capi.build_event(row, {"account_id": 7, "email": "a@b.com", "display_name": "Ana"}, None)
    assert {"ct", "st", "zp", "ph", "em", "country", "external_id", "fn"} <= set(event["user_data"])
    assert not any(k.startswith("_") for k in event["custom_data"])
    assert event["user_data"]["ph"] == [hashlib.sha256(b"528112345678").hexdigest()]


def test_headers_fijan_version_de_api(monkeypatch):
    # Sin versión, Whop usa la más nueva y exige variant_id: el checkout por plan_id falla con 400.
    monkeypatch.delenv("WHOP_API_VERSION_DATE", raising=False)
    assert whop._headers("apik_x")["Api-Version-Date"] == whop.API_VERSION_DATE
    monkeypatch.setenv("WHOP_API_VERSION_DATE", "2026-06-08")
    assert whop._headers("apik_x")["Api-Version-Date"] == "2026-06-08"



def test_lectores_aceptan_la_forma_anidada_de_la_api_actual():
    # Pago real del sandbox (2026-11-16): plan y membresía anidados, total como número.
    pago = {"plan": {"id": "plan_x"}, "membership": {"id": "mem_y"}, "total": 33.99}
    assert whop._plan_id(pago) == "plan_x" and whop._membership_id(pago) == "mem_y"
    assert whop._plan_id({"plan_id": "plan_z"}) == "plan_z" and whop._membership_id({}) is None
    # Versión 2026-11-14-1 (la del webhook del sandbox): variant_id plano y total como objeto.
    nuevo = {"variant_id": "plan_v", "membership_id": "mem_n", "total": {"amount": "33.99", "currency": "usd"}}
    assert whop._plan_id(nuevo) == "plan_v" and whop._membership_id(nuevo) == "mem_n" and whop._cents(nuevo["total"]) == 3399
    assert whop._cents(33.99) == 3399 and whop._cents({"amount": "14.99"}) == 1499 and whop._cents(None) is None



def test_reembolso_acepta_el_pago_anidado_de_la_version_actual():
    # Cuerpo real de refund.created del sandbox (2026-11-17): `payment: {id}` y sin `payment_id`.
    class _C:
        def execute(self, sql, params=()):
            self.params = params
            class _R:
                def fetchone(_): return None
            return _R()
    c = _C()
    whop.apply_refund(c, {"id": "rf_x", "status": "succeeded", "payment": {"id": "pay_anidado"}})
    assert c.params == ("pay_anidado",)


# --- Auditoría de pagos (17-dic-2026): reembolsos parciales, contracargos, cancelación y conciliación ----

def _concede(plan_id, acc, *, modo_pago="live", membership_id=None, total="19.90"):
    pay = "pay_" + uuid.uuid4().hex[:8]
    mem = membership_id or "mem_" + uuid.uuid4().hex[:8]
    whop.handle_event(*_evento("payment.succeeded", _pago(
        plan_id, acc["account_id"], pay, membership_id=mem, total={"amount": total, "currency": "usd"})))
    return pay, mem


@pytest.fixture
def avisos(monkeypatch):
    out = []
    monkeypatch.setattr(whop, "_alert", lambda t: out.append(t))
    return out


@pytest.fixture
def cancelaciones(monkeypatch):
    out = []
    monkeypatch.setattr(whop, "_cancelar_membresia", lambda modo, mem, motivo, **kw: out.append((modo, mem)))
    return out


@pg
def test_reembolso_parcial_no_revoca_y_avisa_una_sola_vez(pool, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, _ = _concede(plan_id, acc)
    ev = {"id": "rf_" + uuid.uuid4().hex[:8], "payment": {"id": pay}, "status": "succeeded", "amount": 5.0}
    assert whop.handle_event(*_evento("refund.created", ev))["estado"] == "parcial"
    assert whop.handle_event(*_evento("refund.updated", ev))["estado"] == "parcial"
    assert suscripciones.active_subscription(acc["account_id"]) and cancelaciones == []
    assert len(avisos) == 1


@pg
def test_reembolsos_parciales_que_suman_el_total_revocan(pool, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, mem = _concede(plan_id, acc)
    whop.handle_event(*_evento("refund.created", {"id": "rf_" + uuid.uuid4().hex[:8], "payment": {"id": pay}, "status": "succeeded", "amount": 10.0}))
    out = whop.handle_event(*_evento("refund.created", {"id": "rf_" + uuid.uuid4().hex[:8], "payment": {"id": pay}, "status": "succeeded", "amount": 9.9}))
    assert out["estado"] == "revocado" and suscripciones.active_subscription(acc["account_id"]) is None
    assert cancelaciones == [("live", mem)]


@pg
def test_reembolso_total_revoca_y_cancela_la_membresia_para_que_no_renueve(pool, avisos, cancelaciones):
    acc, plan_id = _cuenta(), _plan()
    pay, mem = _concede(plan_id, acc)
    ev = {"id": "rf_" + uuid.uuid4().hex[:8], "payment": {"id": pay}, "status": "succeeded", "amount": 19.9}
    assert whop.handle_event(*_evento("refund.created", ev))["estado"] == "revocado"
    whop.handle_event(*_evento("refund.updated", ev))      # el segundo aviso no cancela otra vez
    assert cancelaciones == [("live", mem)]


@pg
def test_reembolso_sin_importe_cuenta_como_total(pool, avisos, cancelaciones):
    acc, plan_id = _cuenta(), _plan()
    pay, _ = _concede(plan_id, acc)
    out = whop.handle_event(*_evento("refund.created", {"id": "rf_" + uuid.uuid4().hex[:8], "payment_id": pay, "status": "succeeded"}))
    assert out["estado"] == "revocado"


@pg
def test_webhook_de_pruebas_no_toca_pagos_de_produccion(pool, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, _ = _concede(plan_id, acc)
    out = whop.handle_event(*_evento("refund.created", {"id": "rf_" + uuid.uuid4().hex[:8], "payment": {"id": pay}, "status": "succeeded", "amount": 19.9}), "sandbox")
    assert out["estado"] == "otro_modo" and suscripciones.active_subscription(acc["account_id"]) and cancelaciones == []


@pg
@pytest.mark.parametrize("estado", ["needs_response", "under_review", "lost"])
def test_contracargo_formal_revoca_y_cancela(pool, avisos, cancelaciones, estado):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, mem = _concede(plan_id, acc)
    disputa = "dspt_" + uuid.uuid4().hex[:8]
    out = whop.handle_event(*_evento("dispute.created", {"id": disputa, "status": estado, "payment": {"id": pay}}))
    assert out["estado"] == "revocado" and suscripciones.active_subscription(acc["account_id"]) is None
    assert cancelaciones == [("live", mem)] and len(avisos) == 1
    whop.handle_event(*_evento("dispute.updated", {"id": disputa, "status": estado, "payment": {"id": pay}}))
    assert len(cancelaciones) == 1 and len(avisos) == 1


@pg
def test_contracargo_ganado_no_restaura_solo_pero_avisa(pool, avisos, cancelaciones):
    acc, plan_id = _cuenta(), _plan()
    pay, _ = _concede(plan_id, acc)
    disputa = "dspt_" + uuid.uuid4().hex[:8]
    whop.handle_event(*_evento("dispute.created", {"id": disputa, "status": "needs_response", "payment": {"id": pay}}))
    avisos.clear()
    out = whop.handle_event(*_evento("dispute.updated", {"id": disputa, "status": "won", "payment": {"id": pay}}))
    assert out["estado"] == "ganado" and len(avisos) == 1 and "restaur" in avisos[0].lower()


@pg
def test_aviso_temprano_de_contracargo_solo_avisa(pool, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, _ = _concede(plan_id, acc)
    out = whop.handle_event(*_evento("dispute_alert.created", {"id": "dspa_" + uuid.uuid4().hex[:8], "payment_id": pay}))
    assert out["estado"] == "alerta" and suscripciones.active_subscription(acc["account_id"])
    out = whop.handle_event(*_evento("dispute.created", {"id": "dspt_" + uuid.uuid4().hex[:8], "status": "warning_needs_response", "payment": {"id": pay}}))
    assert out["estado"] == "ignorado" and cancelaciones == []


class _Http2:
    """Cliente falso de Whop para la conciliación: páginas de pagos por GET."""
    def __init__(self, pagos, status=200):
        self.pagos, self.status, self.calls = pagos, status, []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append((url, params))
        outer = self

        class R:
            status_code = outer.status
            text = "no autorizado"
            def raise_for_status(_):
                if outer.status >= 400:
                    raise RuntimeError(outer.status)
            def json(_):
                return {"data": outer.pagos, "page_info": {"has_next_page": False, "end_cursor": None}}
        return R()

    def patch(self, url, json=None, headers=None, timeout=None):
        self.calls.append(("PATCH", url, json))

        class R:
            status_code = 200
            def raise_for_status(_): pass
            def json(_): return {}
        return R()


def _api_pago(plan_id, account_id, pay, mem, *, total=19.9, reembolsado=0.0, substatus="succeeded", metadata=True):
    return {"id": pay, "status": "paid", "substatus": substatus, "total": total, "currency": "usd",
            "refunded_amount": reembolsado, "paid_at": datetime.now(timezone.utc).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(), "billing_reason": "subscription_create",
            "plan": {"id": plan_id}, "membership": {"id": mem},
            "metadata": {"qf_account_id": str(account_id)} if metadata else None,
            "checkout_configuration_id": None}


@pytest.fixture
def conciliar(monkeypatch):
    from qf.comercial import whop_conciliar
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    return whop_conciliar


@pg
def test_conciliacion_concede_el_pago_que_el_webhook_no_entrego(pool, conciliar, avisos):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay = "pay_" + uuid.uuid4().hex[:8]
    http = _Http2([_api_pago(plan_id, acc["account_id"], pay, "mem_" + uuid.uuid4().hex[:8])])
    out = conciliar.conciliar("live", client=http)
    assert out["concedidos"] == 1 and suscripciones.active_subscription(acc["account_id"])
    assert any("webhook" in a.lower() for a in avisos)          # se avisa: el webhook falló
    assert conciliar.conciliar("live", client=http)["concedidos"] == 0   # idempotente


@pg
def test_conciliacion_no_concede_pagos_ya_reembolsados_ni_con_otro_modo(pool, conciliar, avisos):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    http = _Http2([_api_pago(plan_id, acc["account_id"], "pay_" + uuid.uuid4().hex[:8], "mem_x",
                             reembolsado=19.9, substatus="refunded")])
    assert conciliar.conciliar("live", client=http)["concedidos"] == 0
    assert suscripciones.active_subscription(acc["account_id"]) is None


@pg
def test_conciliacion_revoca_el_reembolso_total_que_no_llego(pool, conciliar, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, mem = _concede(plan_id, acc)
    http = _Http2([_api_pago(plan_id, acc["account_id"], pay, mem, reembolsado=19.9, substatus="refunded")])
    out = conciliar.conciliar("live", client=http)
    assert out["revocados"] == 1 and suscripciones.active_subscription(acc["account_id"]) is None
    assert cancelaciones == [("live", mem)]
    assert conciliar.conciliar("live", client=http)["revocados"] == 0


@pg
def test_conciliacion_deja_pasar_el_reembolso_parcial_sin_revocar(pool, conciliar, avisos, cancelaciones):
    from qf.comercial import suscripciones
    acc, plan_id = _cuenta(), _plan()
    pay, mem = _concede(plan_id, acc)
    http = _Http2([_api_pago(plan_id, acc["account_id"], pay, mem, reembolsado=5.0)])
    assert conciliar.conciliar("live", client=http)["revocados"] == 0
    assert suscripciones.active_subscription(acc["account_id"]) and cancelaciones == []


@pg
def test_conciliacion_avisa_una_vez_de_pagos_sin_cuenta(pool, conciliar, avisos):
    _, plan_id = _cuenta(), _plan()
    pay = "pay_" + uuid.uuid4().hex[:8]
    http = _Http2([_api_pago(plan_id, 0, pay, "mem_z", metadata=False)])
    assert conciliar.conciliar("live", client=http)["pendientes"] == 1
    assert conciliar.conciliar("live", client=http)["pendientes"] == 1
    assert len(avisos) == 1


@pg
def test_conciliacion_sin_permiso_avisa_una_vez_al_dia(pool, conciliar, avisos):
    from qf import db
    with db.conn() as c:     # el aviso es una vez al día: una ejecución anterior de la prueba lo habría gastado
        c.execute("DELETE FROM whop_ajustes WHERE clave LIKE 'sinpermiso:%'")
    http = _Http2([], status=400)
    assert conciliar.conciliar("live", client=http)["estado"] == "sin_permiso"
    assert conciliar.conciliar("live", client=http)["estado"] == "sin_permiso"
    assert len(avisos) == 1


def test_cancelar_membresia_pide_cancelar_al_final_del_periodo(monkeypatch):
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    http = _Http2([])
    whop._cancelar_membresia("live", "mem_abc", "reembolso", client=http)
    metodo, url, body = http.calls[0]
    assert metodo == "PATCH" and url.endswith("/memberships/mem_abc") and body == {"cancel_at_period_end": True}


def test_cancelar_membresia_que_falla_avisa_en_vez_de_callar(monkeypatch):
    monkeypatch.setenv("WHOP_API_KEY", "clave")
    monkeypatch.setenv("WHOP_WEBHOOK_SECRET", SECRET)
    avisos = []
    monkeypatch.setattr(whop, "_alert", lambda t: avisos.append(t))

    class Roto:
        def patch(self, *a, **k):
            raise RuntimeError("403")
    whop._cancelar_membresia("live", "mem_abc", "reembolso", client=Roto())
    assert len(avisos) == 1 and "mem_abc" in avisos[0]
