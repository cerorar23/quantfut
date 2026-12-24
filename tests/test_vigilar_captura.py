"""Aviso de captura de cuotas parada: motivo, repetición y recuperación."""
from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "vigilar_captura", Path(__file__).parents[1] / "scripts" / "vigilar_captura.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)
AHORA = datetime(2026, 12, 18, 12, 30, tzinfo=timezone.utc)


def _informe(horas, recibos, stop=None, failures=0):
    return {"finished_at": (AHORA - timedelta(hours=horas)).isoformat(), "receipts": recibos, "stop": stop,
            "failures": failures}


def test_captura_al_dia_aunque_haya_algun_fallo_suelto():
    s = vc.situacion([_informe(0.4, 120, failures=2)], AHORA)
    assert not s["parada"] and s["motivo"] is None


def test_disco_lleno_se_nombra():
    s = vc.situacion([_informe(6, 90)] + [_informe(h, 0, "archive_disk_reserve") for h in (5, 4, 3, 2, 1, 0.4)], AHORA)
    assert s["parada"] and "5 GiB" in s["motivo"] and "desde hace 6 h" in vc.texto(s)


def test_respuestas_todas_fallidas_y_recolector_que_no_corre():
    assert "7 peticiones fallidas" in vc.situacion([_informe(4, 50), _informe(0.4, 0, failures=7)], AHORA)["motivo"]
    assert "no termina ninguna pasada" in vc.situacion([_informe(5, 50)], AHORA)["motivo"]
    assert vc.situacion([], AHORA)["parada"]


def test_una_o_dos_pasadas_perdidas_no_avisan():
    assert not vc.situacion([_informe(2.4, 90), _informe(1.4, 0, "account_reserve")], AHORA)["parada"]


def test_lee_el_mes_anterior_el_dia_uno(tmp_path):
    (tmp_path / "2026-11.log").write_text(json.dumps(_informe(1, 10)) + "\n{roto \"stop\"\n", encoding="utf-8")
    (tmp_path / "2026-12.log").write_text('{"path": "/v1/x", "status": 200}\n', encoding="utf-8")
    assert len(vc.leer_registro(tmp_path, AHORA)) == 1


def test_avisa_una_vez_recuerda_y_avisa_al_recuperar(tmp_path):
    enviados, ruta = [], tmp_path / "e.json"
    mal = {"horas": 5.0, "motivo": "x", "parada": True}
    bien = {"horas": 0.4, "motivo": None, "parada": False}
    paso = lambda s, h: vc.revisar(s, ruta, enviados.append, 1e9 + h * 3600)["avisado"]
    assert [paso(bien, 0), paso(mal, 1), paso(mal, 2), paso(mal, 7), paso(bien, 8), paso(bien, 9)] == \
        [False, True, False, True, True, False]
    assert enviados[-1].startswith("✅")


def test_si_telegram_falla_se_reintenta(tmp_path):
    def roto(_):
        raise OSError
    mal = {"horas": 5.0, "motivo": "x", "parada": True}
    try:
        vc.revisar(mal, tmp_path / "e.json", roto, 1e9)
    except OSError:
        pass
    assert vc.revisar(mal, tmp_path / "e.json", lambda m: None, 1e9 + 60)["avisado"]
