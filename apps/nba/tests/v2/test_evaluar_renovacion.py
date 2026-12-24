"""La renovación del modelo de equipo solo se instala si no empeora; lo que renovar no arregla se avisa sin bloquear."""
import copy
from datetime import date, timedelta
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess

import numpy as np
import pytest

EQUIPOS = [f'E{i:02d}' for i in range(12)]
FUERZA = dict(zip(EQUIPOS, np.linspace(-9, 9, 12)))
GUION = Path(__file__).resolve().parents[4] / 'scripts' / 'renovar_nba_vps.sh'


@pytest.fixture
def ops(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / 'ops'))
    import entrenar_equipo
    import evaluar_renovacion
    return entrenar_equipo, evaluar_renovacion


def filas(dias=140, sin_minutos=()):
    """Tres temporadas sintéticas; `sin_minutos` = índices de día (de la última) que solo traen el marcador."""
    rng, parejas, salida = np.random.default_rng(4), list(itertools.permutations(EQUIPOS, 2)), []
    for temporada, inicio in (('2024-25', date(2024, 10, 25)), ('2025-26', date(2025, 10, 25)), ('2026-27', date(2026, 10, 25))):
        for d in range(dias):
            f = (inicio + timedelta(days=d)).isoformat()
            orden = rng.permutation(EQUIPOS)
            for a, b in orden.reshape(-1, 2)[:3]:
                margen = round(FUERZA[a] - FUERZA[b] + 2 + rng.normal(0, 12)) or 1
                visit = round(110 + rng.normal(0, 8))
                m = dict(minutos=240., posesiones=100.)
                if temporada == '2026-27' and d in sin_minutos:
                    m = {}
                rec = (date.fromisoformat(f) + timedelta(days=1)).isoformat() + 'T08:00:00+00:00'
                salida.append([len(salida), f, temporada, str(a), str(b), dict(m, puntos=visit + margen), dict(m, puntos=visit), rec, rec])
    return salida


def entrenado(ops, tmp_path, rows, hasta, nombre):
    rows = [r for r in rows if r[1] <= hasta]
    corte = (date.fromisoformat(hasta) + timedelta(days=2)).isoformat()
    obj = dict(captured_at_utc=corte + 'T00:00:00+00:00', rows=rows)
    origen, destino = tmp_path / f'{nombre}_exp.json', tmp_path / f'{nombre}.json'
    origen.write_text(json.dumps(obj), encoding='utf8')
    ops[0].entrenar(origen, destino)
    return obj, json.loads(destino.read_text(encoding='utf8'))


@pytest.fixture
def renovacion(ops, tmp_path):
    rows = filas()
    _, activo = entrenado(ops, tmp_path, rows, '2027-02-20', 'activo')
    obj, candidato = entrenado(ops, tmp_path, rows, '2027-03-02', 'candidato')
    return ops[1], obj, candidato, activo


def test_una_renovacion_normal_se_instala_sin_avisos(renovacion):
    ev, obj, candidato, activo = renovacion
    r = ev.evaluar(obj, candidato, activo)
    assert r['instalar'] and r['bloqueos'] == [] and r['avisos'] == [] and ev.mensaje(r) == ''
    assert r['partidos_nuevos'] == 30 and r['comparacion_partidos_nuevos']['n'] == 30
    # Mide la temporada en curso, no una fija.
    assert r['temporada_actual']['temporada'] == '2026-27' and r['temporada_actual']['hasta'] == '2027-03-02'


def test_bloquea_si_pierde_partidos_equipos_o_retrocede(renovacion):
    ev, obj, candidato, activo = renovacion
    malo = copy.deepcopy(candidato)
    malo['partidos'] = activo['partidos'] - 5
    malo['datos_hasta'] = '2027-02-01'
    malo['ritmo'].pop('E03')
    r = ev.evaluar(obj, malo, activo)
    assert not r['instalar'] and len(r['bloqueos']) == 3 and 'NO se instala' in ev.mensaje(r)


def test_bloquea_un_salto_imposible(renovacion):
    ev, obj, candidato, activo = renovacion
    malo = copy.deepcopy(candidato)
    malo['liga'] += 20
    assert any('saltan demasiado' in b for b in ev.evaluar(obj, malo, activo)['bloqueos'])


def test_bloquea_si_predice_peor_los_partidos_nuevos(renovacion, monkeypatch):
    ev, obj, candidato, activo = renovacion
    original = ev.recorrer

    def al_reves(juegos):      # acierta al revés cada partido nuevo
        *resto, registros = original(juegos)
        return *resto, [dict(g, mu_l=110 - 2 * (g['pl'] - g['pv']), mu_v=110.) if g['fecha'] > activo['datos_hasta'] else g for g in registros]
    monkeypatch.setattr(ev, 'recorrer', al_reves)
    assert any('predice peor' in b for b in ev.evaluar(obj, candidato, activo)['bloqueos'])


def test_avisa_sin_bloquear_si_faltan_datos_y_no_aprende_nada(ops, tmp_path):
    rows = filas(sin_minutos=range(119, 140))
    _, activo = entrenado(ops, tmp_path, rows, '2027-02-20', 'activo')
    obj, candidato = entrenado(ops, tmp_path, rows, '2027-03-02', 'candidato')
    r = ops[1].evaluar(obj, candidato, activo)
    assert r['instalar'] and r['partidos_nuevos'] == 0
    assert any('solo pudo usar' in a for a in r['avisos']) and any('no aprendió' in a for a in r['avisos'])


def test_avisa_si_la_receta_empeora_esta_temporada(renovacion):
    ev, obj, candidato, activo = renovacion
    raro = copy.deepcopy(obj)
    for f in raro['rows']:
        if f[2] == '2026-27' and f[0] % 2:
            f[5]['puntos'], f[6]['puntos'] = f[6]['puntos'], f[5]['puntos']
    r = ev.evaluar(raro, candidato, activo)
    assert any('renovar no lo arregla' in a for a in r['avisos'])


def test_el_descanso_coincide_con_el_de_la_receta(ops, renovacion):
    """Con el estado del propio día, la predicción del artefacto congelado es la misma que registró `recorrer`."""
    ev, obj, candidato, activo = renovacion
    juegos, _ = ops[0].preparar(obj)
    *_, registros = ops[0].recorrer(juegos)
    ajuste = ev.descansos(juegos)
    dia = min(g['fecha'] for g in registros if g['fecha'] > activo['datos_hasta'])
    for g in (g for g in registros if g['fecha'] == dia):
        assert ev.esperado(activo, g['local'], g['visit'], ajuste[g['pid']]) == pytest.approx((g['mu_l'], g['mu_v']))


def test_main_escribe_informe_y_codigo(ops, renovacion, tmp_path):
    ev = ops[1]
    rutas = [tmp_path / n for n in ('candidato_exp.json', 'candidato.json', 'activo.json', 'informe.json')]
    assert ev.main(*rutas) == 0
    assert json.loads(rutas[3].read_text(encoding='utf8'))['instalar'] is True
    with pytest.raises(ValueError):
        ev.main(*rutas)


@pytest.mark.skipif(os.name == 'nt' or not shutil.which('bash'), reason='guion del servidor Linux')
@pytest.mark.parametrize('veredicto,forzar,instala', [(0, '0', True), (3, '0', False), (3, '1', True), (1, '0', False)])
def test_el_guion_solo_instala_si_la_evaluacion_lo_permite(tmp_path, veredicto, forzar, instala):
    base, rel, falso = tmp_path / 'base', tmp_path / 'rel', tmp_path / 'bin'
    for d in (base / 'datos', rel / 'auditoria-x/apps/nba/ops', falso):
        d.mkdir(parents=True)
    (base / 'imagen_motor').write_text('img')
    (base / 'motor.env').write_text('')
    (base / 'datos/equipo.json').write_text('viejo')
    (falso / 'docker').write_text(f'''#!/bin/bash
echo "$*" >> {tmp_path}/llamadas
for a in "$@"; do case "$a" in *:/tmp/r) T="${{a%:/tmp/r}}";; esac; done
case "$*" in
  *entrenar_equipo.py*) echo nuevo > "$T/candidato.json";;
  *evaluar_renovacion.py*) [ {veredicto} -eq 1 ] || echo '{{"mensaje": "aviso ñ"}}' > "$T/informe.json"; exit {veredicto};;
esac
''')
    (base / 'ejecutar_motor.sh').write_text('#!/bin/bash\nexit 0\n')
    for f in (falso / 'docker', base / 'ejecutar_motor.sh'):
        f.chmod(0o755)
    # El guion antepone /usr/bin al PATH: la función exportada `docker` gana a cualquier binario.
    env = dict(os.environ, NBA_BASE=str(base), NBA_RELEASES=str(rel), FORZAR=forzar)
    env['BASH_FUNC_docker%%'] = f'() {{ "{falso}/docker" "$@"; }}'
    r = subprocess.run(['bash', str(GUION)], env=env, capture_output=True, text=True)
    assert r.returncode == (1 if veredicto == 1 else 0), r.stdout + r.stderr
    assert (base / 'datos/equipo.json').read_text().strip() == ('nuevo' if instala else 'viejo')
    assert (base / 'datos/equipo.anterior.json').exists() is instala
    assert not list((base / 'datos').glob('renovacion.*'))      # nada a medias que rompa la siguiente
    assert 'alertas' in (tmp_path / 'llamadas').read_text()     # el aviso sale tanto al bloquear como al fallar
