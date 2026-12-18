"""Conciliación de pagos con Whop (auditoría del 2026-12-17).

El acceso se concede desde el webhook `payment.succeeded`, pero un webhook puede perderse (caída, firma
mal configurada, secreto cambiado) y el cliente habría pagado sin recibir nada. Esta pasada lee los pagos
recientes de la API de Whop y aplica los que la base no conoce, con la misma función que el webhook
(`whop.apply_payment`: idempotente por `payment_id`). También ve lo que el webhook de reembolsos o de
contracargos no entregó. Se programa cada 30 minutos en el worker.

La clave de Whop necesita el permiso `payment:basic:read`; sin él se avisa una vez al día.
"""
from __future__ import annotations

import logging
import sys
from datetime import datetime, timedelta, timezone

import httpx

from ..db import conn
from . import pasarelas, whop

log = logging.getLogger(__name__)
MAX_PAGINAS = 10


class SinPermiso(Exception):
    pass


def _listar(modo: str, creds: dict, client, dias: int):
    """Pagos de los últimos `dias`, de más nuevo a más viejo, paginando con el cursor de Whop."""
    desde = datetime.now(timezone.utc) - timedelta(days=dias)
    params: dict = {"first": 100}
    if creds.get("account_id"):
        params["company_id"] = creds["account_id"]
    for _ in range(MAX_PAGINAS):
        r = (client or httpx).get(f"{pasarelas.api_base(modo)}/payments", params=params,
                                  headers=whop._headers(creds["api_key"]), timeout=20)
        if r.status_code in (400, 401, 403):
            raise SinPermiso(r.text[:150])
        r.raise_for_status()
        body = r.json()
        pagina = body.get("data") or []
        yield from pagina
        info = body.get("page_info") or {}
        if not info.get("has_next_page") or not info.get("end_cursor"):
            return
        if pagina and all(whop._when(p.get("created_at")) < desde for p in pagina):
            return
        params["after"] = info["end_cursor"]


def _en_disputa(pago: dict) -> bool:
    sub = (pago.get("substatus") or "").lower()
    return "dispute" in sub and "won" not in sub


def _reembolsado_cents(pago: dict) -> int:
    return whop._cents(pago.get("refunded_amount")) or 0


def conciliar(modo: str, *, client=None, dias: int = 7) -> dict:
    """Aplica lo que Whop ya cobró (o reembolsó, o le disputaron) y la base no sabe."""
    resumen = {"modo": modo, "estado": "ok", "concedidos": 0, "revocados": 0, "pendientes": 0}
    creds = pasarelas.credenciales(modo)
    if not creds or not creds.get("api_key"):
        return {**resumen, "estado": "sin_claves"}
    cancelar: list[tuple] = []
    try:
        pagos = list(_listar(modo, creds, client, dias))
    except SinPermiso:
        with conn() as c:
            whop._avisar_una_vez(
                c, f"sinpermiso:{modo}:{datetime.now(timezone.utc):%Y-%m-%d}",
                f"Whop ({modo}): la conciliación no puede leer los pagos. Añade el permiso payment:basic:read "
                "a la clave de API; mientras tanto un webhook perdido no se detecta.")
        return {**resumen, "estado": "sin_permiso"}
    for pago in pagos:
        if pago.get("status") != "paid":
            continue
        pid = pago.get("id")
        cents_reemb = _reembolsado_cents(pago)
        with conn() as c:
            fila = c.execute("SELECT payment_id FROM whop_payments WHERE payment_id = %s", (pid,)).fetchone()
            if fila is None:
                # Nunca concedido: si ya está reembolsado o en disputa no hay nada que dar.
                if cents_reemb > 0 or _en_disputa(pago):
                    continue
                conocido = c.execute("SELECT 1 FROM whop_ajustes WHERE clave = %s", (f"sinconceder:{pid}",)).fetchone()
                res = whop.apply_payment(c, pago, modo, avisar=not conocido)
                if res["estado"] == "concedido":
                    resumen["concedidos"] += 1
                    whop._avisar_una_vez(
                        c, f"conciliado:{pid}",
                        f"Whop ({modo}): el pago {pid} no había llegado por webhook; la conciliación concedió el acceso. "
                        "Revisa el webhook de Whop (secreto y URL).", pid)
                elif res["estado"] in ("sin_cuenta", "plan_desconocido", "cuenta_no_autorizada"):
                    resumen["pendientes"] += 1
                    c.execute("INSERT INTO whop_ajustes (clave, payment_id, detalle) VALUES (%s,%s,%s) "
                              "ON CONFLICT (clave) DO NOTHING", (f"sinconceder:{pid}", pid, res["estado"]))
                continue
            row, _ = whop._pago_de(c, pid, modo)
            if row is None:
                continue
            if _en_disputa(pago):
                res = whop._revocar_pago(c, row, f"whop: contracargo (conciliación) {pid}", modo)
            elif cents_reemb > 0:
                res = whop._resolver_reembolso(c, row, cents_reemb, f"conciliación {pid}", modo)
            else:
                continue
            if res["estado"] == "revocado":
                resumen["revocados"] += 1
                if res.get("cancelar"):
                    cancelar.append(res["cancelar"])
    for args in cancelar:
        whop._cancelar_membresia(*args)
    return resumen


def main(argv: list[str] | None = None) -> int:
    dias = 7
    args = argv if argv is not None else sys.argv[1:]
    if args[:1] == ["--dias"] and len(args) > 1:
        dias = int(args[1])
    for modo in ("live", "sandbox"):
        try:
            print(conciliar(modo, dias=dias))
        except Exception:  # noqa: BLE001 — una pasada fallida no debe tumbar la otra; queda en el registro
            log.exception("conciliación de Whop (%s) falló", modo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
