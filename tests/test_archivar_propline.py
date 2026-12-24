"""Copia al PC de los meses cerrados de PropLine: qué se da por verificado y qué se permite quitar."""
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import tarfile

import pytest

spec = importlib.util.spec_from_file_location(
    "archivar_propline", Path(__file__).parents[1] / "scripts" / "archivar_propline.py")
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)


def _objeto(texto):
    sha = hashlib.sha256(texto).hexdigest()
    return f"objects/{sha[:2]}/{sha}.json.gz", gzip.compress(texto, mtime=0)


def _tar(ruta, objetos):
    with tarfile.open(ruta, "w") as t:
        for nombre, datos in objetos:
            m = tarfile.TarInfo(nombre)
            m.size = len(datos)
            t.addfile(m, io.BytesIO(datos))


def _indice(ruta, filas):
    db = sqlite3.connect(ruta)
    db.execute("CREATE TABLE requests (id INTEGER, path TEXT)")
    db.execute("CREATE TABLE receipts (request_id INTEGER, received_at TEXT, body_path TEXT)")
    for i, (path, cuando, cuerpo) in enumerate(filas):
        db.execute("INSERT INTO requests VALUES (?, ?)", (i, path))
        db.execute("INSERT INTO receipts VALUES (?, ?, ?)", (i, cuando, cuerpo))
    db.commit()
    db.close()


def test_un_objeto_danado_o_con_otro_nombre_no_se_da_por_bueno(tmp_path):
    bien, cortado, otro = _objeto(b"a"), _objeto(b"b"), _objeto(b"c")
    _tar(tmp_path / "x.tar", [bien, (cortado[0], cortado[1][:-6]), (otro[0], bien[1])])
    assert ap.revisar_tar(tmp_path / "x.tar") == ([bien[0]], [cortado[0], otro[0]])


def test_solo_cuentan_como_del_mes_los_de_ultimo_recibo_en_ese_mes(tmp_path):
    _indice(tmp_path / "index.sqlite", [("/v1/sports/soccer_epl/odds", "2026-11-02T00:00:00+00:00", "objects/a"),
                                        ("/v1/sports/soccer_epl/odds", "2026-11-03T00:00:00+00:00", "objects/b"),
                                        ("/v1/sports/soccer_epl/odds", "2026-12-01T00:00:00+00:00", "objects/b")])
    assert ap.esperados(tmp_path, "2026-11") == {"objects/a"}


def _quitar(tmp_path, filas, pedidos, confirmo):
    """Ejecuta el código del servidor contra una carpeta de prueba."""
    raiz = tmp_path / "propline_shared"
    raiz.mkdir()
    for _, _, p in filas:
        (raiz / p).write_bytes(b"x")
    _indice(raiz / "index.sqlite", filas)
    codigo = ap.programa(ap.QUITAR, "2026-11", confirmo, pedidos).decode()
    codigo = codigo.replace("/a/propline_shared/", raiz.as_posix() + "/")
    exec(compile(codigo, "servidor", "exec"), {})
    return {p.name for p in raiz.iterdir()} - {"index.sqlite"}


FILAS = [("/v1/sports/soccer_epl/odds", "2026-11-02T00:00:00+00:00", "futbol"),
         ("/v1/sports/soccer_epl/odds", "2026-11-02T00:00:00+00:00", "sin_verificar"),
         ("/v1/sports/soccer_epl/odds", "2026-12-02T00:00:00+00:00", "otro_mes"),
         ("/v1/sports/soccer_epl/events/9/odds/closing", "2026-11-02T00:00:00+00:00", "cierre"),
         ("/v1/sports/basketball_nba/odds", "2026-11-02T00:00:00+00:00", "nba"),
         ("/v1/sports/tennis/odds", "2026-11-02T00:00:00+00:00", "tenis")]


def test_quitar_solo_borra_cuotas_de_futbol_verificadas_del_mes(tmp_path, capsys):
    pedidos = ["futbol", "otro_mes", "cierre", "nba", "tenis"]
    assert _quitar(tmp_path, FILAS, pedidos, True) == {"sin_verificar", "otro_mes", "cierre", "nba", "tenis"}
    assert json.loads(capsys.readouterr().out)["objetos"] == 1


def test_sin_confirmar_no_borra(tmp_path):
    assert len(_quitar(tmp_path, FILAS, ["futbol"], False)) == len(FILAS)


@pytest.mark.parametrize("dia,ok", [(14, False), (15, True)])
def test_un_mes_recien_cerrado_no_se_quita(dia, ok):
    assert ap.cerrado("2026-11", datetime(2026, 12, dia, tzinfo=timezone.utc)) is ok


def test_docker_no_registra_el_contenido_en_disco():
    """24-dic: el registro json-file guardó 4 GB de la copia en el mismo disco que se quería liberar."""
    assert "--log-driver none" in ap.orden()
    assert "--log-driver none" in ap.orden(escribir=True)
