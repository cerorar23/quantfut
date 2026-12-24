"""Donde falta la caja de equipo se suma la de los jugadores, solo si cuadra con el marcador y el reloj."""
from datetime import UTC, date, datetime
import json
from pathlib import Path

import pytest

ANTES, DESPUES = datetime(2026, 12, 21, 6, tzinfo=UTC), datetime(2026, 12, 21, 9, tzinfo=UTC)


@pytest.fixture
def ex(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / 'ops'))
    import exportar_equipo
    return exportar_equipo


def fila(fecha=date(2026, 12, 20), local=None, visit=None):
    return (1, fecha, '2026-27', 'BOS', 'NYK', local or dict(puntos=110.), visit or dict(puntos=100.), ANTES, ANTES)


def suma(puntos, **cambios):
    return dict(dict(puntos=puntos, minutos=240.1, tiros_campo_intentados=88., tiros_libres_intentados=20., rebotes_ofensivos=10.,
                     perdidas=13.), **cambios)


def cajas(fuente='sofascore', completos=10, **local):
    return [(1, fuente, 'BOS', 10, completos, suma(**{'puntos': 110., **local}), DESPUES), (1, fuente, 'NYK', 9, 9, suma(100.), DESPUES)]


def test_recupera_la_caja_y_conserva_la_recepcion_real(ex, monkeypatch):
    from entrenar_equipo import posesiones
    [r], cuenta = ex.completar([fila()], cajas())
    assert cuenta == {'sofascore': 1} and r[5]['suma_de_jugadores'] == 'sofascore'
    assert r[7] == r[8] == DESPUES and posesiones(r[5]) == pytest.approx(88 + .44 * 20 - 10 + 13)


def test_no_toca_un_partido_con_caja_oficial(ex):
    oficial = fila(local=suma(110.), visit=dict(suma(100.)))
    [r], cuenta = ex.completar([oficial], cajas(perdidas=99.))
    assert tuple(r) == oficial and cuenta == {}


@pytest.mark.parametrize('malo', [dict(puntos=108.), dict(minutos=241.1), dict(minutos=265.), dict(completos=9)])
def test_si_una_fuente_no_cuadra_usa_la_siguiente_o_ninguna(ex, malo):
    [r], cuenta = ex.completar([fila()], cajas(**malo) + cajas('propline'))
    assert cuenta == {'propline': 1}
    [r], cuenta = ex.completar([fila()], cajas(**malo))
    assert cuenta == {'sin_recuperar': 1} and r[5] == dict(puntos=110.)


def test_no_mezcla_equipos_de_dos_fuentes(ex):
    _, cuenta = ex.completar([fila()], [cajas()[0], cajas('propline')[1]])
    assert cuenta == {'sin_recuperar': 1}


def test_la_pretemporada_no_entra(ex):
    [r], cuenta = ex.completar([fila(fecha=date(2026, 10, 16))], cajas())
    assert cuenta == {} and r[5] == dict(puntos=110.)


def test_exporta_desde_la_base(ex, base_migrada, tmp_path):
    from nba.v2 import carga, identidad
    db = base_migrada
    bos, nyk = identidad.equipo(db, 'BOS'), identidad.equipo(db, 'NYK')
    pid = identidad.partido(db, 'sofascore', '77', date(2026, 11, 20), bos, nyk, '2026-27')
    base = dict(partido_id=pid, fase='final', fuente='sofascore', recibido_en=datetime(2026, 11, 21, tzinfo=UTC))
    filas = []
    for equipo, tri, puntos in ((bos, 'BOS', 22.), (nyk, 'NYK', 20.)):
        filas.append(carga.DatoNuevo(entidad_id=equipo, metrica='puntos', valor=puntos * 5, **base))
        for n in range(6):                     # cinco juegan 48 minutos; el sexto no sale
            j = identidad.jugador(db, 'sofascore', f'{tri}{n}', f'Jugador {tri} {"ABCDEF"[n]}')
            juega = n < 5
            datos = dict(equipo_del_jugador=float(equipo), minutos=48. if juega else 0.)
            if juega:
                datos.update(puntos=puntos, tiros_campo_intentados=18., tiros_libres_intentados=4., rebotes_ofensivos=2., perdidas=3.)
            filas += [carga.DatoNuevo(entidad_id=j, metrica=m, valor=v, **base) for m, v in datos.items()]
    carga.guardar_datos(db, filas)
    db.commit()
    destino = tmp_path / 'exp.json'
    assert ex.exportar(db, destino) == dict(partidos=1, sin_caja_de_equipo={'sofascore': 1})
    from entrenar_equipo import preparar
    juegos, descartes = preparar(json.loads(destino.read_text(encoding='utf8')))
    assert descartes == {} and (juegos[0]['pl'], juegos[0]['pv'], juegos[0]['duracion']) == (110., 100., 48.)
    assert juegos[0]['posesiones'] == pytest.approx(90 + .44 * 20 - 10 + 15)
