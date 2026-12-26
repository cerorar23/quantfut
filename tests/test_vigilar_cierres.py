"""Aviso de pronósticos de NBA y tenis sin resultado: cuándo salta y cuándo calla."""
import importlib.util
from pathlib import Path

from qf.ingest import health

spec = importlib.util.spec_from_file_location(
    "vigilar_cierres", Path(__file__).parents[1] / "scripts" / "vigilar_cierres.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)
NBA = {"sellados": 80, "sin_marcador": 0, "sin_caja": 0, "ejemplos": None}
TENIS = {"sellados": 45, "sin_resultado": 15, "ultima_carga": "2026-12-21T10:00:16+00:00"}


def test_al_dia_no_avisa():
    datos, fallos = vc.revisar(lambda c, _: NBA if c == "nba-db" else TENIS)
    assert fallos == [] and datos == {"nba": NBA, "tenis": TENIS}


def test_nba_nombra_lo_que_falta():
    f = vc.fallo_nba({**NBA, "sin_marcador": 1, "sin_caja": 2, "ejemplos": [7, 8, 9]})
    assert "1 sin marcador final y 2 sin la caja" in f and "7, 8, 9" in f


def test_tenis_tolera_las_rondas_previas_pero_no_una_carga_parada():
    assert vc.fallo_tenis(TENIS) is None                                # 33 %: la peor semana medida
    assert "40 de 45" in vc.fallo_tenis({**TENIS, "sin_resultado": 40})
    assert "2026-12-21" in vc.fallo_tenis({**TENIS, "sin_resultado": 40})
    assert "ninguna" in vc.fallo_tenis({**TENIS, "sin_resultado": 40, "ultima_carga": None})


def test_tenis_fuera_de_temporada_no_avisa():
    assert vc.fallo_tenis({"sellados": 0, "sin_resultado": 0, "ultima_carga": None}) is None
    assert vc.fallo_tenis({**TENIS, "sellados": 9, "sin_resultado": 9}) is None


def test_una_base_caida_avisa_y_no_tapa_la_otra():
    def leer(contenedor, _):
        if contenedor == "nba-db":
            raise RuntimeError("caída")
        return {**TENIS, "sin_resultado": 45}
    fallos = vc.revisar(leer)[1]
    assert len(fallos) == 2 and "no se pudo comprobar" in fallos[0] and "45 de 45" in fallos[1]


def test_el_chequeo_diario_incluye_las_tarjetas(monkeypatch):
    assert "tarjetas_seg_results" in health.SQL_ABIERTOS
    monkeypatch.setattr(health, "query", lambda *a: [{"modulo": "tarjetas", "n": 3}, {"modulo": "sombra", "n": 0}])
    assert health.check_open_settlements() == (False, "Sin cerrar fuera de plazo: tarjetas 3")
