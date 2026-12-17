#!/usr/bin/env python3
"""Recomprime de gzip a xz los objetos del archivo compartido de PropLine, sin pérdida.

Cambia solo el contenido del fichero: la ruta (conserva el nombre `.json.gz`), el hash del cuerpo y la fecha son los
mismos, así que el índice SQLite no se toca. Antes de aplicar, todos los lectores deben aceptar xz
(ver docs/propline_recompresion.md). Sin `--aplicar` solo mide. Solo usa la biblioteca estándar.
"""
import argparse
import gzip
import hashlib
import json
import lzma
import os
import tempfile
import time
from pathlib import Path

GZIP = b"\x1f\x8b"


def recomprimir(raiz, *, aplicar=False, limite=None, dias_minimos=0.0, preset=3):
    out = {"candidatos": 0, "reescritos": 0, "errores": 0, "bytes_antes": 0, "bytes_despues": 0, "segundos": 0.0}
    inicio = time.monotonic()
    corte = time.time() - dias_minimos * 86400
    for path in Path(raiz, "objects").glob("*/*.json.gz"):
        if limite is not None and out["candidatos"] >= limite:
            break
        st = path.stat()
        if st.st_mtime > corte:
            continue
        data = path.read_bytes()
        if not data.startswith(GZIP):
            continue
        out["candidatos"] += 1
        try:
            cuerpo = gzip.decompress(data)
            if hashlib.sha256(cuerpo).hexdigest() != path.name.split(".")[0]:
                raise ValueError("el hash no coincide con el nombre")
            nuevo = lzma.compress(cuerpo, preset=preset)
            if len(nuevo) >= len(data):
                nuevo = data
            elif aplicar:
                _reemplazar(path, nuevo, cuerpo, st)
                out["reescritos"] += 1
        except (OSError, EOFError, ValueError, lzma.LZMAError) as e:
            out["errores"] += 1
            print("error", path, e)
            continue
        out["bytes_antes"] += len(data)
        out["bytes_despues"] += len(nuevo)
    out["segundos"] = round(time.monotonic() - inicio, 1)
    return out


def _reemplazar(path, nuevo, cuerpo, st):
    """Escribe al lado, relee, comprueba y sustituye de forma atómica."""
    fd, temporal = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    temporal = Path(temporal)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(nuevo)
            f.flush()
            os.fsync(f.fileno())
        if lzma.decompress(temporal.read_bytes()) != cuerpo:
            raise ValueError("la relectura no coincide")
        os.chmod(temporal, st.st_mode & 0o777)
        if hasattr(os, "chown"):
            os.chown(temporal, st.st_uid, st.st_gid)
        os.utime(temporal, ns=(st.st_atime_ns, st.st_mtime_ns))
        os.replace(temporal, path)
    finally:
        temporal.unlink(missing_ok=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("raiz")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--limite", type=int)
    ap.add_argument("--dias-minimos", type=float, default=0.0)
    ap.add_argument("--preset", type=int, default=3, choices=range(10))
    a = ap.parse_args()
    print(json.dumps(recomprimir(a.raiz, aplicar=a.aplicar, limite=a.limite, dias_minimos=a.dias_minimos,
                                 preset=a.preset)))
