"""Cobro web con Whop: checkout embebido + webhooks (spec 2026-10-18).

El acceso se concede SOLO desde el webhook `payment.succeeded`: el navegador nunca decide.
La `checkout_configuration` la crea el servidor con `metadata` propia, así que quién paga qué
no se puede falsificar desde el cliente.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

import httpx

from ..db import conn
from . import meta_capi, pasarelas, suscripciones

log = logging.getLogger(__name__)
API_VERSION_DATE = "2025-01-01"
TOLERANCE_SECONDS = 300  # Standard Webhooks: se rechaza lo que difiere más de 5 minutos.
ACTOR = "whop"


class WhopError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code, self.message = code, message


def enabled() -> bool:
    """Pago en producción disponible: claves del entorno o guardadas en /control (db/117)."""
    if os.getenv("WHOP_API_KEY") and os.getenv("WHOP_WEBHOOK_SECRET"):
        return True
    try:
        creds = pasarelas.credenciales("live")
        return bool(creds and creds["api_key"] and creds["webhook_secret"])
    except Exception:  # noqa: BLE001 — sin base o sin clave maestra: no hay pago, no hay error
        return False


# --- Firma de webhooks (Standard Webhooks: HMAC-SHA256 de "{id}.{timestamp}.{cuerpo}") -------------

def verify_signature(secret: str, headers: dict, body: bytes, now: float | None = None) -> None:
    """Lanza WhopError si la firma o la marca de tiempo no valen. Cuerpo CRUDO, sin parsear."""
    msg_id = headers.get("webhook-id")
    stamp = headers.get("webhook-timestamp")
    sigs = headers.get("webhook-signature")
    if not (msg_id and stamp and sigs):
        raise WhopError("firma_ausente", "Faltan cabeceras de firma")
    try:
        sent = int(stamp)
    except ValueError:
        raise WhopError("firma_invalida", "Marca de tiempo no válida") from None
    if abs((now if now is not None else time.time()) - sent) > TOLERANCE_SECONDS:
        raise WhopError("firma_caducada", "La entrega está fuera de la ventana de 5 minutos")
    signed = f"{msg_id}.{stamp}.".encode() + body
    # Whop indica usar el secreto `ws_…` tal cual como clave, sin decodificarlo.
    expected = base64.b64encode(hmac.new(secret.encode(), signed, hashlib.sha256).digest()).decode()
    for part in sigs.split():
        version, _, value = part.partition(",")
        if version == "v1" and hmac.compare_digest(value, expected):
            return
    raise WhopError("firma_invalida", "La firma no coincide")


# --- Checkout (lo crea el servidor) ----------------------------------------------------------------

def _headers(api_key: str) -> dict:
    # Sin versión fijada Whop responde con la más nueva, que exige `variant_id` en vez de `plan_id`
    # (400 "variant_id is required for payment mode", comprobado en el sandbox el 2026-11-16).
    # 2025-01-01 acepta `plan_id`, que es lo que guardamos por plan.
    h = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
         "Api-Version-Date": os.getenv("WHOP_API_VERSION_DATE") or API_VERSION_DATE}
    return h


def checkout_event_id(checkout_id: str) -> str:
    """Mismo event_id en el Pixel (navegador) y en la Conversions API: Meta deduplica por él."""
    return f"purchase:{checkout_id}"


def create_checkout(account: dict, plan_code: str, *, fbp: str | None, fbc: str | None,
                    client_ip: str | None, user_agent: str | None, source_url: str | None,
                    redirect_url: str | None = None, ads_consent: bool = True,
                    client: httpx.Client | None = None) -> dict:
    with conn() as c:
        plan = c.execute("SELECT plan_code, whop_plan_id, whop_plan_id_sandbox, active FROM plans "
                         "WHERE plan_code = %s", (plan_code,)).fetchone()
        # El sandbox es solo de las cuentas de prueba (db/117): el resto SIEMPRE paga en producción.
        modo = "sandbox" if pasarelas.es_cuenta_prueba(c, account["account_id"]) else "live"
    creds = pasarelas.credenciales(modo)
    if not creds or not creds["api_key"]:
        if modo == "sandbox":
            raise WhopError("sandbox_sin_configurar", "El modo de prueba no tiene claves en /control")
        raise WhopError("pagos_deshabilitados", "Los pagos todavía no están disponibles")
    if not plan or not plan["active"]:
        raise WhopError("plan_inexistente", "Ese plan no está a la venta")
    whop_plan = plan["whop_plan_id_sandbox"] if modo == "sandbox" else plan["whop_plan_id"]
    if not whop_plan:
        raise WhopError("plan_sin_whop", "Ese plan todavía no se puede pagar en línea")
    body = {"plan_id": whop_plan,
            "metadata": {"qf_account_id": str(account["account_id"]), "qf_plan_code": plan_code}}
    if creds["account_id"]:
        body["account_id"] = creds["account_id"]
    # Sin redirect_url Whop deja al comprador en su propia página de la empresa tras pagar (comprobado
    # en el sandbox el 2026-11-16): se le devuelve siempre a nuestra web, que espera el webhook.
    body["redirect_url"] = redirect_url or f"https://{os.getenv('DOMAIN', 'pronosticosdeportivos.pro').strip()}/?checkout=1"
    try:
        r = (client or httpx).post(f"{pasarelas.api_base(modo)}/checkout_configurations", json=body,
                                   headers=_headers(creds["api_key"]), timeout=15)
        r.raise_for_status()
        checkout_id = r.json()["id"]
    except Exception:  # noqa: BLE001 — el detalle de Whop no sale al cliente
        log.exception("whop: no se pudo crear la checkout_configuration")
        raise WhopError("whop_no_disponible", "No se pudo preparar el pago. Inténtalo de nuevo") from None
    event_id = checkout_event_id(checkout_id)
    if not ads_consent:
        # Sin consentimiento no se conserva nada del navegador (solo servía para Meta) y la decisión
        # queda en la fila: el webhook de compra, que llega sin navegador, la respeta.
        fbp = fbc = client_ip = user_agent = source_url = None
    with conn() as c:
        c.execute(
            """INSERT INTO whop_checkouts (checkout_id, account_id, plan_code, event_id, fbp, fbc,
                                           client_ip, user_agent, source_url, ads_consent, modo)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (checkout_id) DO NOTHING""",
            (checkout_id, account["account_id"], plan_code, event_id, fbp, fbc, client_ip,
             user_agent, source_url, ads_consent, modo))
        if modo == "sandbox":  # pruebas: nada hacia Meta
            return {"checkout_id": checkout_id, "event_id": event_id, "environment": "sandbox"}
        # InitiateCheckout también por servidor: si el Pixel se pierde (bloqueador, red), Meta lo recupera.
        # Mismo event_id que el que dispara el navegador al crear el pago (`ic:<ch>`).
        ctx = {k: v for k, v in (("fbp", fbp), ("fbc", fbc), ("client_ip", client_ip),
                                 ("user_agent", user_agent), ("source_url", source_url)) if v}
        ctx["ads_consent"] = bool(ads_consent)
        price = c.execute("SELECT price_cents, currency FROM plans WHERE plan_code = %s", (plan_code,)).fetchone()
        meta_capi.enqueue(c, account["account_id"], "InitiateCheckout", f"ic:{checkout_id}",
                          {"currency": price["currency"], "value": price["price_cents"] / 100,
                           "content_ids": [plan_code], "content_type": "product", "num_items": 1},
                          action_source="website", web_context=ctx or None)
    return {"checkout_id": checkout_id, "event_id": event_id, "initiate_event_id": f"ic:{checkout_id}",
            "environment": "production"}


# --- Webhooks ---------------------------------------------------------------------------------------

def _cents(money) -> int | None:
    """Importe en centavos. Whop lo manda como número (`33.99`, API actual) o como objeto `{"amount": "33.99"}`."""
    try:
        valor = money["amount"] if isinstance(money, dict) else money
        return int((Decimal(str(valor)) * 100).to_integral_value())
    except (TypeError, KeyError, InvalidOperation):
        return None


def _plan_id(data: dict) -> str | None:
    """El plan llega como `variant_id` (versión 2026-11-14-1 del webhook del sandbox, mismo `plan_…`), como
    `plan_id` (forma plana) o como objeto `plan: {id}` (versión 2025-01-01). Comprobado el 2026-11-16."""
    return data.get("plan_id") or data.get("variant_id") or (data.get("plan") or {}).get("id")


def _membership_id(data: dict) -> str | None:
    return data.get("membership_id") or (data.get("membership") or {}).get("id")


def _when(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _alert(text: str) -> None:
    from ..publish import telegram
    telegram.alert(text)


def _owner(c, data: dict) -> tuple[int | None, dict | None]:
    """Cuenta dueña del pago: metadata del servidor > checkout guardado > membresía ya conocida."""
    checkout = None
    if data.get("checkout_configuration_id"):
        checkout = c.execute("SELECT * FROM whop_checkouts WHERE checkout_id = %s",
                             (data["checkout_configuration_id"],)).fetchone()
    meta = data.get("metadata") or {}
    account_id = meta.get("qf_account_id")
    if account_id and str(account_id).isdigit():
        row = c.execute("SELECT account_id FROM accounts WHERE account_id = %s", (int(account_id),)).fetchone()
        if row:
            return row["account_id"], checkout
    if checkout:
        return checkout["account_id"], checkout
    if _membership_id(data):
        row = c.execute("SELECT account_id FROM whop_payments WHERE membership_id = %s LIMIT 1",
                        (_membership_id(data),)).fetchone()
        if row:
            return row["account_id"], None
    return None, None


def apply_payment(c, data: dict, modo: str = "live", avisar: bool = True) -> dict:
    payment_id = data.get("id")
    if not payment_id:
        raise WhopError("pago_sin_id", "El pago no trae identificador")
    if data.get("status") not in (None, "paid"):
        return {"estado": "ignorado", "motivo": f"estado {data.get('status')}"}
    c.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"whop:{payment_id}",))
    if c.execute("SELECT 1 FROM whop_payments WHERE payment_id = %s", (payment_id,)).fetchone():
        return {"estado": "duplicado"}
    account_id, checkout = _owner(c, data)
    if account_id is None:
        if avisar:
            _alert(f"Whop: pago {payment_id} sin cuenta asociada; revisar a mano")
        return {"estado": "sin_cuenta"}
    if modo == "sandbox" and not pasarelas.es_cuenta_prueba(c, account_id):
        if avisar:
            _alert(f"Whop sandbox: pago {payment_id} de una cuenta no autorizada para pruebas; ignorado")
        return {"estado": "cuenta_no_autorizada"}
    columna = "whop_plan_id_sandbox" if modo == "sandbox" else "whop_plan_id"
    plan = c.execute(f"SELECT plan_code, name, duration_days FROM plans WHERE {columna} = %s",
                     (_plan_id(data),)).fetchone()
    if plan is None or not plan["duration_days"]:
        if avisar:
            _alert(f"Whop: pago {payment_id} con plan {_plan_id(data)} sin plan equivalente")
        return {"estado": "plan_desconocido"}
    # Bloquear la cuenta serializa dos concesiones simultáneas (igual que suscripciones.grant).
    c.execute("SELECT 1 FROM accounts WHERE account_id = %s FOR UPDATE", (account_id,))
    paid_at = _when(data.get("paid_at"))
    last_end = c.execute(
        """SELECT max(ends_at) AS fin FROM subscriptions
           WHERE account_id = %s AND revoked_at IS NULL AND ends_at IS NOT NULL""",
        (account_id,)).fetchone()["fin"]
    start = max(paid_at, last_end) if last_end else paid_at
    end = start + timedelta(days=plan["duration_days"])
    amount = _cents(data.get("total")) or 0
    currency = (data.get("currency") or "usd").upper()
    # Sandbox: acceso real para poder probar, pero importe 0 y nota propia: no cuenta como ingreso.
    sub = suscripciones.grant_store(c, account_id, plan["plan_code"], start, end,
                                    price_cents=0 if modo == "sandbox" else amount, currency=currency,
                                    note=f"whop{'-sandbox' if modo == 'sandbox' else ''}:{payment_id}",
                                    actor=ACTOR)
    previous = c.execute("SELECT 1 FROM whop_payments WHERE membership_id = %s LIMIT 1",
                         (_membership_id(data),)).fetchone() if _membership_id(data) else None
    c.execute(
        """INSERT INTO whop_payments (payment_id, account_id, plan_code, subscription_id, checkout_id,
                                      membership_id, amount_cents, currency, billing_reason, modo)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (payment_id, account_id, plan["plan_code"], sub["subscription_id"],
         data.get("checkout_configuration_id"), _membership_id(data), amount, currency,
         data.get("billing_reason"), modo))
    if modo == "live":
        _enqueue_meta(c, account_id, plan["plan_code"], data, checkout, amount, currency, bool(previous))
    return {"estado": "concedido", "account_id": account_id, "ends_at": end}


def _ads_consent(c, account_id: int, checkout: dict | None) -> bool:
    """Decisión de medición de quien compró: la de su checkout, o la del último si el pago (una renovación)
    no trae checkout. Sin ninguna fila (cuentas anteriores a db/104) se mantiene el comportamiento previo."""
    row = checkout
    if row is None:
        row = c.execute("SELECT ads_consent FROM whop_checkouts WHERE account_id = %s "
                        "ORDER BY created_at DESC LIMIT 1", (account_id,)).fetchone()
    return row is None or row.get("ads_consent") is not False


def _enqueue_meta(c, account_id: int, plan_code: str, data: dict, checkout: dict | None,
                  amount: int, currency: str, is_renewal: bool) -> None:
    ctx = {k: checkout[k] for k in ("fbp", "fbc", "client_ip", "user_agent", "source_url")
           if checkout and checkout.get(k)}
    if data.get("ip_address") and "client_ip" not in ctx:
        ctx["client_ip"] = data["ip_address"]
    if not _ads_consent(c, account_id, checkout):
        ctx = {"ads_consent": False}
    billing = data.get("billing_address") or {}
    country = billing.get("country") or None
    custom = {"currency": currency, "value": amount / 100, "content_ids": [plan_code],
              "content_type": "product", "num_items": 1, "_country": country,
              "_ct": billing.get("city"), "_st": billing.get("state"), "_zp": billing.get("postal_code"),
              "_ph": data.get("customer_phone")}
    # Compra inicial: mismo event_id que el Pixel. Renovación: id propio del pago (el navegador no está).
    purchase_id = (checkout["event_id"] if checkout and not is_renewal
                   else f"purchase:{data['id']}")
    meta_capi.enqueue(c, account_id, "Purchase", purchase_id, custom,
                      action_source="website", web_context=ctx or None)
    if not is_renewal:
        meta_capi.enqueue(c, account_id, "Subscribe", f"subscribe:{data['id']}",
                          {**custom, "order_id": data["id"]},
                          action_source="website", web_context=ctx or None)


def apply_membership(c, data: dict, *, deactivated: bool = False) -> dict:
    """Sin acceso → se revocan los periodos futuros cobrados. `membership.deactivated` ya lo dice;
    en `membership.updated` solo cuenta el estado canceled/expired."""
    if not deactivated and data.get("status") not in ("canceled", "expired"):
        return {"estado": "ignorado"}
    rows = c.execute(
        """SELECT p.subscription_id FROM whop_payments p
           JOIN subscriptions s USING (subscription_id)
           WHERE p.membership_id = %s AND s.revoked_at IS NULL AND s.ends_at > now()""",
        (data.get("id"),)).fetchall()
    n = sum(1 for r in rows
            if suscripciones.revoke_in(c, r["subscription_id"], ACTOR, f"whop: membresía {data.get('status') or 'desactivada'}"))
    return {"estado": "revocado", "periodos": n}


def _pago_de(c, payment_id: str | None, modo: str) -> tuple[dict | None, str | None]:
    """Fila de whop_payments y, si no se puede actuar sobre ella, el motivo: `desconocido` o `otro_modo`
    (el webhook de pruebas no toca pagos de producción ni al revés)."""
    row = c.execute("SELECT payment_id, account_id, subscription_id, membership_id, amount_cents, modo "
                    "FROM whop_payments WHERE payment_id = %s", (payment_id,)).fetchone() if payment_id else None
    if row is None or row["subscription_id"] is None:
        return None, "desconocido"
    if row["modo"] != modo:
        return None, "otro_modo"
    return row, None


def _avisar_una_vez(c, clave: str, texto: str, payment_id: str | None = None) -> bool:
    """Avisa por Telegram solo la primera vez que se ve `clave` (Whop reenvía `*.updated`)."""
    nuevo = c.execute("INSERT INTO whop_ajustes (clave, payment_id, detalle) VALUES (%s,%s,%s) "
                      "ON CONFLICT (clave) DO NOTHING RETURNING 1", (clave, payment_id, texto[:300])).fetchone()
    if nuevo:
        _alert(texto)
    return bool(nuevo)


def _revocar_pago(c, row: dict, motivo: str, modo: str) -> dict:
    """Quita el periodo de ese pago y pide cancelar la membresía (para que no se vuelva a cobrar)."""
    done = suscripciones.revoke_in(c, row["subscription_id"], ACTOR, motivo)
    out = {"estado": "revocado" if done else "ya_revocado"}
    if done and row["membership_id"]:
        out["cancelar"] = (modo, row["membership_id"], motivo)
    return out


def _resolver_reembolso(c, row: dict, reembolsado_cents: int, ref: str, modo: str) -> dict:
    """Total (o sin importe) → revoca y cancela. Parcial → no quita el acceso y avisa una vez: el titular decide."""
    total = row["amount_cents"] or 0
    if total <= 0 or reembolsado_cents >= total:
        return _revocar_pago(c, row, f"whop: reembolso {ref}", modo)
    _avisar_una_vez(c, f"parcial:{row['payment_id']}:{reembolsado_cents}",
                    f"Whop: reembolso PARCIAL de {reembolsado_cents / 100:.2f} sobre {total / 100:.2f} en el pago "
                    f"{row['payment_id']}. El acceso sigue activo; si hay que quitarlo, revócalo en /control.",
                    row["payment_id"])
    return {"estado": "parcial"}


def apply_refund(c, data: dict, modo: str = "live") -> dict:
    """refund.created / refund.updated con estado `succeeded`. Los reembolsos de un mismo pago se suman:
    si cubren el total se revoca el periodo y se cancela la membresía; si no, solo se avisa."""
    if data.get("status") != "succeeded":
        return {"estado": "ignorado", "motivo": f"estado {data.get('status')}"}
    # Versión 2026-11-14-1 del webhook: el pago viene anidado (`payment: {id}`); antes, `payment_id`.
    payment_id = data.get("payment_id") or (data.get("payment") or {}).get("id")
    row, motivo = _pago_de(c, payment_id, modo)
    if row is None:
        if motivo == "otro_modo":
            return {"estado": "otro_modo"}
        _alert(f"Whop: reembolso {data.get('id')} de un pago desconocido ({payment_id})")
        return {"estado": "pago_desconocido"}
    total = row["amount_cents"] or 0
    cents = _cents(data.get("amount")) if data.get("amount") is not None else total
    c.execute("INSERT INTO whop_ajustes (clave, payment_id, amount_cents, detalle) VALUES (%s,%s,%s,'reembolso') "
              "ON CONFLICT (clave) DO NOTHING", (f"reembolso:{data.get('id')}", payment_id, cents or 0))
    suma = c.execute("SELECT coalesce(sum(amount_cents), 0) AS s FROM whop_ajustes "
                     "WHERE payment_id = %s AND clave LIKE 'reembolso:%%'", (payment_id,)).fetchone()["s"]
    return _resolver_reembolso(c, row, int(suma), str(data.get("id")), modo)


# Estados de un contracargo formal que dejan el dinero retenido o perdido; `won` lo devuelve.
_DISPUTA_ABIERTA = {"needs_response", "under_review", "generating_response", "lost"}


def apply_dispute(c, data: dict, modo: str = "live") -> dict:
    """dispute.created / dispute.updated: un contracargo formal retira el acceso; uno ganado no lo restaura solo
    (las suscripciones solo se revocan, db/043): se avisa para concederlo a mano. Los avisos tempranos
    (`warning_*`) y `prevented` no tocan nada."""
    payment_id = data.get("payment_id") or (data.get("payment") or {}).get("id")
    estado = data.get("status")
    if estado not in _DISPUTA_ABIERTA and estado != "won":
        return {"estado": "ignorado", "motivo": f"estado {estado}"}
    row, motivo = _pago_de(c, payment_id, modo)
    if row is None:
        if motivo == "otro_modo":
            return {"estado": "otro_modo"}
        _alert(f"Whop: contracargo {data.get('id')} de un pago desconocido ({payment_id})")
        return {"estado": "pago_desconocido"}
    if estado == "won":
        _avisar_una_vez(c, f"disputa:{data.get('id')}:won",
                        f"Whop: contracargo {data.get('id')} GANADO (pago {payment_id}). El acceso se había retirado: "
                        "restaura el periodo a mano desde /control si corresponde.", payment_id)
        return {"estado": "ganado"}
    out = _revocar_pago(c, row, f"whop: contracargo {data.get('id')}", modo)
    if out["estado"] == "revocado":
        _avisar_una_vez(c, f"disputa:{data.get('id')}:abierta",
                        f"Whop: contracargo {data.get('id')} ({estado}) sobre el pago {payment_id}: acceso retirado y "
                        "renovación cancelada. Responde a la disputa en Whop.", payment_id)
    return out


def _cancelar_membresia(modo: str, membership_id: str, motivo: str, client: httpx.Client | None = None) -> None:
    """Whop sigue cobrando una membresía aunque se reembolse el pago: se pide cancelarla al final del
    periodo (sin cortar el acceso de otros periodos ya pagados). Nunca lanza: si falla, avisa para hacerlo a mano."""
    try:
        creds = pasarelas.credenciales(modo)
        r = (client or httpx).patch(f"{pasarelas.api_base(modo)}/memberships/{membership_id}",
                                    json={"cancel_at_period_end": True}, headers=_headers(creds["api_key"]), timeout=15)
        r.raise_for_status()
    except Exception:  # noqa: BLE001 — el detalle de Whop no se propaga: lo que importa es que alguien lo sepa
        log.exception("whop: no se pudo cancelar la membresía %s", membership_id)
        _alert(f"Whop ({modo}): no se pudo cancelar la membresía {membership_id} tras «{motivo}». "
               "Cancélala a mano en Whop o se volverá a cobrar.")


def handle_event(webhook_id: str, event: dict, modo: str = "live") -> dict:
    """Una sola transacción: si algo falla, el webhook-id no queda registrado y Whop reintenta.
    La cancelación de la membresía (llamada a Whop) va después de confirmar la base."""
    etype = event.get("type", "")
    data = event.get("data") or {}
    with conn() as c:
        new = c.execute(
            "INSERT INTO whop_webhooks (webhook_id, event_type) VALUES (%s,%s) ON CONFLICT DO NOTHING RETURNING 1",
            (webhook_id, etype)).fetchone()
        if not new:
            return {"estado": "duplicado"}
        if etype == "payment.succeeded":
            return apply_payment(c, data, modo)
        if etype in ("refund.created", "refund.updated"):
            result = apply_refund(c, data, modo)
        elif etype in ("dispute.created", "dispute.updated"):
            result = apply_dispute(c, data, modo)
        elif etype == "dispute_alert.created":
            result = _aviso_temprano(c, data)
        elif etype in ("membership.updated", "membership.deactivated"):
            return apply_membership(c, data, deactivated=etype == "membership.deactivated")
        else:
            return {"estado": "ignorado", "tipo": etype}
    cancelar = result.pop("cancelar", None)
    if cancelar:
        _cancelar_membresia(*cancelar)
    return result


def _aviso_temprano(c, data: dict) -> dict:
    """dispute_alert.created: alerta previa al contracargo (a veces Whop reembolsa solo). Solo se avisa."""
    _avisar_una_vez(c, f"alerta:{data.get('id')}",
                    f"Whop: alerta temprana de contracargo {data.get('id')} sobre el pago {data.get('payment_id')}. "
                    "Todavía no se ha retirado el acceso.", data.get("payment_id"))
    return {"estado": "alerta"}


def parse(body: bytes) -> dict:
    try:
        event = json.loads(body)
    except ValueError:
        raise WhopError("cuerpo_invalido", "El cuerpo no es JSON") from None
    if not isinstance(event, dict):
        raise WhopError("cuerpo_invalido", "El cuerpo no es un evento")
    return event


__all__ = ["WhopError", "verify_signature", "create_checkout", "handle_event", "parse",
           "enabled", "checkout_event_id"]
