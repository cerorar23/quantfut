"""Destacado sellado de las ligas sin modelo propio (db/124): se elige con las cuotas, antes de sellar el lote del día."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

from qf.api import partido_mercados as pm
from qf.config import settings
from qf.publish import alta_prob_datos as apd
from qf.publish import ancla_mercado, daily, hashchain
from qf.publish import destacado_web as dw

T = datetime(2026, 12, 29, 15, tzinfo=timezone.utc)
AHORA = T - timedelta(hours=6)
ANCLA = {'lambda': 1.4, 'mu': 1.1, 'rho': -.03, 'p1x2': {'home': .43, 'draw': .28, 'away': .29}}
FILA = {'id': 'totals:under:3.5', 'prob': .79, 'cuota': 1.26}


def _preparar(monkeypatch, partidos, ancla=ANCLA, sellado=False, congelado=None):
    guardado = []
    monkeypatch.setattr(dw, 'settings', replace(settings, destacado_sin_modelo_enabled=True))
    monkeypatch.setattr(apd, '_lote_sellado', lambda dia: sellado)
    monkeypatch.setattr(apd, '_rho_activo', lambda: -.03)
    monkeypatch.setattr(dw, '_partidos_sin_modelo', lambda ahora: partidos)
    monkeypatch.setattr(ancla_mercado, 'calcular', lambda *a: ancla)
    monkeypatch.setattr(ancla_mercado, 'calcular_conteos', lambda *a: None)
    monkeypatch.setattr(dw, 'congelar', congelado or (lambda *a, **k: {'version': 1, 'fila': FILA}))
    monkeypatch.setattr(dw, 'execute', lambda sql, args: guardado.append(args) or 1)
    return guardado


def _p(mid='m1'):
    return {'match_id': mid, 'league_id': 'gb.championship', 'kickoff_utc': T, 'home_team': 'A', 'away_team': 'B'}


def test_guarda_el_destacado_de_una_liga_sin_modelo_con_las_cuotas(monkeypatch):
    guardado = _preparar(monkeypatch, [_p()])
    out = dw.elegir_sin_modelo(AHORA)
    assert out['guardados'] == 1 and out['con_destacado'] == 1 and guardado[0][0] == 'm1'


def test_sin_cuotas_validas_no_se_guarda_nada(monkeypatch):
    guardado = _preparar(monkeypatch, [_p()], ancla=None)
    out = dw.elegir_sin_modelo(AHORA)
    assert guardado == [] and out['sin_precio'] == 1


def test_con_el_lote_del_dia_ya_sellado_no_se_elige(monkeypatch):
    guardado = _preparar(monkeypatch, [_p()], sellado=True)
    assert dw.elegir_sin_modelo(AHORA)['guardados'] == 0 and guardado == []


def test_un_partido_que_falla_no_detiene_a_los_demas(monkeypatch):
    def congelar(p, *a, **k):
        if p['match_id'] == 'malo':
            raise RuntimeError('sin datos')
        return {'version': 1, 'fila': FILA}
    guardado = _preparar(monkeypatch, [_p('malo'), _p('bueno')], congelado=congelar)
    out = dw.elegir_sin_modelo(AHORA)
    assert [g[0] for g in guardado] == ['bueno'] and out['fallos'] == ['malo']


def test_si_ya_empezo_no_se_guarda(monkeypatch):
    guardado = _preparar(monkeypatch, [_p()], congelado=lambda *a, **k: None)
    assert dw.elegir_sin_modelo(T)['guardados'] == 0 and guardado == []


def test_apagado_por_configuracion(monkeypatch):
    guardado = _preparar(monkeypatch, [_p()])
    monkeypatch.setattr(dw, 'settings', replace(settings, destacado_sin_modelo_enabled=False))
    assert dw.elegir_sin_modelo(AHORA)['estado'] == 'desactivado' and guardado == []


# --- lote ---------------------------------------------------------------------------------------

def _collect(monkeypatch, filas):
    visto = []
    monkeypatch.setattr(hashchain, 'query', lambda sql, params=(): visto.append(sql) or (filas if 'destacado_mercado' in sql else []))
    return hashchain._collect(date(2026, 12, 29)), next(s for s in visto if 'destacado_mercado' in s)


def test_el_lote_lleva_el_destacado_y_nunca_el_precio_justo_de_pinnacle(monkeypatch):
    p, sql = _collect(monkeypatch, [{'match_id': 'm1', 'web_destacado': {'fila': FILA}}])
    assert p['destacados_mercado'][0]['match_id'] == 'm1'
    assert 'ancla' not in sql


def test_un_lote_sin_estos_destacados_conserva_sus_claves(monkeypatch):
    p, _ = _collect(monkeypatch, [])
    assert not any('destacado' in k for k in p)         # regenerar un lote antiguo da el mismo hash


def test_el_json_no_se_revela_antes_de_que_acaben_sus_partidos():
    assert hashchain._ids_de_partidos({'destacados_mercado': [{'match_id': 'm9'}]}) == ['m9']


def test_se_sella_un_dia_que_solo_trae_destacados_sin_modelo(monkeypatch, tmp_path):
    monkeypatch.setattr(hashchain, 'settings', replace(settings, chain_dir=str(tmp_path)))
    monkeypatch.setattr(hashchain, 'query_one', lambda *a: None)
    monkeypatch.setattr(hashchain, 'execute', lambda *a: 1)
    vacio = {'n_predictions': 0, 'n_picks': 0}
    monkeypatch.setattr(hashchain, '_collect', lambda d: vacio)
    assert hashchain.seal(date(2026, 12, 29), git_push=False) == {}
    monkeypatch.setattr(hashchain, '_collect', lambda d: {**vacio, 'destacados_mercado': [{'match_id': 'm1'}]})
    assert hashchain.seal(date(2026, 12, 29), git_push=False)['chain_sha256']


# --- orden del job diario -----------------------------------------------------------------------

def _job(monkeypatch, preds, guardados=1):
    orden = []
    monkeypatch.setattr(daily, 'generate_predictions', lambda: preds)
    monkeypatch.setattr(daily, '_sharp_only_upcoming', lambda hasta=None: [])
    for paso in ('_alta', '_alta_ext', '_tarjetas_seg', '_escalera', '_parley'):
        monkeypatch.setattr(daily, paso, lambda: {})
    monkeypatch.setattr(daily, '_destacados_sin_modelo', lambda: orden.append('destacado') or {'guardados': guardados})
    monkeypatch.setattr(daily, 'seal', lambda: orden.append('seal') or {'chain_sha256': 'ab' * 32})
    monkeypatch.setattr(daily.tg, 'alert', lambda m: None)
    daily.run()
    return orden


def test_se_elige_antes_de_sellar(monkeypatch):
    assert _job(monkeypatch, [{'match_id': 'm', 'confidence_tier': 'high', 'teams': ('A', 'B')}]) == ['destacado', 'seal']


def test_un_dia_sin_predicciones_sella_si_hay_destacados(monkeypatch):
    assert _job(monkeypatch, []) == ['destacado', 'seal']
    assert _job(monkeypatch, [], guardados=0) == ['destacado']


def test_un_fallo_no_rompe_el_job_y_avisa(monkeypatch):
    alertas = []
    monkeypatch.setattr(dw, 'elegir_sin_modelo', lambda: 1 / 0)
    monkeypatch.setattr(daily.tg, 'alert', alertas.append)
    assert daily._destacados_sin_modelo()['guardados'] == 0 and 'destacado' in alertas[0].lower()


# --- lectura ------------------------------------------------------------------------------------

def test_la_ficha_sin_prediccion_usa_las_cuotas_guardadas_con_el_destacado(monkeypatch):
    monkeypatch.setattr(pm, 'query_one', lambda sql, args: {'ancla': ANCLA} if 'destacado_mercado' in sql else None)
    lam = pm.lambdas_goles('m1')
    assert tuple(lam) == (1.4, 1.1, -.03) and lam.fuente == 'mercado'
