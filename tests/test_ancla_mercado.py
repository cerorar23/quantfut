"""Ancla de mercado: la ficha y el destacado salen de Pinnacle sin margen cuando el ajuste encaja; si no, del modelo."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from qf.api import mobile
from qf.api import partido_mercados as pm
from qf.model import mercados_derivados as md
from qf.model import pricing
from qf.publish import ancla_mercado as am

AHORA = datetime(2026, 12, 26, 9, tzinfo=timezone.utc)
KO = AHORA + timedelta(hours=6)
PIN = {'home': 1.45, 'draw': 4.6, 'away': 7.2}
ANCLA = {'lambda': 2.1, 'mu': .8, 'rho': -.05, 'linea': 2.5, 'residuo': .004, 'as_of': AHORA.isoformat(), 'casa': 'pinnacle',
         'p1x2': {'home': .68, 'draw': .19, 'away': .13}}
TOTALES = [{'bookmaker': 'pinnacle', 'selection': s, 'line': 2.5, 'price': p} for s, p in (('over', 1.75), ('under', 2.12))]


def _snap(horas=1.0, libros=None):
    return SimpleNamespace(as_of=AHORA - timedelta(hours=horas), books=libros or {'pinnacle': dict(PIN)})


def _fuentes(monkeypatch, snaps, totales=TOTALES):
    monkeypatch.setattr(am.apd, '_capturas', lambda mid, now: snaps)
    monkeypatch.setattr(am.apd, '_totales', lambda mid, as_of: totales)


def test_reproduce_el_1x2_de_pinnacle_sin_exigir_otra_casa(monkeypatch):
    _fuentes(monkeypatch, [_snap()])
    a = am.calcular('m', KO, -.05, AHORA)
    assert a['p1x2']['home'] == pytest.approx(.66, abs=.02) and sum(a['p1x2'].values()) == pytest.approx(1, abs=1e-3)
    assert a['lambda'] > a['mu'] and a['residuo'] <= am.MAX_RESIDUO and a['casa'] == 'pinnacle'


@pytest.mark.parametrize('snaps,totales', [
    ([], TOTALES),                                                     # sin cuotas
    ([_snap(7)], TOTALES),                                             # caducada
    ([_snap(libros={'bet365': dict(PIN)})], TOTALES),                  # sin Pinnacle
    ([_snap(libros={'pinnacle': {'home': 1.5, 'draw': 4.}})], TOTALES),  # 1X2 incompleto
    ([_snap()], []),                                                   # sin línea de goles
])
def test_sin_cuota_valida_no_hay_ancla(monkeypatch, snaps, totales):
    _fuentes(monkeypatch, snaps, totales)
    assert am.calcular('m', KO, -.05, AHORA) is None


def test_un_ajuste_que_no_encaja_no_se_usa(monkeypatch):
    absurda = [{'bookmaker': 'pinnacle', 'selection': s, 'line': 2.5, 'price': p} for s, p in (('over', 6.), ('under', 1.12))]
    _fuentes(monkeypatch, [_snap()], absurda)
    assert am.calcular('m', KO, -.05, AHORA) is None


def test_no_calcula_despues_del_inicio_ni_apagada(monkeypatch):
    _fuentes(monkeypatch, [_snap()])
    assert am.calcular('m', AHORA, -.05, AHORA) is None
    monkeypatch.setattr(am, 'settings', SimpleNamespace(ficha_ancla_mercado=False))
    assert am.calcular('m', KO, -.05, AHORA) is None and am.leer(ANCLA) is None


@pytest.mark.parametrize('mala', [None, {}, 'x', {**ANCLA, 'lambda': 0}, {**ANCLA, 'mu': float('nan')}, {**ANCLA, 'mu': 'x'}])
def test_leer_descarta_un_ancla_invalida(mala):
    assert am.leer(mala) is None


def test_la_ficha_usa_el_ancla_y_si_no_el_modelo(monkeypatch):
    fila = {'home_lambda': 1.5, 'away_lambda': 1.1, 'rho': -.06, 'conocido': 'true', 'ancla': ANCLA}
    monkeypatch.setattr(pm, 'query_one', lambda sql, p: fila if 'FROM predictions' in sql else None)
    lam = pm.lambdas_goles('m')
    assert lam == (2.1, .8, -.05) and lam.fuente == 'mercado'
    fila['conocido'] = 'false'
    assert pm.lambdas_goles('m') == (2.1, .8, -.05)                     # el mercado sí conoce al equipo
    fila.update(ancla=None, conocido='true')
    lam = pm.lambdas_goles('m')
    assert lam == (1.5, 1.1, -.06) and lam.fuente == 'modelo'


def test_el_1x2_publico_solo_usa_el_ancla_si_el_titular_lo_enciende(monkeypatch):
    fila = {'probabilities': {'home': .5, 'draw': .3, 'away': .2}, 'conocido': 'true', 'ancla': ANCLA}
    assert mobile.uno_x_dos(fila) == (fila['probabilities'], True)
    monkeypatch.setattr(mobile, 'settings', SimpleNamespace(ficha_ancla_cabecera=True))
    assert mobile.uno_x_dos(fila) == (ANCLA['p1x2'], False)


def test_el_ancla_no_sale_en_la_ruta_publica_del_partido_ni_en_el_lote(monkeypatch):
    from qf.api import main
    from qf.publish import hashchain
    pred = {'markets': {'1x2': {}, 'totals': {}}, 'data_completeness': {'home_history': 3, 'ancla_mercado': ANCLA}}
    monkeypatch.setattr(main, 'query_one', lambda sql, p: {'match_id': 'm'} if 'FROM matches' in sql
                        else pred if 'FROM predictions' in sql else None)
    ruta = next(r for r in main.app.routes if getattr(r, 'path', '') == '/matches/{match_id}')
    assert ruta.endpoint('m')['prediction']['data_completeness'] == {'home_history': 3}
    vistas = []
    monkeypatch.setattr(hashchain, 'query', lambda sql, *a: vistas.append(sql) or [])
    hashchain._collect_partido('m')
    assert vistas and not any('ancla_mercado' in s for s in vistas)


def _construir(monkeypatch, fuente, web=True, cuotas=None, plus=True):
    monkeypatch.setattr(pm, 'query_one', lambda *a, **k: None)
    monkeypatch.setattr(pm, 'lambdas_goles', lambda mid: pm.Lambdas((1.6, 1.2, -.05), fuente))
    monkeypatch.setattr(pm, 'lambdas_estadisticas', lambda mid: (None, None))
    monkeypatch.setattr(pm, 'datos_partido', lambda mid: None)
    monkeypatch.setattr(pm, 'cuotas_casas', lambda mid: cuotas or {})
    return pm.construir('m', 'Local', 'Visita', {}, plus, web=web)


def test_los_derivados_solo_salen_en_la_web_y_con_ancla(monkeypatch):
    nuevos = lambda r: {f['id'] for f in r['filas'] if f['market'] in md.MERCADOS}
    con = _construir(monkeypatch, 'mercado')
    assert nuevos(con) and con['fuente'] == 'mercado'
    assert not nuevos(_construir(monkeypatch, 'modelo')) and not nuevos(_construir(monkeypatch, 'mercado', web=False))
    assert len({f['id'] for f in con['filas']}) == len(con['filas'])


def test_un_derivado_sin_cuota_no_es_destacado_ni_gratis(monkeypatch):
    r = _construir(monkeypatch, 'mercado', plus=False)
    assert r['destacado']['market'] not in md.MERCADOS
    assert all(f['market'] not in md.MERCADOS for f in r['filas'] if not f['locked'])


def test_derivados_dentro_del_tramo_validado_y_coherentes_con_la_matriz():
    m = pricing.score_matrix(1.6, 1.2, -.05)
    filas = {(o.market, o.selection, o.line): p for o, p in md.opciones(1.6, 1.2, -.05)}
    assert all(md.PROB_MIN <= p <= md.PROB_MAX for p in filas.values())
    assert filas[('multigoles', '1-4', None)] == pytest.approx(sum(m[i, j] for i in range(13) for j in range(13) if 1 <= i + j <= 4))
    assert len({(o.market, o.selection, o.line) for o in md.CATALOGO}) == len(md.CATALOGO)


@pytest.mark.parametrize('market,sel,line,marcador,descanso,esperado', [
    ('multigoles', '1-3', None, (2, 1), None, 'win'), ('multigoles', '1-3', None, (2, 2), None, 'loss'),
    ('multigoles_home', '1-3', None, (0, 2), None, 'loss'), ('multigoles_away', '1-3', None, (0, 2), None, 'win'),
    ('dc_totals', '1X_over', 1.5, (1, 1), None, 'win'), ('dc_totals', '1X_over', 1.5, (1, 0), None, 'loss'),
    ('dc_totals', '12_over', 1.5, (1, 1), None, 'loss'), ('dc_totals', 'X2_under', 4.5, (2, 3), None, 'loss'),
    ('h2h_totals', 'home_over', 1.5, (2, 0), None, 'win'), ('h2h_totals', 'home_over', 1.5, (1, 2), None, 'loss'),
    ('goals_2h', 'over', .5, (2, 0), (2, 0), 'loss'), ('goals_2h', 'over', .5, (2, 0), (1, 0), 'win'),
    ('goals_2h', 'over', .5, (2, 0), None, None), ('home_2h', 'yes', None, (1, 1), (0, 1), 'win'),
    ('away_2h', 'yes', None, (1, 1), (0, 1), 'loss'), ('goal_both_halves', 'yes', None, (1, 1), (0, 1), 'win'),
    ('goal_both_halves', 'yes', None, (1, 1), (1, 1), 'loss'),
])
def test_liquidacion(market, sel, line, marcador, descanso, esperado):
    partido = {'home_goals': marcador[0], 'away_goals': marcador[1]}
    if descanso:
        partido.update(home_goals_ht=descanso[0], away_goals_ht=descanso[1])
    assert pm.resultado_fila({'market': market, 'selection': sel, 'line': line}, partido) == esperado
