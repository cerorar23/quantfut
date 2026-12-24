"""El consenso del lote diario no usa cuotas caducadas (captura parada del 18 al 24-dic-2026)."""
import pytest

from qf.config import settings
from qf.ingest import health
from qf.publish import daily


@pytest.mark.parametrize("funcion", ["_consensus", "_consensus_totals"])
def test_el_consenso_limita_la_antiguedad_de_la_cuota(monkeypatch, funcion):
    vistas = []
    monkeypatch.setattr(daily, "query", lambda sql, p=None: vistas.append((sql, p)) or [])
    getattr(daily, funcion)("m1")
    (sql, p), = vistas
    assert "captured_at > now() - make_interval(secs => %s)" in sql
    assert p == ("m1", settings.consensus_max_age_hours * 3600)


@pytest.mark.parametrize("horas,ok", [(5.0, True), (30.0, True), (72.0, False), (None, False)])
def test_salud_ve_que_fotmob_no_enlaza_partidos(monkeypatch, horas, ok):
    monkeypatch.setattr(health, "query", lambda sql, p=None: [{"h": horas}])
    assert health.check_fotmob_references()[0] is ok
