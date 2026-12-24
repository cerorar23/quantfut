"""Aviso de disco del VPS: niveles, repetición y reintento."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "vigilar_disco", Path(__file__).parents[1] / "scripts" / "vigilar_disco.py")
vd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vd)
H = 3600


@pytest.fixture
def paso(tmp_path):
    enviados = []

    def _paso(gib, hora, mandar=enviados.append):
        return vd.revisar(int(gib * vd.GIB), 97 * vd.GIB, tmp_path / "e.json", mandar, 1e9 + hora * H)
    _paso.enviados = enviados
    return _paso


def test_con_espacio_no_avisa(paso):
    assert paso(19.4, 0) == {"nivel": "ok", "libre_gib": 19.4, "avisado": False}
    assert paso.enviados == []


def test_avisa_al_empeorar_recuerda_y_no_repite(paso):
    assert [paso(g, h)["avisado"] for g, h in
            [(14, 0), (13, 1), (12, 23), (12, 24), (7.9, 25), (7, 26), (7, 31)]] == [
                True, False, False, True, True, False, True]


def test_recuperacion_avisa_una_vez_y_el_umbral_tiene_margen(paso):
    paso(14.9, 0)
    assert paso(15.5, 1) == {"nivel": "aviso", "libre_gib": 15.5, "avisado": False}
    assert paso(17, 2)["avisado"] and "recuperado" in paso.enviados[-1]
    assert not paso(17, 3)["avisado"]


def test_dice_que_propline_esta_parado_por_debajo_de_5(paso):
    paso(5.5, 0)
    assert "PARADA" not in paso.enviados[-1]
    paso(3.7, 6)
    assert "PARADA" in paso.enviados[-1]


def test_si_telegram_falla_se_reintenta(paso):
    def falla(_):
        raise OSError("sin red")
    with pytest.raises(OSError):
        paso(4, 0, falla)
    assert paso(4, 1)["avisado"]


def test_estado_corrupto_no_impide_avisar(paso, tmp_path):
    (tmp_path / "e.json").write_text("{", encoding="utf-8")
    assert paso(4, 0)["avisado"]


def test_el_umbral_de_parada_es_el_del_recolector():
    fuente = (Path(__file__).parents[1] / "src/qf/ingest/propline_shared.py").read_text(encoding="utf-8")
    assert f"free < {vd.PARADA_GIB} * 1024**3" in fuente


def test_leer_env(tmp_path):
    f = tmp_path / ".env"
    f.write_text("# TG_BOT_TOKEN=viejo\nTG_BOT_TOKEN='a=b'\nTG_ALERT_CHAT=5\n", encoding="utf-8")
    assert vd.leer_env(f) == {"TG_BOT_TOKEN": "a=b", "TG_ALERT_CHAT": "5"}
