"""Historial de 30 días de fútbol y tenis: los totales cuentan todo y las filas salen de sellos previos."""
import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from qf.api import historial_mercados as hm, mobile, partido_mercados, tenis_publico as tp, web

UTC = timezone.utc


def fila(i, market, outcome, dias=1):
    return {'match_id': f'm{i:03}', 'kickoff_utc': datetime.now(UTC) - timedelta(days=dias, minutes=i), 'market': market, 'outcome': outcome,
            'local': 'A', 'visitante': 'B', 'prob': .8, 'selection': 'over', 'line': 1.5, 'texto': 't', 'privado': 'NO'}


@pytest.fixture
def futbol(monkeypatch):
    alta = [fila(i, 'totals', 'win' if i % 4 else 'loss') for i in range(100)] + [fila(200, 'corners_away', 'win'), fila(201, 'btts', 'loss')]
    destacados = [fila(300, 'cards', 'win'), fila(301, 'ht_goal', 'loss'), fila(302, 'cards', 'win', dias=90)]
    pedido = {}
    monkeypatch.setattr(mobile, 'features', lambda: {'alta_probabilidad': {'enabled': True}})
    monkeypatch.setattr(mobile, 'alta_resueltas', lambda desde: pedido.update(desde=desde) or alta)
    monkeypatch.setattr(partido_mercados, 'destacados_resueltos', lambda desde: destacados)
    hm._cache.clear()
    yield pedido
    hm._cache.clear()


def test_los_totales_no_dependen_de_cuantas_filas_se_pidan(futbol):
    d = hm.futbol(10)
    cuenta = {f['id']: (f['ganados'], f['resueltos']) for f in d['familias']}
    assert cuenta == {'goals': (75, 100), 'corners_team': (1, 1), 'btts': (0, 1), 'cards': (1, 1), 'otros': (0, 1)}
    assert d['total'] == {'ganados': 77, 'resueltos': 104}
    assert sum(i['familia'] == 'goals' for i in d['items']) == 10 and len(hm.futbol(0)['items']) == 104
    assert timedelta(days=29) < datetime.now(UTC) - futbol['desde'] <= timedelta(days=30, minutes=1)
    assert 'privado' not in json.dumps(d, default=str)


def test_la_ruta_responde_json_y_comprime(futbol):
    app = FastAPI()
    app.include_router(mobile.router)
    r = TestClient(app).get('/mobile/v1/markets/historial?por_familia=5')
    assert r.status_code == 200 and r.headers['content-encoding'] == 'gzip' and r.json()['dias'] == 30


# ---- tenis

def mercado(id_, seleccion, p, outcome, push=0):
    return dict(id=id_, label='x', selection=seleccion, probability=p, price=None, reference='r', push_probability=push, outcome=outcome)


def test_el_lado_mas_probable_es_el_complemento_exacto_del_sellado():
    m = tp._likely_side(mercado('sets_total-1', 'Más de 2.5', .37, 'loss'))
    assert (m['selection'], round(m['probability'], 6), m['outcome']) == ('Menos de 2.5', .63, 'win')
    m = tp._likely_side(mercado('tiebreak-2', 'Sí', .4, 'win'))
    assert (m['selection'], m['outcome']) == ('No', 'loss')
    igual = mercado('games_total-3', 'Más de 22', .3, 'loss')
    assert tp._likely_side(igual) is igual                     # los de línea con varias opciones no se dan la vuelta


def test_un_pronostico_por_familia_y_solo_en_su_banda():
    best = tp._best_by_family([mercado('winner', 'A', .55, 'loss'), mercado('games_total-1', 'Más de 20', .97, 'win'),
                               mercado('games_total-2', 'Más de 22', .7, 'loss'), mercado('games_total-3', 'Más de 23', .62, 'win'),
                               mercado('set_winner-4', 'A', .55, 'win'), mercado('tiebreak-5', 'Sí', .45, 'push')])
    assert {k: v['id'] for k, v in best.items()} == {'winner': 'winner', 'games_total': 'games_total-2'}


def evento(id_, start, status='finished'):
    return dict(id=id_, sport='tenis', home='A', away='B', start=start, league='ATP', surface='Hard', sealed_at=start, seal='a' * 64, status=status,
                score='2 - 0', markets=[mercado('winner', 'A', .7, 'win' if status == 'finished' else None)])


def test_la_ventana_termina_en_el_ultimo_partido_resuelto(monkeypatch, tmp_path):
    eventos = [evento('viejo', '2026-10-28T10:00:00+00:00'), evento('dentro', '2026-11-20T10:00:00+00:00'),
               evento('ultimo', '2026-12-01T10:00:00+00:00'), evento('abierto', '2026-12-27T10:00:00+00:00', 'scheduled')]
    monkeypatch.setattr(tp, 'projection', lambda *a, **k: dict(sport='tenis', state='ok', events=eventos, problems=0))
    ahora = datetime(2026, 12, 27, 16, tzinfo=UTC)
    d = tp.history(tmp_path, ahora)
    assert [e['id'] for e in d['events']] == ['dentro', 'ultimo'] and d['until'][:10] == '2026-12-01' and d['since'][:10] == '2026-11-01'
    assert d['families'] == [dict(id='winner', won=2, resolved=2)]
    f = tmp_path / 't.json'
    f.write_text(json.dumps(d), encoding='utf-8')
    assert len(tp.read_public_history(f, ahora)['events']) == 2
    assert tp.read_public_history(f, ahora + timedelta(days=2))['state'] == 'unavailable'
    monkeypatch.setenv('QF_TENNIS_PUBLIC_HISTORY', str(tmp_path / 'no-existe.json'))
    app = FastAPI()
    app.include_router(web.router)
    assert TestClient(app).get('/web/deportes/tenis/historial').json()['state'] == 'unavailable'
