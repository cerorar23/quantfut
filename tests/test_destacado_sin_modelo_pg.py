"""El destacado de las ligas sin modelo contra un Postgres real con db/*.sql aplicados."""
import json
import os
import uuid
from datetime import datetime, timedelta, timezone

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from qf import db
from qf.api import partido_mercados as pm
from qf.publish import destacado_web as dw

DSN = os.getenv('QF_TEST_PG_DSN')
pytestmark = pytest.mark.skipif(not DSN, reason='sin QF_TEST_PG_DSN')
FILA = {'id': 'totals:under:3.5', 'grupo': 'GOLES', 'market': 'totals', 'selection': 'under', 'line': 3.5,
        'seleccion': 'Menos de 3,5 goles', 'prob': .79, 'cuota': 1.26, 'cuota_tipo': 'modelo'}
SIN, CON = 'zz.dsm_sin', 'zz.dsm_con'          # ligas propias: no se tocan las del catálogo
ANCLA = {'lambda': 1.4, 'mu': 1.1, 'rho': -.03, 'p1x2': {'home': .43, 'draw': .28, 'away': .29}}


@pytest.fixture(scope='module', autouse=True)
def _pool():
    pool = ConnectionPool(DSN, min_size=1, max_size=2, open=True)
    old, db._pool = db._pool, pool
    for liga, modelo in ((SIN, False), (CON, True)):
        db.execute("INSERT INTO leagues (league_id, country, name, active, model_enabled) VALUES (%s,'X',%s,TRUE,%s) ON CONFLICT DO NOTHING",
                   (liga, liga, modelo))
    yield
    db._pool = old
    pool.close()


def _saque():
    """Un día al azar: los lotes son inmutables y hay uno por fecha, así que repetir la prueba en la misma base exige otro día."""
    return datetime(2031, 1, 1, 15, tzinfo=timezone.utc) + timedelta(days=uuid.uuid4().int % 200_000)


def _partido(ko, ligas=(SIN,) * 3, status='scheduled', goles=(None, None)):
    s = uuid.uuid4().hex[:8]
    ids = [db.query_one('INSERT INTO teams (league_id, canonical_name) VALUES (%s,%s) RETURNING team_id', (lg, f'{n}-{s}'))['team_id']
           for n, lg in zip('LV', ligas[1:])]
    mid = f'{ligas[0]}:dsm:{s}'
    db.execute("""INSERT INTO matches (match_id, league_id, season, kickoff_utc, home_team_id, away_team_id, status, home_goals, away_goals)
                  VALUES (%s,%s,'t',%s,%s,%s,%s,%s,%s)""", (mid, ligas[0], ko, *ids, status, *goles))
    return mid


def _guardar(mid, ko, decidido, fila=FILA):
    snap = {'version': 1, 'decidido_en': decidido.isoformat(), 'kickoff_utc': ko.isoformat(), 'fila': fila}
    db.execute('INSERT INTO destacado_mercado (match_id, web_destacado, ancla, decided_at) VALUES (%s,%s,%s,%s)',
               (mid, json.dumps(snap), json.dumps(ANCLA), decidido))


def _sellar(decidido, despues=timedelta(minutes=1)):
    x = uuid.uuid4().hex * 2
    db.execute("""INSERT INTO prediction_batches (batch_date, n_predictions, n_picks, payload_sha256, prev_sha256, chain_sha256, created_at)
                  VALUES (%s,0,0,%s,%s,%s,%s)""", (decidido.date(), x, x, x, decidido + despues))


def test_solo_cuenta_si_se_sello_despues_de_decidirlo_y_antes_del_saque():
    ko = _saque()
    mid = _partido(ko, status='finished', goles=(1, 1))
    _guardar(mid, ko, ko - timedelta(hours=6))
    assert dw.obtener(mid) is None                          # sin lote
    assert dw.obtener(mid, sellado=False)['fila'] == FILA
    _sellar(ko - timedelta(hours=6))
    assert dw.obtener(mid)['fila'] == FILA
    tarde = _partido(ko)
    _guardar(tarde, ko, ko + timedelta(minutes=1))
    assert dw.obtener(tarde, sellado=False) is None         # decidido con el partido empezado


def test_la_tabla_es_inmutable_y_admite_uno_por_partido():
    ko = _saque()
    mid = _partido(ko)
    _guardar(mid, ko, ko - timedelta(hours=6))
    for sql in ('UPDATE destacado_mercado SET ancla=NULL WHERE match_id=%s', 'DELETE FROM destacado_mercado WHERE match_id=%s'):
        with pytest.raises(psycopg.Error):
            db.execute(sql, (mid,))
    with pytest.raises(psycopg.errors.UniqueViolation):
        _guardar(mid, ko, ko - timedelta(hours=5))


def test_solo_entran_partidos_que_el_modelo_no_predice():
    ahora = datetime.now(timezone.utc)
    ko = ahora + timedelta(minutes=30)
    sin, con = _partido(ko), _partido(ko, (CON,) * 3)
    mixto = _partido(ko, (CON, CON, SIN))       # copa: el torneo tiene modelo y un equipo no
    ya = _partido(ko)
    _guardar(ya, ko, ahora)
    ids = {p['match_id'] for p in dw._partidos_sin_modelo(ahora)}
    assert {sin, mixto} <= ids and not {con, ya} & ids


def test_entra_en_el_historial_y_en_los_gratis_del_dia():
    ko = _saque()
    mid = _partido(ko, status='finished', goles=(1, 1))
    _guardar(mid, ko, ko - timedelta(hours=6))
    _sellar(ko - timedelta(hours=6))
    pm._destacados.clear(), pm._gratis_dia.clear()
    r = next(x for x in pm.destacados_resueltos(ko.date()) if x['match_id'] == mid)
    assert r['outcome'] == 'win' and r['prob'] == .79
    assert pm.destacados_gratis_del_dia(ko, 1) == {mid}
