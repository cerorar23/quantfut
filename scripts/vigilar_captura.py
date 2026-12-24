"""Aviso por Telegram si el recolector de cuotas de PropLine deja de capturar (canal operativo TG_ALERT_CHAT).

Fútbol, NBA y tenis leen el mismo archivo: si el recolector se para, se paran los tres. Corre en el host por cron, sin
Docker, y dice el motivo que dejó el propio recolector (`stop`). Complementa a `vigilar_disco.py`, que avisa antes de
que falte espacio; este ve cualquier otra causa (clave, cuota del proveedor, contenedor, cron). Entre el 18 y el
24-dic-2026 hubo seis días sin cuotas y solo lo dijo el chequeo diario, mezclado con otros fallos.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vigilar_disco import ENV, enviar, leer_env  # noqa: E402

LOGS = Path("/home/qf/propline-shared/logs")
ESTADO = Path("/home/qf/.local/share/quantfut/vigilar_captura.json")
LIMITE_H = 3        # el recolector corre cada hora: tres pasadas seguidas sin captura
RECORDAR_H = 6
COLA_BYTES = 8 * 1024**2   # varias horas de registro; una pasada escribe unos 60 KB
MOTIVOS = {
    "archive_disk_reserve": "quedan menos de 5 GiB libres en el disco del VPS",
    "account_reserve": "se agotó la cuota diaria de PropLine",
    "local_daily_cap": "se alcanzó el tope diario propio de peticiones",
}


def leer_registro(carpeta: Path, ahora: datetime) -> list[dict]:
    """Informes de pasada (los que llevan `stop`) del mes en curso y del anterior, en orden."""
    anterior = ahora.replace(day=1) - timedelta(days=1)
    informes = []
    for mes in (anterior, ahora):
        try:
            with (carpeta / f"{mes:%Y-%m}.log").open("rb") as f:
                f.seek(max(0, f.seek(0, os.SEEK_END) - COLA_BYTES))
                lineas = f.read().decode("utf-8", "replace").splitlines()
        except FileNotFoundError:
            continue
        for linea in lineas:
            if '"stop"' not in linea:
                continue
            try:
                r = json.loads(linea)
                datetime.fromisoformat(r["finished_at"])
            except (ValueError, KeyError, TypeError):
                continue
            informes.append(r)
    return informes


def situacion(informes: list[dict], ahora: datetime) -> dict:
    """Horas desde la última pasada que trajo algo y motivo de la última que no."""
    utiles = [r for r in informes if r.get("receipts")]
    horas = (ahora - datetime.fromisoformat(utiles[-1]["finished_at"])).total_seconds() / 3600 if utiles else None
    ultimo = informes[-1] if informes else None
    if ultimo is None or ahora - datetime.fromisoformat(ultimo["finished_at"]) > timedelta(hours=LIMITE_H):
        motivo = "el recolector no termina ninguna pasada (cron, Docker o contenedor)"
    elif ultimo.get("receipts"):
        motivo = None
    else:
        stop = ultimo.get("stop")
        motivo = MOTIVOS.get(stop, stop or f"{ultimo.get('failures', 0)} peticiones fallidas y ninguna respuesta")
    return {"horas": horas, "motivo": motivo, "parada": horas is None or horas > LIMITE_H}


def texto(s: dict) -> str:
    if not s["parada"]:
        return "✅ QUANTFUT · La captura de cuotas de PropLine ha vuelto a funcionar."
    hace = f"desde hace {s['horas']:.0f} h" if s["horas"] is not None else "sin ninguna captura registrada"
    return (f"🔴 QUANTFUT · Captura de cuotas PARADA {hace}: {s['motivo'] or 'motivo desconocido'}. "
            "Afecta a fútbol, NBA y tenis.")


def revisar(s: dict, ruta: Path, mandar, ahora: float) -> dict:
    try:
        previo = json.loads(ruta.read_text(encoding="utf-8"))
        parada, enviado = bool(previo["parada"]), float(previo["enviado_en"])
    except (OSError, ValueError, KeyError, TypeError):
        parada, enviado = False, 0.0
    avisar = s["parada"] != parada or (s["parada"] and ahora - enviado >= RECORDAR_H * 3600)
    if avisar:
        mandar(texto(s))  # si falla no se guarda: la siguiente pasada reintenta
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta.with_suffix(".tmp")
        tmp.write_text(json.dumps({"parada": s["parada"], "enviado_en": ahora}), encoding="utf-8")
        os.replace(tmp, ruta)
    return {**s, "avisado": avisar}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--simulacro", action="store_true", help="solo muestra la situación: ni envía ni guarda")
    a = p.parse_args()
    ahora = datetime.now(timezone.utc)
    fecha = ahora.isoformat(timespec="seconds")
    try:
        s = situacion(leer_registro(LOGS, ahora), ahora)
        if a.simulacro:
            print(json.dumps({"fecha": fecha, **s, "texto": texto(s)}, ensure_ascii=False))
            return 0
        env = leer_env(ENV)
        r = revisar(s, ESTADO, lambda m: enviar(m, env), time.time())
    except Exception as exc:  # noqa: BLE001 — solo el tipo: la URL de Telegram lleva el token
        print(json.dumps({"fecha": fecha, "error": type(exc).__name__}))
        return 1
    print(json.dumps({"fecha": fecha, **r}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
