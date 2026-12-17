"""Recompresión del archivo de PropLine: gzip -> xz sin cambiar ruta, hash ni contenido."""
import gzip
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path

import pytest

from qf.ingest import propline_shared as ps

RAIZ = Path(__file__).resolve().parents[1]
CUERPO = json.dumps([{"id": i, "home": "Equipo %d" % (i % 7), "price": -110} for i in range(400)]).encode()


def _script():
    spec = importlib.util.spec_from_file_location("recomprimir_propline", RAIZ / "scripts" / "recomprimir_propline.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _recibo(tmp_path, cuerpo=CUERPO):
    sha, rel = ps.put_object(tmp_path, cuerpo)
    return {"sha256": sha, "body_path": rel}


def test_sin_aplicar_no_toca_nada(tmp_path):
    r = _recibo(tmp_path)
    antes = (tmp_path / r["body_path"]).read_bytes()
    out = _script().recomprimir(tmp_path)
    assert (tmp_path / r["body_path"]).read_bytes() == antes
    assert out["candidatos"] == 1 and out["bytes_despues"] < out["bytes_antes"]


def test_aplicar_conserva_ruta_contenido_y_fecha(tmp_path):
    r = _recibo(tmp_path)
    path = tmp_path / r["body_path"]
    os.utime(path, (1_700_000_000, 1_700_000_000))
    out = _script().recomprimir(tmp_path, aplicar=True)
    assert lzma.decompress(path.read_bytes()) == CUERPO
    assert path.stat().st_mtime == 1_700_000_000
    assert out["reescritos"] == 1 and out["errores"] == 0
    assert ps.load_object(tmp_path, r) == json.loads(CUERPO)
    assert list(path.parent.iterdir()) == [path]
    assert _script().recomprimir(tmp_path, aplicar=True)["reescritos"] == 0


def test_objeto_corrupto_se_deja_como_esta(tmp_path):
    r = _recibo(tmp_path)
    path = tmp_path / r["body_path"]
    path.write_bytes(gzip.compress(b"otra cosa", mtime=0))
    out = _script().recomprimir(tmp_path, aplicar=True)
    assert out["errores"] == 1 and gzip.decompress(path.read_bytes()) == b"otra cosa"


def test_guardar_de_nuevo_un_cuerpo_ya_recomprimido(tmp_path):
    r = _recibo(tmp_path)
    _script().recomprimir(tmp_path, aplicar=True)
    assert ps.put_object(tmp_path, CUERPO) == (r["sha256"], r["body_path"])


def test_xz_truncado_es_value_error(tmp_path):
    r = _recibo(tmp_path)
    _script().recomprimir(tmp_path, aplicar=True)
    path = tmp_path / r["body_path"]
    path.write_bytes(path.read_bytes()[:20])
    with pytest.raises(ValueError):
        ps.load_object(tmp_path, r)
