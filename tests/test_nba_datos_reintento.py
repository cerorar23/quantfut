"""Sin copia en caché, un corte suelto de `nba-api` no debe tumbar la cartelera (Sentry QUANTFUT-API-1H)."""
from datetime import date

import pytest

from qf.api import nba_datos

DIA = date(2026, 12, 17)


def _fuente(monkeypatch, fallos):
    llamadas = []

    def pedir(ruta, params=None):
        llamadas.append(ruta)
        if len(llamadas) <= fallos:
            raise nba_datos.NbaNoDisponible("timed out")
        return {"partidos": [{"id": 1}]}

    nba_datos.vaciar_cache()
    monkeypatch.setattr(nba_datos, "_pedir", pedir)
    return llamadas


def test_un_corte_suelto_se_reintenta(monkeypatch):
    llamadas = _fuente(monkeypatch, fallos=1)
    assert nba_datos.cartelera(DIA, DIA) == [{"id": 1}]
    assert len(llamadas) == 2


def test_dos_cortes_seguidos_siguen_siendo_no_disponible(monkeypatch):
    llamadas = _fuente(monkeypatch, fallos=2)
    with pytest.raises(nba_datos.NbaNoDisponible):
        nba_datos.cartelera(DIA, DIA)
    assert len(llamadas) == 2
