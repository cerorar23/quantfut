"""Córners y tarjetas de la ficha: media esperada desde Pinnacle, desde otra casa si falta y desde el modelo al final."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from qf.api import partido_mercados as pm
from qf.model import estadisticas_mercado as em
from qf.publish import ancla_mercado as am

AHORA = datetime(2026, 12, 26, 9, tzinfo=timezone.utc)
KO = AHORA + timedelta(hours=6)


def _q(casa, linea, mas, menos, mercado='corners'):
    return [{'bookmaker': casa, 'market': mercado, 'selection': s, 'line': linea, 'price': p, 'provider_updated_at': AHORA}
            for s, p in (('over', mas), ('under', menos)) if p]


def _cuotas(monkeypatch, *grupos):
    from qf.publish import escalera_datos
    monkeypatch.setattr(escalera_datos, '_cuotas_mercados', lambda mid, now: [f for g in grupos for f in g])


@pytest.mark.parametrize('mercado,media,linea', [('corners', 10.2, 9.5), ('corners', 10.2, 10.0), ('cards', 4.3, 4.5), ('cards', 4.3, 4.0)])
def test_la_media_se_recupera_de_su_propia_linea(mercado, media, linea):
    p = em.prob_mas_sin_devolucion(media, em.PARAMETROS[mercado]['phi'], linea)
    assert em.media_de_linea(mercado, p, linea) == pytest.approx(media, abs=1e-4)


def test_en_linea_media_coincide_con_el_total_del_modelo():
    assert em.prob_mas_sin_devolucion(10., 1.175, 9.5) == pytest.approx(em.prob_total(10., 1.175, 9.5)['over'])


def test_manda_pinnacle_y_en_su_linea_mas_equilibrada(monkeypatch):
    _cuotas(monkeypatch, _q('pinnacle', 9.5, 1.9, 1.9), _q('pinnacle', 12.5, 5., 1.15), _q('bovada', 9.5, 1.3, 3.4))
    a = am.calcular_conteos('m', KO, AHORA)
    assert a['corners']['casa'] == 'pinnacle' and a['corners']['linea'] == 9.5 and 'cards' not in a
    assert em.prob_total(a['corners']['media'], em.PARAMETROS['corners']['phi'], 9.5)['over'] == pytest.approx(.5, abs=1e-3)
    assert json.loads(json.dumps(a)) == a


def test_sin_pinnacle_vale_otra_casa_de_la_lista(monkeypatch):
    _cuotas(monkeypatch, _q('pinnacle', 4.5, 1.9, None, 'cards'), _q('bovada', 4.5, 1.8, 1.95, 'cards'), _q('desconocida', 4.5, 9., 1.01, 'cards'))
    assert am.calcular_conteos('m', KO, AHORA)['cards']['casa'] == 'bovada'


@pytest.mark.parametrize('grupos', [[], [_q('pinnacle', 9.5, 1.9, None)], [_q('desconocida', 9.5, 1.9, 1.9)], [_q('pinnacle', 9.75, 1.9, 1.9)],
                                    [_q('pinnacle', 9.5, 3., 3.)], [_q('pinnacle', 9.5, 1.2, 1.2)]])
def test_sin_par_valido_no_hay_media(monkeypatch, grupos):
    _cuotas(monkeypatch, *grupos)
    assert am.calcular_conteos('m', KO, AHORA) is None


def test_ni_despues_del_inicio_ni_apagado(monkeypatch):
    _cuotas(monkeypatch, _q('pinnacle', 9.5, 1.9, 1.9))
    assert am.calcular_conteos('m', AHORA, AHORA) is None
    a = am.calcular_conteos('m', KO, AHORA)
    monkeypatch.setattr(am, 'settings', SimpleNamespace(ficha_ancla_conteos=False))
    assert am.calcular_conteos('m', KO, AHORA) is None and am.leer_conteos(a) == {}


@pytest.mark.parametrize('mala', [None, 'x', {'corners': None}, {'corners': {'media': 'x'}}, {'corners': {'media': float('nan')}},
                                  {'corners': {'media': 0}}, {'corners': {'media': 99}}, {'otro': {'media': 5}}])
def test_leer_descarta_lo_invalido(mala):
    assert am.leer_conteos(mala) == {}


def test_la_ficha_usa_el_mercado_y_el_modelo_de_respaldo():
    phi = em.PARAMETROS['corners']['phi']
    filas = pm.filas_estadisticas((5., 3.8), (2.4, 2.), {'corners': 10.6})
    por = {(f['market'], f['selection'], f['line']): f for f in filas}
    assert set(por) == {(mk, lado, ln) for mk in ('corners', 'cards') for lado, ln in em.LINEAS_HABILITADAS[mk]}
    assert por['corners', 'under', 10.5]['prob'] == pytest.approx(em.prob_total(10.6, phi, 10.5)['under'], abs=1e-3)
    assert por['cards', 'under', 4.5]['prob'] == pytest.approx(em.prob('cards', (2.4, 2.), 'under', 4.5), abs=1e-3)
    assert por['corners', 'under', 9.5]['prob'] < por['corners', 'under', 10.5]['prob'] < por['corners', 'under', 11.5]['prob']
    assert '10,6' in por['corners', 'under', 10.5]['nota']


def test_el_mercado_cubre_un_partido_sin_modelo():
    assert {f['market'] for f in pm.filas_estadisticas(None, None, {'cards': 4.2})} == {'cards'}


def test_la_ficha_lee_la_media_guardada(monkeypatch):
    vistas = []
    monkeypatch.setattr(pm, 'query_one', lambda sql, p: vistas.append(sql) or {'conteos': {'corners': {'media': 10.1}}})
    assert pm.medias_mercado('m') == {'corners': 10.1} and 'ancla_conteos' in vistas[0]
    monkeypatch.setattr(pm, 'query_one', lambda sql, p: None)
    assert pm.medias_mercado('m') == {}


def test_la_media_no_sale_en_la_ruta_publica(monkeypatch):
    from qf.api import main
    pred = {'markets': {'1x2': {}, 'totals': {}}, 'data_completeness': {'home_history': 3, 'ancla_conteos': {'corners': {'media': 10.}}}}
    monkeypatch.setattr(main, 'query_one', lambda sql, p: {'match_id': 'm'} if 'FROM matches' in sql
                        else pred if 'FROM predictions' in sql else None)
    ruta = next(r for r in main.app.routes if getattr(r, 'path', '') == '/matches/{match_id}')
    assert ruta.endpoint('m')['prediction']['data_completeness'] == {'home_history': 3}
