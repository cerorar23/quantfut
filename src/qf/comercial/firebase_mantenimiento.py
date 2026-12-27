"""Daily expiry of disposable Firebase records; never edits the business ledger."""
from ..db import conn

# La app vuelve a registrar el dispositivo en cada inicio de sesión (`updated_at`). FCM recomienda
# retirar los tokens sin actividad en vez de esperar a que caduquen: en Android caducan a los 270 días
# y en iOS nunca (firebase.google.com/docs/cloud-messaging/manage-tokens).
DEVICE_STALE_DAYS = 60


def clean() -> dict[str, int]:
    with conn() as c:
        # Remove dependent queue rows before notifications or devices.
        queue = c.execute(
            """DELETE FROM notification_outbox o
               WHERE EXISTS (SELECT 1 FROM account_notifications n
                             WHERE n.notification_id=o.notification_id
                             AND n.expires_at < now()-interval '30 days')
                  OR EXISTS (SELECT 1 FROM push_devices d
                             WHERE d.installation_id=o.installation_id
                             AND d.updated_at < now()-make_interval(days=>%s))""",
            (DEVICE_STALE_DAYS,)).rowcount
        notifications = c.execute(
            "DELETE FROM account_notifications WHERE expires_at < now()-interval '30 days'").rowcount
        devices = c.execute(
            "DELETE FROM push_devices WHERE updated_at < now()-make_interval(days=>%s)",
            (DEVICE_STALE_DAYS,)).rowcount
        meta_identities = c.execute(
            "DELETE FROM meta_identities WHERE updated_at < now()-interval '90 days'").rowcount
        # Solo eventos ya resueltos: un pendiente se reintenta o caduca por MAX_AGE en meta_capi.
        meta_events = c.execute(
            """DELETE FROM meta_events WHERE status <> 'pendiente'
               AND created_at < now()-interval '90 days'""").rowcount
    return {"queue": queue, "notifications": notifications, "devices": devices,
            "meta_identities": meta_identities, "meta_events": meta_events}


if __name__ == "__main__":
    import json
    print(json.dumps(clean()))
