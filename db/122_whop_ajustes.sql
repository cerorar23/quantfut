-- Reembolsos, contracargos y avisos de Whop ya atendidos (2026-12-17, auditoría de pagos). Aditiva.
-- Sirve para tres cosas: sumar reembolsos parciales de un mismo pago, no repetir el aviso ni la
-- cancelación cuando Whop reenvía `refund.updated` / `dispute.updated`, y que la conciliación no
-- vuelva a avisar a cada pasada de lo mismo.
CREATE TABLE IF NOT EXISTS whop_ajustes (
    clave        TEXT        PRIMARY KEY,
    payment_id   TEXT,
    amount_cents BIGINT,
    detalle      TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS whop_ajustes_pago ON whop_ajustes (payment_id) WHERE payment_id IS NOT NULL;
