"""Aviso de disco del VPS por Telegram (canal operativo TG_ALERT_CHAT).

Corre en el host por cron, solo con la biblioteca estándar: tiene que avisar aunque Docker esté caído.
El recolector de PropLine se detiene con menos de 5 GiB libres (`archive_disk_reserve`); el 18-dic-2026 eso
paró las cuotas seis días. Avisa al empeorar de nivel, recuerda mientras siga y avisa una vez al recuperarse.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import time
import urllib.parse
import urllib.request

GIB = 1024**3
AVISO_GIB, URGENTE_GIB, PARADA_GIB = 15, 8, 5
MARGEN_GIB = 1  # para dar por recuperado un nivel: evita avisos repetidos al oscilar en el umbral
RECORDAR_H = {"aviso": 24, "urgente": 6}
ORDEN = {"ok": 0, "aviso": 1, "urgente": 2}
ENV = Path("/home/qf/quantfut/.env")
ESTADO = Path("/home/qf/.local/share/quantfut/vigilar_disco.json")


def nivel(libre_gib: float, previo: str = "ok") -> str:
    """Nivel actual; bajar de gravedad exige superar el umbral con margen."""
    urgente = URGENTE_GIB + (MARGEN_GIB if previo == "urgente" else 0)
    aviso = AVISO_GIB + (MARGEN_GIB if previo != "ok" else 0)
    return "urgente" if libre_gib < urgente else "aviso" if libre_gib < aviso else "ok"


def toca_avisar(actual: str, previo: str, enviado_en: float, ahora: float) -> bool:
    if ORDEN[actual] > ORDEN[previo] or (actual == "ok" and previo != "ok"):
        return True
    return actual != "ok" and ahora - enviado_en >= RECORDAR_H[actual] * 3600


def texto(actual: str, libre_gib: float, total_gib: float) -> str:
    cifra = f"{libre_gib:.1f} GiB libres de {total_gib:.0f}"
    if actual == "ok":
        return f"✅ QUANTFUT · Disco del VPS recuperado: {cifra}."
    if libre_gib < PARADA_GIB:
        return (f"🔴 QUANTFUT · Disco del VPS: {cifra}. La captura de cuotas de PropLine está PARADA "
                f"(necesita {PARADA_GIB} GiB) y la NBA deja de sellar.")
    icono = "🔴" if actual == "urgente" else "⚠️"
    return (f"{icono} QUANTFUT · Disco del VPS: {cifra}. Con menos de {PARADA_GIB} GiB se para la captura de "
            f"cuotas de PropLine: quedan {libre_gib - PARADA_GIB:.1f} GiB de margen.")


def leer_env(ruta: Path) -> dict[str, str]:
    pares = (l.split("=", 1) for l in ruta.read_text(encoding="utf-8").splitlines()
             if "=" in l and not l.lstrip().startswith("#"))
    return {k.strip(): v.strip().strip("\"'") for k, v in pares}


def enviar(mensaje: str, env: dict[str, str]) -> None:
    datos = urllib.parse.urlencode({"chat_id": env["TG_ALERT_CHAT"], "text": mensaje}).encode()
    url = f"https://api.telegram.org/bot{env['TG_BOT_TOKEN']}/sendMessage"
    with urllib.request.urlopen(url, data=datos, timeout=20) as r:
        if not json.load(r).get("ok"):
            raise RuntimeError("Telegram rechazó el mensaje")


def leer_estado(ruta: Path) -> dict:
    try:
        e = json.loads(ruta.read_text(encoding="utf-8"))
        return {"nivel": e["nivel"] if e["nivel"] in ORDEN else "ok", "enviado_en": float(e["enviado_en"])}
    except (OSError, ValueError, KeyError, TypeError):
        return {"nivel": "ok", "enviado_en": 0.0}


def revisar(libre: int, total: int, ruta_estado: Path, mandar, ahora: float) -> dict:
    previo = leer_estado(ruta_estado)
    actual = nivel(libre / GIB, previo["nivel"])
    avisar = toca_avisar(actual, previo["nivel"], previo["enviado_en"], ahora)
    if avisar:
        mandar(texto(actual, libre / GIB, total / GIB))  # si falla no se guarda: la siguiente pasada reintenta
    if avisar or actual != previo["nivel"]:
        ruta_estado.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta_estado.with_suffix(".tmp")
        tmp.write_text(json.dumps({"nivel": actual, "enviado_en": ahora if avisar else previo["enviado_en"]}),
                       encoding="utf-8")
        os.replace(tmp, ruta_estado)
    return {"nivel": actual, "libre_gib": round(libre / GIB, 1), "avisado": avisar}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--probar", action="store_true", help="envía un mensaje de prueba y no toca el estado")
    a = p.parse_args()
    uso = shutil.disk_usage("/")
    fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        env = leer_env(ENV)
        if a.probar:
            enviar(f"🔧 QUANTFUT · Prueba del aviso de disco: {uso.free / GIB:.1f} GiB libres. Avisará por debajo de "
                   f"{AVISO_GIB} GiB.", env)
            r = {"prueba": True, "libre_gib": round(uso.free / GIB, 1)}
        else:
            r = revisar(uso.free, uso.total, ESTADO, lambda m: enviar(m, env), time.time())
    except Exception as exc:  # noqa: BLE001 — solo el tipo: la URL de Telegram lleva el token
        print(json.dumps({"fecha": fecha, "error": type(exc).__name__, "libre_gib": round(uso.free / GIB, 1)}))
        return 1
    print(json.dumps({"fecha": fecha, **r}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
