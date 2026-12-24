"""Mueve al PC los meses cerrados del archivo compartido de PropLine (corre en el PC, no en el servidor).

    python scripts/archivar_propline.py copiar 2026-12      baja los objetos del mes (6 conexiones; se puede repetir)
    python scripts/archivar_propline.py verificar 2026-12   cada objeto descomprime, su SHA-256 es su nombre y no falta ninguno
    python scripts/archivar_propline.py quitar 2026-12      cuenta lo que se quitaría del servidor; con --confirmo lo borra

Destino: `data/propline_archivo/AAAA-MM/objetos_X.tar` (X = primer dígito del hash) e `index.sqlite` con los recibos.
Un objeto es del mes de su ÚLTIMO recibo. `quitar` solo toca cuotas de fútbol (`/v1/sports/soccer_*/odds`) ya verificadas
aquí: la API relee del servidor las de NBA y tenis selladas, y los cierres y resultados sirven para liquidar.
El índice del servidor no se toca. Para restaurar: extraer el .tar en la raíz del archivo (`propline_shared/`).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tarfile

DESTINO = Path(os.environ.get("QF_PROPLINE_ARCHIVO",
                              r"C:\Users\huye\Documents\apuesta proyec\data\propline_archivo"))
SSH = ["ssh", "-o", "BatchMode=yes", os.environ.get("QF_SSH", "quantfut")]
MES = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
OBJETO = re.compile(r"objects/[0-9a-f]{2}/[0-9a-f]{64}\.json\.(gz|xz)")
DIAS_CERRADO = 14      # el mes tiene que llevar cerrado al menos esto antes de quitar nada

# --- Código que corre en el servidor, dentro de la imagen del worker y con el usuario del recolector ---
CABECERA = """
import json, os, shutil, sqlite3, sys, tarfile
sys.path.insert(0, '/app/src')
from qf.ingest import propline_shared as ps
R = '/a/propline_shared/'
db = ps.connect_ro(R + 'index.sqlite')
"""
INDICE = CABECERA + """
d = sqlite3.connect('/tmp/i.sqlite'); db.backup(d); d.close()
shutil.copyfileobj(open('/tmp/i.sqlite', 'rb'), sys.stdout.buffer)
"""
EMPAQUETAR = CABECERA + """
t = tarfile.open(fileobj=sys.stdout.buffer, mode='w|')
for (p,) in db.execute("SELECT body_path FROM receipts WHERE body_path LIKE ? GROUP BY body_path "
                       "HAVING substr(max(received_at), 1, 7) = ? ORDER BY 1", ('objects/' + ARGS[1] + '%', ARGS[0])):
    t.add(R + p, arcname=p)
t.close()
"""
QUITAR = CABECERA + """
permitidos = {p for (p,) in db.execute(
    "SELECT x.body_path FROM receipts x JOIN requests r ON r.id = x.request_id WHERE x.body_path <> '' "
    "GROUP BY x.body_path HAVING substr(max(x.received_at), 1, 7) = ? "
    "AND min(r.path LIKE '/v1/sports/soccer%/odds') = 1", (ARGS[0],))}
n = b = 0
for p in ARGS[2]:
    if p in permitidos and os.path.exists(R + p):
        n += 1; b += os.path.getsize(R + p)
        if ARGS[1]: os.unlink(R + p)
print(json.dumps({'objetos': n, 'gib': round(b / 2**30, 2), 'borrados': ARGS[1]}))
"""


def orden(escribir: bool = False) -> str:
    # --log-driver none: si no, Docker guarda en disco todo lo que sale por stdout (el propio archivo, varios GB).
    modo = "" if escribir else ":ro"
    return ("U=$(python3 -c \"import json;print(json.load(open('$HOME/propline-shared/current/runtime.json'))['user'])\"); "
            "I=$(docker inspect quantfut-worker-1 --format '{{.Config.Image}}'); "
            f"nice -n 10 docker run --rm -i --log-driver none --network none -v quantfut_artifacts:/a{modo} --user \"$U\" \"$I\" python -")


def programa(codigo: str, *args) -> bytes:
    return f"ARGS = __import__('json').loads({json.dumps(json.dumps(args))})\n{codigo}".encode()


def _bajar(codigo: bytes, ruta: Path) -> None:
    tmp = ruta.with_name(ruta.name + ".tmp")
    with tmp.open("wb") as f:
        subprocess.run([*SSH, orden()], input=codigo, stdout=f, check=True)
    os.replace(tmp, ruta)


def copiar(mes: str, raiz: Path) -> None:
    (raiz / mes).mkdir(parents=True, exist_ok=True)
    (raiz / ".gitignore").write_text("*\n", encoding="utf-8")
    _bajar(programa(INDICE), raiz / "index.sqlite")
    faltan = [x for x in "0123456789abcdef" if not (raiz / mes / f"objetos_{x}.tar").exists()]
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda x: _bajar(programa(EMPAQUETAR, mes, x), raiz / mes / f"objetos_{x}.tar"), faltan))


def esperados(raiz: Path, mes: str) -> set[str]:
    db = sqlite3.connect(f"{(raiz / 'index.sqlite').resolve().as_uri()}?mode=ro", uri=True)
    try:
        return {p for (p,) in db.execute("SELECT body_path FROM receipts WHERE body_path <> '' GROUP BY body_path "
                                         "HAVING substr(max(received_at), 1, 7) = ?", (mes,))}
    finally:
        db.close()


def revisar_tar(ruta: Path) -> tuple[list[str], list[str]]:
    import lzma
    buenos, malos = [], []
    with tarfile.open(ruta) as t:
        for m in t:
            crudo = t.extractfile(m).read()
            try:
                cuerpo = lzma.decompress(crudo) if m.name.endswith(".xz") else gzip.decompress(crudo)
                bien = bool(OBJETO.fullmatch(m.name)) and hashlib.sha256(cuerpo).hexdigest() == m.name[11:75]
            except (OSError, EOFError, lzma.LZMAError):
                bien = False
            (buenos if bien else malos).append(m.name)
    return buenos, malos


def verificar(mes: str, raiz: Path) -> set[str]:
    """Objetos comprobados del mes; falla si falta alguno o hay uno dañado."""
    buenos, malos = set(), []
    with ProcessPoolExecutor(6) as ex:
        for b, m in ex.map(revisar_tar, sorted((raiz / mes).glob("objetos_*.tar"))):
            buenos.update(b)
            malos += m
    faltan = esperados(raiz, mes) - buenos
    print(json.dumps({"mes": mes, "verificados": len(buenos), "faltan": len(faltan), "dañados": len(malos)},
                     ensure_ascii=False))
    if faltan or malos or not buenos:
        raise SystemExit("La copia NO está completa: vuelve a copiar y no quites nada del servidor.")
    return buenos


def cerrado(mes: str, ahora: datetime) -> bool:
    fin = (datetime.strptime(mes + "-01", "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=32)).replace(day=1)
    return ahora >= fin + timedelta(days=DIAS_CERRADO)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("accion", choices=("copiar", "verificar", "quitar"))
    p.add_argument("mes")
    p.add_argument("--confirmo", action="store_true", help="quitar: borra de verdad (no se puede deshacer)")
    a = p.parse_args()
    if not MES.fullmatch(a.mes):
        p.error("mes: AAAA-MM")
    if a.accion == "copiar":
        copiar(a.mes, DESTINO)
        return 0
    if a.accion == "quitar" and not cerrado(a.mes, datetime.now(timezone.utc)):
        p.error(f"{a.mes} aún no lleva {DIAS_CERRADO} días cerrado")
    buenos = verificar(a.mes, DESTINO)
    if a.accion == "quitar":
        subprocess.run([*SSH, orden(escribir=a.confirmo)], check=True,
                       input=programa(QUITAR, a.mes, a.confirmo, sorted(buenos)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
