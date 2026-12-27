-- 120: tipos de aviso push, horas de silencio y zona horaria del dispositivo (19-nov-2026; revisado el 27-dic-2026).
-- Fase P1 de apps/mobile/docs/PLAN_NOTIFICACIONES_PUSH_20261119.md.
--
-- account_notifications.kind   = tipo de aviso; 'general' = avisos anteriores a esta migración.
-- account_notifications.params = datos para componer el texto en el idioma y la hora local de cada
--                                dispositivo (nunca contenido protegido: lo valida el código).
-- firebase_preferences.push_kinds = tipos elegidos; NULL = los de por defecto (pick_gratis, escalera,
--                                parley, vip_listos, resumen_resultados). 'general' y 'cuenta' no se pueden apagar por tipo.
-- firebase_preferences.push_promo_consent_at = consentimiento explícito para el recordatorio de
--                                monedas (Apple 4.5.4); sin él ese tipo no se envía.
-- firebase_preferences.quiet_start/quiet_end = horas de silencio locales (iguales = sin silencio).
-- push_devices.timezone        = zona IANA del dispositivo; NULL = la zona por defecto del código.
-- notification_outbox.push_id  = envío FCM que llevó la fila (varias filas agrupadas comparten uno).
BEGIN;

ALTER TABLE account_notifications ADD COLUMN IF NOT EXISTS kind TEXT NOT NULL DEFAULT 'general';
ALTER TABLE account_notifications ADD COLUMN IF NOT EXISTS params JSONB NOT NULL DEFAULT '{}'::jsonb;
ALTER TABLE account_notifications DROP CONSTRAINT IF EXISTS account_notifications_kind_check;
ALTER TABLE account_notifications ADD CONSTRAINT account_notifications_kind_check CHECK (kind IN (
    'general', 'cuenta', 'pick_gratis', 'escalera', 'parley', 'vip_listos',
    'resumen_resultados', 'inicio_partido', 'recordatorio_monedas'));

ALTER TABLE firebase_preferences ADD COLUMN IF NOT EXISTS push_kinds TEXT[];
ALTER TABLE firebase_preferences DROP CONSTRAINT IF EXISTS firebase_preferences_push_kinds_check;
ALTER TABLE firebase_preferences ADD CONSTRAINT firebase_preferences_push_kinds_check
    CHECK (push_kinds IS NULL OR push_kinds <@ ARRAY['pick_gratis','escalera','parley','vip_listos',
        'resumen_resultados','inicio_partido','recordatorio_monedas']::TEXT[]);
ALTER TABLE firebase_preferences ADD COLUMN IF NOT EXISTS push_promo_consent_at TIMESTAMPTZ;
ALTER TABLE firebase_preferences ADD COLUMN IF NOT EXISTS quiet_start SMALLINT NOT NULL DEFAULT 22
    CHECK (quiet_start BETWEEN 0 AND 23);
ALTER TABLE firebase_preferences ADD COLUMN IF NOT EXISTS quiet_end SMALLINT NOT NULL DEFAULT 8
    CHECK (quiet_end BETWEEN 0 AND 23);

ALTER TABLE push_devices ADD COLUMN IF NOT EXISTS timezone TEXT
    CHECK (timezone IS NULL OR timezone ~ '^[A-Za-z_]+(/[A-Za-z0-9_+-]+){0,2}$');

ALTER TABLE notification_outbox ADD COLUMN IF NOT EXISTS push_id UUID;
-- Tope diario: cuenta los envíos del día por dispositivo.
CREATE INDEX IF NOT EXISTS idx_notification_outbox_sent
    ON notification_outbox (installation_id, sent_at) WHERE sent_at IS NOT NULL;
-- Agrupación: filas pendientes del mismo dispositivo.
CREATE INDEX IF NOT EXISTS idx_notification_outbox_pending
    ON notification_outbox (installation_id, next_attempt_at) WHERE sent_at IS NULL;

COMMIT;
