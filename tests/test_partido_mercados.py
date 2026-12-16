"""Lista de mercados del partido: coherencia con el modelo, líneas validadas y candados."""
import pytest

from qf.api import partido_mercados as pm
from qf.model import estadisticas_mercado as em
from qf.model import pricing


@pytest.fixture(autouse=True)
def sin_lecturas_externas(monkeypatch):
    monkeypatch.setattr(pm, 'query_one', lambda *a, **k: None)

LAM, MU, RHO = 1.457, .7185, -.06


@pytest.fixture(scope='module')
def lista():
    return pm.filas_goles(LAM, MU, RHO, 'Local FC', 'Visita FC')


def test_goal_rows_match_the_stored_market_package(lista):
    filas, _ = lista
    stored = pricing.price_all_markets(LAM, MU, RHO)
    by_id = {f['id']: f for f in filas}
    assert by_id[pm.clave('totals', 'under', 2.5)]['prob'] == pytest.approx(stored['totals']['2.5']['under'], abs=1e-4)
    assert by_id[pm.clave('btts', 'no', None)]['prob'] == pytest.approx(stored['btts']['no'], abs=1e-4)
    assert by_id[pm.clave('team_totals_home', 'over', .5)]['prob'] == pytest.approx(
        stored['team_totals']['home']['0.5']['over'], abs=1e-4)
    assert by_id[pm.clave('h2h', 'home', None)]['prob'] == pytest.approx(stored['1x2']['home'], abs=1e-4)


def test_every_row_shows_its_more_likely_side_and_a_fair_quote(lista):
    filas, marcadores = lista
    assert all(f['prob'] >= .5 for f in filas if f['grupo'] not in ('HÁNDICAP', 'ESPECIALES'))  # el lado más probable
    for f in filas:
        assert f['cuota'] == pytest.approx(1 / f['prob'], abs=.01) and f['cuota_tipo'] == 'justa'
        assert f['nivel'] == pm.nivel(f['prob']) and not f['locked']
    assert len(marcadores) == pm.MARCADORES and marcadores == sorted(marcadores, key=lambda r: -r['prob'])


def test_win_to_nil_and_handicap_are_derived_from_the_score_matrix(lista):
    filas, _ = lista
    m = pricing.score_matrix(LAM, MU, RHO)
    nil = next(f for f in filas if f['market'] == 'win_to_nil')
    assert nil['selection'] == 'home' and nil['prob'] == pytest.approx(float(m[1:, 0].sum()), abs=1e-4)
    assert {f['id'] for f in filas if f['grupo'] == 'HÁNDICAP'} == {
        pm.clave('spreads', 'home', -1.0), pm.clave('spreads', 'home', -1.5), pm.clave('spreads', 'away', 1.5)}


def test_corners_and_cards_only_use_validated_lines():
    filas = pm.filas_estadisticas((5.0, 3.8), (2.4, 2.0))
    got = {(f['market'], f['selection'], f['line']) for f in filas}
    want = {(mk, lado, ln) for mk in ('corners', 'cards') for lado, ln in em.LINEAS_HABILITADAS[mk]}
    assert got == want                                     # ni una línea más
    assert ('corners', 'over', 9.5) not in got            # esa línea NO pasó la prueba histórica
    assert pm.filas_estadisticas(None, None) == []
    assert {f['grupo'] for f in pm.filas_estadisticas((5.0, 3.8), None)} == {'CÓRNERS'}


def test_locked_rows_reveal_only_the_category_and_do_not_sort_by_probability(lista):
    filas, marcadores = lista
    filas = filas + pm.filas_estadisticas((5.0, 3.8), (2.4, 2.0))
    abiertas = {pm.clave('totals', 'over', 1.5): {'ref_price': 1.19}}
    out, marc = pm.aplicar_acceso(filas, marcadores, abiertas, plus=False)
    assert marc == marcadores                               # el pronóstico abierto trae sus marcadores
    abierta = [f for f in out if not f['locked']]
    assert [f['id'] for f in abierta] == [pm.clave('totals', 'over', 1.5)]
    assert abierta[0]['cuota'] == 1.19 and abierta[0]['cuota_tipo'] == 'publicada'
    cerradas = [f for f in out if f['locked']]
    assert len(cerradas) == len(filas) - 1
    for c in cerradas:
        assert set(c) == {'id', 'grupo', 'locked'}          # nada más: ni línea, ni prob, ni cuota
    orden = [pm.GRUPOS.index(c['grupo']) for c in cerradas]
    assert orden == sorted(orden)                           # orden canónico, no por probabilidad


def test_sin_pronostico_abierto_ni_vip_no_hay_marcadores(lista):
    filas, marcadores = lista
    out, marc = pm.aplicar_acceso(filas, marcadores, {}, plus=False)
    assert marc is None and all(f['locked'] for f in out)


def test_vip_sees_everything_and_marks_real_value_only_with_a_published_quote(lista):
    filas, marcadores = lista
    out, marc = pm.aplicar_acceso(filas, marcadores, {}, plus=True)
    assert marc == marcadores and not any(f['locked'] for f in out)
    assert [f['prob'] for f in out] == sorted((f['prob'] for f in out), reverse=True)
    assert not any(f.get('oportunidad') for f in out)       # sin cuota publicada no hay «oportunidad»
    row = pm.clave('totals', 'over', 1.5)
    high = pm.aplicar_acceso(filas, marcadores, {row: {'ref_price': 2.0}}, plus=False)[0][0]
    assert high['oportunidad'] is True                      # prob × cuota publicada > 1,02


def test_open_pick_row_shows_the_sealed_probability_not_the_analysis(lista):
    """Auditoría 2026-10-25: el destacado decía 76 % y la lista 79 % para la misma selección."""
    filas, marcadores = lista
    row = pm.clave('totals', 'over', 1.5)
    out, _ = pm.aplicar_acceso(filas, marcadores, {row: {'prob': .76, 'ref_price': 1.25}}, plus=False)
    abierta = next(f for f in out if f['id'] == row)
    assert abierta['prob'] == .76 and abierta['nivel'] == 'alta'
    assert abierta['cuota'] == 1.25 and abierta['cuota_tipo'] == 'publicada'
    assert abierta['oportunidad'] is False                 # 0,76 × 1,25 = 0,95


def test_open_pick_missing_from_the_analysis_is_added_not_lost(lista):
    """El análisis da «12» en doble oportunidad; el pick gratis era «1X» y desaparecía."""
    filas, marcadores = lista
    assert pm.clave('double_chance', 'X2', None) not in {f['id'] for f in filas}
    pick = {'market': 'double_chance', 'selection': 'X2', 'line': None, 'prob': .74,
            'ref_price': 1.29, 'texto': 'Visita FC o empate'}
    out, marc = pm.aplicar_acceso(filas, marcadores, {pm.clave('double_chance', 'X2', None): pick}, plus=False)
    abiertas = [f for f in out if not f['locked']]
    assert [f['id'] for f in abiertas] == [pm.clave('double_chance', 'X2', None)]
    assert abiertas[0]['grupo'] == 'DOBLE OPORTUNIDAD' and abiertas[0]['seleccion'] == 'Visita FC o empate'
    assert abiertas[0]['prob'] == .74 and abiertas[0]['cuota'] == 1.29 and marc == marcadores
    assert len([f for f in out if f['locked']]) == len(filas)   # las del análisis siguen con candado
    dnb = {'market': 'spreads', 'selection': 'away', 'line': 0.0, 'prob': .7, 'price': 1.4}
    out, _ = pm.aplicar_acceso([], [], {pm.clave('spreads', 'away', 0.0): dnb}, plus=False)
    assert out[0]['grupo'] == 'EMPATE NO ACCIÓN' and out[0]['cuota'] == 1.4
    # Sin probabilidad o de un mercado desconocido no se inventa una fila.
    out, _ = pm.aplicar_acceso([], [], {'x': {'market': 'raro', 'prob': .8}, 'y': {'market': 'btts'}}, plus=False)
    assert out == []


def test_nivel_boundaries():
    assert [pm.nivel(p) for p in (.75, .7499, .60, .5999)] == ['alta', 'solida', 'solida', 'moderada']
    assert pm.clave('totals', 'over', 1.5) == 'totals:over:1.5' and pm.clave('h2h', 'home', None) == 'h2h:home:None'


def test_first_half_publishes_only_the_two_validated_markets_inside_the_measured_range():
    filas = pm.filas_primer_tiempo(2.41, .76)
    assert {f['id'] for f in filas} == {pm.clave('ht_btts', 'no', None), pm.clave('ht_goal', 'yes', None)}
    assert all(f['grupo'] == '1ª MITAD' and .62 <= f['prob'] <= .85 for f in filas)
    # partido cerrado: «gol en 1T: sí» cae por debajo de lo medido y «ambos 1T: no» (≈ 91 %) queda por ENCIMA del tope
    # de 0,85 (decisión del 9-nov-2026: por encima de eso la 1ª mitad promete de más) -> no se publica nada
    assert pm.filas_primer_tiempo(.9, .7) == []
    # justo por debajo del tope sí se publica; justo por encima, no
    from qf.model import primer_tiempo as m1t
    dentro = [(l, u) for l in (1.0, 1.1, 1.2, 1.3, 1.4) for u in (.9,)
              if .62 <= 1 - m1t.probs(l, u)['ambos_1t_si'] <= .85]
    fuera = [(l, u) for l in (.6, .7, .8, .9) for u in (.5,) if 1 - m1t.probs(l, u)['ambos_1t_si'] > .85]
    assert dentro and fuera
    assert all(any(f['market'] == 'ht_btts' for f in pm.filas_primer_tiempo(*x)) for x in dentro)
    assert all(not any(f['market'] == 'ht_btts' for f in pm.filas_primer_tiempo(*x)) for x in fuera)
    assert m1t.PROB_MAX_VALIDADA == .85 and m1t.PROB_MAX_PRUEBA_ORIGINAL == .95
    # partido abierto: «ambos 1T: no» (≈ 50 %) queda por debajo de lo medido y «gol en 1T: sí» (≈ 92 %) por encima del tope -> nada
    assert pm.filas_primer_tiempo(3.2, 2.4) == []
    assert pm.GRUPOS.index('1ª MITAD') < pm.GRUPOS.index('CÓRNERS')


def test_first_half_model_is_a_proper_distribution():
    from qf.model import primer_tiempo as m
    p = m.probs(1.46, .72)
    assert p['ganador_1t_local'] + p['ganador_1t_empate'] + p['ganador_1t_visita'] == pytest.approx(1)
    assert 0 < p['ambos_1t_si'] < p['gol_1t_si'] < 1


def test_sin_modelo_de_goles_los_vip_salen_solo_con_su_categoria():
    vip = [{'match_id': 'm1', 'pick_key': 'k1', 'market': 'double_chance', 'prob': .9, 'price': 1.2},
           {'match_id': 'm1', 'pick_key': 'k2', 'market': 'corners', 'selection': 'under'},
           {'match_id': 'm1', 'pick_key': 'k3', 'market': 'raro'}]
    out = pm.solo_candados(vip)
    assert out['filas'] == [{'id': 'k1', 'grupo': 'DOBLE OPORTUNIDAD', 'locked': True},
                            {'id': 'k2', 'grupo': 'CÓRNERS', 'locked': True}]
    assert out['marcadores'] is None and out['sin_modelo'] is True and out['abiertas'] == 0
    assert pm.solo_candados([{'market': 'raro'}]) is None and pm.solo_candados([]) is None


def test_equipo_desconocido_toma_las_lambdas_del_mercado(monkeypatch):
    """Auditoría 2026-10-21: si el modelo no conoce a un equipo, sus lambdas no valen."""
    def consulta(sql, params):
        if 'FROM predictions' in sql:
            return {'home_lambda': 0.4, 'away_lambda': 3.1, 'rho': -0.06, 'conocido': 'false'}
        return {'fit': {'lambda': 1.2, 'mu': 1.4, 'rho': -0.05}}
    monkeypatch.setattr(pm, 'query_one', consulta)
    assert pm.lambdas_goles('m1') == (1.2, 1.4, -0.05)
    monkeypatch.setattr(pm, 'query_one', lambda sql, params: (
        {'home_lambda': 1.5, 'away_lambda': 1.1, 'rho': -0.06, 'conocido': 'true'} if 'FROM predictions' in sql else None))
    assert pm.lambdas_goles('m1') == (1.5, 1.1, -0.06)


# --- regla de la WEB: destacado «probabilidad máxima segura» (cuota >= 1,20, prob >= 75 %) y 3 mercados gratis ----
# (el detalle del algoritmo está en test_destacado_valor.py)

def _en_rango(filas):
    """Los que pasan el filtro con cuota del modelo (1/prob): la franja 75 %-83,3 %, de mayor a menor probabilidad."""
    return sorted((f for f in filas if f['prob'] >= .75 and 1 / f['prob'] >= 1.20), key=lambda f: -f['prob'])


def test_el_rango_del_destacado_no_tiene_tope():
    assert pm.RANGO_DESTACADO == (1.20, None)
    assert pm.en_rango_destacado(1.20) and pm.en_rango_destacado(1.81) and pm.en_rango_destacado(25.0)
    assert not pm.en_rango_destacado(1.19) and not pm.en_rango_destacado(None) and not pm.en_rango_destacado(0)


def test_web_destacado_sale_de_todos_los_mercados_aunque_sean_vip(lista):
    filas, marcadores = lista
    esperado = _en_rango(filas)
    assert len(esperado) >= 1
    out, _, destacado = pm.aplicar_acceso_web(filas, marcadores, {}, plus=False)
    assert destacado['id'] == esperado[0]['id']
    assert destacado['cuota'] >= 1.20 and destacado['prob'] >= .75 and destacado['locked'] is False
    assert destacado['prob'] == max(f['prob'] for f in esperado)


def test_web_gratis_tiene_tres_abiertas_las_mas_probables_del_rango_y_el_resto_con_candado(lista):
    filas, marcadores = lista
    out, marcadores_out, destacado = pm.aplicar_acceso_web(filas, marcadores, {}, plus=False)
    abiertas = [f for f in out if not f['locked']]
    esperadas = [f['id'] for f in _en_rango(filas)[:3]]
    resto = [f for f in sorted(filas, key=lambda f: -f['prob']) if f['id'] not in esperadas]
    esperadas += [f['id'] for f in resto[:3 - len(esperadas)]]            # si la franja no da para tres, se completa con las más probables
    assert [f['id'] for f in abiertas] == [f['id'] for f in sorted((f for f in filas if f['id'] in esperadas), key=lambda f: -f['prob'])]
    assert abiertas[0]['id'] == destacado['id'] and abiertas[0]['destacado'] is True
    candados = [f for f in out if f['locked']]
    assert len(abiertas) + len(candados) == len(filas)
    assert all(set(f) == {'id', 'grupo', 'locked'} for f in candados)      # sin selección, prob ni cuota
    assert marcadores_out is None                                          # los marcadores no se regalan


def test_web_con_vip_todo_va_abierto_y_el_destacado_es_el_mismo(lista):
    filas, marcadores = lista
    _, _, gratis = pm.aplicar_acceso_web(filas, marcadores, {}, plus=False)
    out, marcadores_out, vip = pm.aplicar_acceso_web(filas, marcadores, {}, plus=True)
    assert not any(f['locked'] for f in out) and marcadores_out == marcadores
    assert vip['id'] == gratis['id']


def test_web_si_el_rango_no_da_para_tres_se_completa_con_las_mas_probables():
    def fila(i, prob):
        return pm._fila('GOLES', f'M{i}', 'totals', 'over', float(i), f'Más de {i}', prob)
    filas = [fila(1, .80), fila(2, .90), fila(3, .85), fila(4, .50)]   # solo la primera pasa el filtro (cuota ≥ 1,20 y prob ≥ 75 %)
    out, _, destacado = pm.aplicar_acceso_web(filas, [], {}, plus=False)
    assert destacado['id'] == filas[0]['id']
    assert {f['id'] for f in out if not f['locked']} == {filas[0]['id'], filas[1]['id'], filas[2]['id']}


def test_web_sin_ningun_mercado_en_rango_no_hay_destacado_pero_si_tres_gratis():
    def fila(i, prob):
        return pm._fila('GOLES', f'M{i}', 'totals', 'over', float(i), f'Más de {i}', prob)
    filas = [fila(1, .95), fila(2, .90), fila(3, .85), fila(4, .40)]   # tres pagan menos de 1,20 y la otra no llega al 75 %
    out, _, destacado = pm.aplicar_acceso_web(filas, [], {}, plus=False)
    assert destacado is None and sum(not f['locked'] for f in out) == 3


def test_web_una_cuota_larga_con_poca_probabilidad_no_es_destacado():
    def fila(i, prob):
        return pm._fila('GOLES', f'M{i}', 'totals', 'over', float(i), f'Más de {i}', prob)
    filas = [fila(1, .95), fila(2, .90), fila(3, .20)]                 # la tercera paga 5,00 pero no llega al 75 %
    out, _, destacado = pm.aplicar_acceso_web(filas, [], {}, plus=False)
    assert destacado is None and sum(not f['locked'] for f in out) == 3


def test_web_un_pick_sellado_abierto_conserva_su_probabilidad_y_no_se_duplica(lista):
    filas, marcadores = lista
    objetivo = _en_rango(filas)[0]
    pick = {'pick_key': 'k1', 'market': objetivo['market'], 'selection': objetivo['selection'],
            'line': objetivo['line'], 'prob': .78, 'ref_price': 1.52}
    out, marcadores_out, destacado = pm.aplicar_acceso_web(filas, marcadores, {objetivo['id']: pick}, plus=False)
    fila = next(f for f in out if f['id'] == objetivo['id'])
    assert fila['prob'] == .78 and fila['cuota'] == 1.52 and fila['cuota_tipo'] == 'publicada'
    assert sum(f['id'] == objetivo['id'] for f in out) == 1
    assert marcadores_out == marcadores                                    # hay pick abierto: mismo trato que la app
    assert destacado['pick_key'] == 'k1'


def test_la_app_conserva_su_regla_sin_destacado_ni_gratis_extra(lista):
    filas, marcadores = lista
    out, marcadores_out = pm.aplicar_acceso(filas, marcadores, {}, plus=False)
    assert all(f['locked'] for f in out) and marcadores_out is None


def test_mercados_partido_pasa_la_regla_web_solo_cuando_se_pide(monkeypatch):
    from qf.api import mobile
    visto = []
    monkeypatch.setattr(pm, 'construir',
                        lambda *a, **k: visto.append(a[5] if len(a) > 5 else None) or {'ok': True, 'destacado': None})
    ficha = {'local': {'nombre': 'A'}, 'visitante': {'nombre': 'B'}}
    app = mobile.mercados_partido('m', ficha, [], False)
    web = mobile.mercados_partido('m', ficha, [], False, True)
    # La lista de la app (por defecto) nunca activa la regla de la web; solo se consulta aparte para su destacado.
    assert visto == [False, True, True] and app['destacado_app'] is None and 'destacado_app' not in web
    import inspect
    assert inspect.signature(mobile.detail).parameters['web'].default.default is False


# --- resultado de cada mercado (estado Acertó / Falló / Devolución) --------------------------

PARTIDO = {'home_goals': 2, 'away_goals': 0, 'home_goals_ht': 1, 'away_goals_ht': 0,
           'home_corners': 6, 'away_corners': 3, 'home_yellow': 2, 'away_yellow': 1,
           'home_red': 0, 'away_red': 1}


def _res(market, selection, line=None, partido=PARTIDO):
    return pm.resultado_fila({'market': market, 'selection': selection, 'line': line}, partido)


def test_resultado_de_los_mercados_de_marcador():
    assert _res('h2h', 'home') == 'win' and _res('h2h', 'draw') == 'loss'
    assert _res('totals', 'over', 1.5) == 'win' and _res('totals', 'under', 1.5) == 'loss'
    assert _res('btts', 'no') == 'win' and _res('btts', 'yes') == 'loss'
    assert _res('double_chance', 'X2') == 'loss' and _res('double_chance', '1X') == 'win'
    assert _res('team_totals_away', 'under', .5) == 'win'
    assert _res('win_to_nil', 'home') == 'win' and _res('win_to_nil', 'away') == 'loss'


def test_empate_no_accion_devuelve_en_empate_y_el_handicap_entero_tambien():
    empate = dict(PARTIDO, home_goals=1, away_goals=1)
    assert _res('spreads', 'home', 0.0, empate) == 'push'
    assert _res('spreads', 'home', -1.0) == 'win' and _res('spreads', 'home', -2.0) == 'push'
    assert _res('spreads', 'away', 1.5) == 'loss'


def test_primer_tiempo_corners_y_tarjetas_usan_sus_propias_estadisticas():
    assert _res('ht_btts', 'no') == 'win' and _res('ht_goal', 'yes') == 'win'
    assert _res('corners', 'over', 8.5) == 'win' and _res('corners', 'under', 8.5) == 'loss'
    assert _res('cards', 'under', 3.5) == 'loss' and _res('cards', 'over', 3.5) == 'win'  # 2+1+0+1 = 4


def test_sin_dato_no_se_inventa_resultado():
    sin = dict(PARTIDO, home_goals_ht=None, home_corners=None, home_yellow=None)
    assert _res('ht_goal', 'yes', None, sin) is None
    assert _res('corners', 'over', 8.5, sin) is None
    assert _res('cards', 'over', 3.5, sin) is None
    assert _res('h2h', 'home', None, dict(PARTIDO, home_goals=None)) is None
    assert pm.resultado_fila({'market': 'raro', 'selection': 'x', 'line': None}, PARTIDO) is None


def test_con_resultados_solo_marca_las_abiertas_y_nunca_las_bloqueadas():
    filas = [{'id': 'a', 'market': 'h2h', 'selection': 'home', 'line': None, 'locked': False},
             {'id': 'b', 'grupo': 'GOLES', 'locked': True}]
    out = pm.con_resultados(filas, dict(PARTIDO, status='finished'))
    assert out[0]['resultado'] == 'win' and 'resultado' not in out[1]
    assert 'resultado' not in pm.con_resultados(filas, dict(PARTIDO, status='scheduled'))[0]
    assert pm.con_resultados(filas, None)[0].get('resultado') is None


def test_destacados_resueltos_liquida_el_registro_sin_reconstruir_modelos(monkeypatch):
    from datetime import date, datetime, timezone
    kick = datetime(2026, 10, 26, 18, tzinfo=timezone.utc)
    base = {'league_id': 'it.serie_a', 'kickoff_utc': kick, 'home_goals': 2, 'away_goals': 1}
    partidos = [dict(base, match_id=m, local='A', visitante='B', home_team_id=7, away_team_id=9) for m in 'abcd']
    from qf.api import fichas
    from qf.publish import destacado_web
    monkeypatch.setattr(fichas, 'escudo', lambda tid: f'/web/escudos/{tid}.png' if tid == 7 else None)

    dest = {'market': 'totals', 'selection': 'over', 'line': 1.5, 'seleccion': 'Más de 1,5 goles',
            'prob': 0.69561, 'locked': False, 'cuota_tipo': 'justa'}
    registros = {'a': {'fila': dest}, 'b': None,
                 'c': {'fila': dict(dest, market='corners')}, 'd': None}
    monkeypatch.setattr(destacado_web, 'obtener', lambda mid, **kw: registros[mid])
    monkeypatch.setattr(pm, 'datos_partido', lambda mid: dict(base, status='finished'))
    def reconstruir(*args, **kwargs):
        pytest.fail('El historial no debe recalcular modelos ni seleccionar otro destacado')

    pedido = {}
    monkeypatch.setattr(pm, 'query', lambda sql, params=(): pedido.update(params=params) or partidos)
    monkeypatch.setattr(pm, 'construir', reconstruir)
    pm._destacados.clear()
    items = pm.destacados_resueltos(date(2026, 10, 26))
    assert [i['match_id'] for i in items] == ['a']
    assert items[0]['outcome'] == 'win' and items[0]['prob'] == 0.6956 and items[0]['ref_price'] is None
    assert items[0]['local_escudo'] == '/web/escudos/7.png' and items[0]['visitante_escudo'] is None   # sin escudo descargado: None, no inventado
    assert pedido['params'][0] == datetime(2026, 10, 25, tzinfo=timezone.utc)


# --- el destacado de la web elige entre TODAS las opciones de los mercados de goles --------------------

def test_complementarias_son_el_otro_lado_y_las_otras_lineas_sin_repetir(lista):
    filas, _ = lista
    ya = {f['id'] for f in filas}
    extra = pm.filas_complementarias(LAM, MU, RHO, 'Local FC', 'Visita FC', set(ya))
    todas = filas + extra
    ids = [f['id'] for f in todas]
    assert len(ids) == len(set(ids)) and not (ya & {f['id'] for f in extra})       # ni repetidas ni pisan las del modelo
    assert all(f['prob'] >= pm.PROB_MIN_OPCION and f['cuota_tipo'] == 'justa' and not f['locked'] for f in extra)
    por_id = {f['id']: f for f in todas}
    for ln in pm.LINEAS_GOLES:                                                       # más + menos = 1 en cada línea
        total = por_id[pm.clave('totals', 'over', ln)]['prob'] + por_id[pm.clave('totals', 'under', ln)]['prob']
        assert total == pytest.approx(1, abs=2e-4)
    assert por_id[pm.clave('btts', 'yes', None)]['prob'] + por_id[pm.clave('btts', 'no', None)]['prob'] == pytest.approx(1, abs=2e-4)
    assert sum(por_id[pm.clave('h2h', s, None)]['prob'] for s in ('home', 'draw', 'away')) == pytest.approx(1, abs=2e-4)
    assert pm.clave('spreads', 'away', 1.0) in por_id                                # el complemento de «local −1»
    assert {f['grupo'] for f in extra} <= {'RESULTADO', 'DOBLE OPORTUNIDAD', 'EMPATE NO ACCIÓN', 'GOLES', 'GOLES DE EQUIPO',
                                           'AMBOS MARCAN', 'HÁNDICAP', 'ESPECIALES'}   # córners, tarjetas y 1T siguen validados


def test_el_destacado_puede_ser_una_opcion_que_no_era_el_lado_mas_probable():
    def f(i, prob, market='totals'):
        return pm._fila('GOLES', f'M{i}', market, 'over', float(i), f'Más de {i}', prob)
    mas_probables = [f(1, .95), f(2, .90), f(3, .85)]                    # todas pagan menos de 1,20: sin destacado
    _, _, sin = pm.aplicar_acceso_web(mas_probables, [], {}, plus=False)
    assert sin is None
    otro_lado = pm._fila('GOLES', 'M4', 'totals', 'under', 4.0, 'Menos de 4', .78)
    _, _, con = pm.aplicar_acceso_web(mas_probables + [otro_lado], [], {}, plus=False)
    assert con['id'] == otro_lado['id'] and con['cuota'] >= 1.20


def test_construir_web_suma_las_complementarias_y_la_app_no(monkeypatch):
    monkeypatch.setattr(pm, 'lambdas_goles', lambda mid: (LAM, MU, RHO))
    monkeypatch.setattr(pm, 'lambdas_estadisticas', lambda mid: (None, None))
    monkeypatch.setattr(pm, 'datos_partido', lambda mid: None)
    monkeypatch.setattr(pm, 'cuotas_casas', lambda mid: {})
    web = pm.construir('m1', 'Local FC', 'Visita FC', {}, False, web=True)
    app = pm.construir('m1', 'Local FC', 'Visita FC', {}, False, web=False)
    assert web['total'] > app['total'] >= 16                      # la web enseña más opciones; la app conserva su lista
    assert web['rango'] == [1.2, None] and web['destacado']['cuota'] >= 1.20


def test_pick_de_destacado_tiene_la_forma_que_pinta_la_app():
    assert pm.pick_de_destacado(None) is None
    # Fuera del cupo del día el destacado llega con candado y sin mercado (QUANTFUT-API-21).
    assert pm.pick_de_destacado({'id': 'x', 'grupo': 'RESULTADO', 'locked': True, 'destacado': True}) is None
    fila = pm._fila('RESULTADO', 'dc', 'double_chance', '1X', None, 'Local o empate', .78)
    fila.update(cuota=1.23, cuota_tipo='casa', casa='Bovada')
    pick = pm.pick_de_destacado(fila)
    assert (pick['market'], pick['selection'], pick['texto']) == ('double_chance', '1X', 'Local o empate')
    assert pick['prob'] == .78 and pick['ref_price'] == 1.23 and pick['ref_book'] == 'Bovada'
    assert pick['free'] is True and pick['started'] is False and pick['outcome'] is None
    justa = pm.pick_de_destacado(dict(fila, cuota=1.28, cuota_tipo='justa', resultado='win'))
    assert justa['ref_price'] is None and justa['ref_book'] is None and justa['price'] == 1.28
    assert justa['started'] is True and justa['outcome'] == 'win'


def test_la_app_recibe_el_destacado_de_la_web_y_la_web_no_lleva_el_campo_extra(monkeypatch):
    from qf.api import mobile
    monkeypatch.setattr(pm, 'lambdas_goles', lambda mid: (LAM, MU, RHO))
    monkeypatch.setattr(pm, 'lambdas_estadisticas', lambda mid: (None, None))
    monkeypatch.setattr(pm, 'datos_partido', lambda mid: None)
    monkeypatch.setattr(pm, 'cuotas_casas', lambda mid: {})
    ficha = {'local': {'nombre': 'Local FC'}, 'visitante': {'nombre': 'Visita FC'}}
    app = mobile.mercados_partido('m1', ficha, [], False)
    web = mobile.mercados_partido('m1', ficha, [], False, web=True)
    esperado = pm.construir('m1', 'Local FC', 'Visita FC', {}, False, web=True)['destacado']
    assert app['destacado_app']['texto'] == esperado['seleccion'] and app['destacado_app']['prob'] == round(esperado['prob'], 4)
    assert 'destacado_app' not in web
    assert app['total'] < web['total']                                  # la lista de la app no se amplía


# --- la cuota y el destacado de la web salen de la mejor casa disponible, con su nombre ------------------

def _snap(casa, market, sel, line, price, hora='2026-11-02T10:00:00+00:00'):
    from datetime import datetime
    return {'bookmaker': casa, 'market': market, 'selection': sel, 'line': line, 'price': price,
            'captured_at': datetime.fromisoformat(hora)}


def test_cuotas_casas_toma_el_mejor_precio_de_las_casas_de_los_suscriptores(monkeypatch):
    filas = [_snap('bet365', 'totals', 'over', 2.5, 1.80), _snap('betano', 'totals', 'over', 2.5, 1.95),
             _snap('pinnacle', 'totals', 'over', 2.5, 2.10),          # la referencia sharp no es casa donde apostar
             _snap('smarkets', 'totals', 'over', 2.5, 2.30),          # exchange: tampoco
             _snap('onexbet', 'btts', 'yes', None, 1.70),              # alias de PropLine
             _snap('williamhill', 'spreads', 'home', 0, 1.62),
             _snap('bet365', 'spreads', 'home', 0, 1.62)]             # empate de precio: gana la casa de nombre menor
    monkeypatch.setattr(pm, 'query', lambda sql, params=(): filas)
    q = pm.cuotas_casas('m1')
    assert q[pm.clave('totals', 'over', 2.5)][:2] == (1.95, 'betano')
    assert q[pm.clave('btts', 'yes', None)][:2] == (1.70, '1xbet')
    assert q[pm.clave('spreads', 'home', 0.0)][:2] == (1.62, 'bet365')
    assert pm.clave('totals', 'under', 2.5) not in q


def test_cuotas_casas_pide_el_precio_hasta_el_saque_y_con_poca_antiguedad(monkeypatch):
    visto = {}
    monkeypatch.setattr(pm, 'query', lambda sql, params=(): visto.update(sql=sql, params=params) or [])
    assert pm.cuotas_casas('m9') == {}
    assert visto['params'] == ('m9', 'm9')
    assert 'LEAST(now(), kickoff_utc)' in visto['sql'] and "interval '6 hours'" in visto['sql']
    assert "source='propline'" in visto['sql']


def test_con_cuotas_casas_cambia_la_cuota_del_modelo_por_la_de_la_casa_y_deja_las_demas():
    a = pm._fila('GOLES', 'Goles totales', 'totals', 'over', 2.5, 'Más de 2,5 goles', .60)
    b = pm._fila('ESPECIALES', 'Gana a cero', 'win_to_nil', 'home', None, 'Local gana sin recibir gol', .30)
    from datetime import datetime, timezone
    q = {a['id']: (1.83, 'william_hill', datetime(2026, 11, 2, 10, tzinfo=timezone.utc))}
    out = pm.con_cuotas_casas([a, b], q)
    assert (out[0]['cuota'], out[0]['cuota_tipo'], out[0]['casa']) == (1.83, 'casa', 'William Hill')
    assert out[0]['cuota_hora'].startswith('2026-11-02T10:00')
    assert out[0]['prob'] == a['prob']                                   # la probabilidad sigue siendo la del modelo
    assert out[1] == b and 'casa' not in out[1]                          # sin cuota de casa queda la del modelo
    assert a['cuota_tipo'] == 'justa'                                    # la fila original no se toca


def test_destacado_con_cuotas_de_casa_solo_cuenta_lo_que_una_casa_cotiza():
    # «Gana a cero» (sin cuota de casa) es la más probable con la cuota justa 1,25, pero no cotiza en ninguna casa y no compite.
    # «Menos de 3,5» (78 %) paga 1,30 y «Más de 1,5» (80 %) paga 1,46: ambas pasan el filtro y gana la más probable.
    nil = pm._fila('ESPECIALES', 'Gana a cero', 'win_to_nil', 'home', None, 'Gana a cero', .82)
    over = pm._fila('GOLES', 'Goles totales', 'totals', 'over', 1.5, 'Más de 1,5 goles', .80)
    under = pm._fila('GOLES', 'Goles totales', 'totals', 'under', 3.5, 'Menos de 3,5 goles', .78)
    from datetime import datetime, timezone
    hora = datetime(2026, 11, 2, 10, tzinfo=timezone.utc)
    filas = pm.con_cuotas_casas([nil, over, under], {over['id']: (1.46, 'bet365', hora), under['id']: (1.30, 'betano', hora)})
    _, _, destacado = pm.aplicar_acceso_web(filas, [], {}, plus=False)
    assert destacado['id'] == over['id'] and destacado['casa'] == 'bet365' and destacado['cuota'] == 1.46
    assert destacado['id'] != under['id'] and 'score_destacado' not in destacado
    # una cuota de la casa por debajo de 1,20 deja la opción fuera aunque la justa del modelo (1/0,80 = 1,25) sí llegue
    corta = pm.con_cuotas_casas([nil, over, under], {over['id']: (1.15, 'bet365', hora), under['id']: (1.30, 'betano', hora)})
    _, _, otro = pm.aplicar_acceso_web(corta, [], {}, plus=False)
    assert otro['id'] == under['id']


def test_destacado_sin_ninguna_cuota_de_casa_usa_la_del_modelo_como_antes(lista):
    filas, marcadores = lista
    _, _, destacado = pm.aplicar_acceso_web(filas, marcadores, {}, plus=False)
    assert destacado['cuota_tipo'] == 'justa' and 'casa' not in destacado


def test_pick_abierto_lleva_el_nombre_de_su_casa(lista):
    filas, _ = lista
    f = dict(filas[0])
    pick = {'prob': .80, 'ref_price': 1.45, 'ref_book': 'william_hill'}
    out = pm._con_pick(f, pick)
    assert (out['cuota'], out['cuota_tipo'], out['casa']) == (1.45, 'publicada', 'William Hill')


def test_nombre_casa_acepta_alias_y_casas_sin_nombre_propio():
    assert pm.nombre_casa('onexbet') == '1xBet' and pm.nombre_casa('bet_365') == 'bet365'
    assert pm.nombre_casa('casa_nueva') == 'Casa Nueva' and pm.nombre_casa(None) is None


def test_destacados_resueltos_guarda_cuota_y_casa_cuando_el_destacado_las_tiene(monkeypatch):
    from datetime import date, datetime, timezone
    kick = datetime(2026, 11, 1, 18, tzinfo=timezone.utc)
    base = {'league_id': 'es.la_liga', 'kickoff_utc': kick, 'home_goals': 2, 'away_goals': 1, 'home_team_id': None,
            'away_team_id': None, 'local': 'A', 'visitante': 'B'}
    partidos = [dict(base, match_id='con'), dict(base, match_id='sin')]
    dest = {'market': 'totals', 'selection': 'over', 'line': 1.5, 'seleccion': 'Más de 1,5 goles', 'prob': .7, 'resultado': 'win'}
    resp = {'con': {'destacado': dict(dest, cuota=1.47, cuota_tipo='casa', casa='bet365')},
            'sin': {'destacado': dict(dest, cuota=1.43, cuota_tipo='justa')}}
    from qf.publish import destacado_web
    monkeypatch.setattr(pm, 'query', lambda sql, params=(): partidos)
    monkeypatch.setattr(destacado_web, 'obtener', lambda mid, **kw: {'fila': resp[mid]['destacado']})
    monkeypatch.setattr(pm, 'datos_partido', lambda mid: dict(base, status='finished'))
    pm._destacados.clear()
    items = {i['match_id']: i for i in pm.destacados_resueltos(date(2026, 11, 1))}
    assert (items['con']['ref_price'], items['con']['ref_book']) == (1.47, 'bet365')
    assert (items['sin']['ref_price'], items['sin']['ref_book']) == (None, None)    # cuota del modelo: no se hace pasar por la de una casa


# ---- ajuste por competición de la primera mitad (9-nov-2026) ----

def test_sin_liga_o_con_liga_desconocida_la_primera_mitad_no_cambia():
    from qf.model import primer_tiempo as m
    base = m.probs(2.0, 1.6)
    assert m.probs(2.0, 1.6, liga=None) == base
    assert m.probs(2.0, 1.6, liga='zz.no_existe') == base
    assert [f['prob'] for f in pm.filas_primer_tiempo(2.0, 1.6)] == [f['prob'] for f in pm.filas_primer_tiempo(2.0, 1.6, None)]


def test_el_ajuste_por_liga_baja_las_probabilidades_altas_de_liga_mx_y_respeta_la_coherencia():
    from qf.model import primer_tiempo as m
    base, aj = m.probs(2.0, 1.6), m.probs(2.0, 1.6, liga='mx.liga_mx')
    assert aj['gol_1t_si'] < base['gol_1t_si'] and 0 < aj['gol_1t_si'] < 1
    assert aj['ambos_1t_si'] <= aj['gol_1t_si']
    # no toca el resto de mercados
    assert all(aj[k] == base[k] for k in ('ganador_1t_local', 'ganador_1t_empate', 'ganador_1t_visita', 'mas_1_5_1t'))
    # la función es monótona: más goles esperados -> más probabilidad de gol en el 1T también con el ajuste
    xs = [m.probs(l, l * .8, liga='mx.liga_mx')['gol_1t_si'] for l in (.8, 1.2, 1.6, 2.0, 2.6)]
    assert xs == sorted(xs)


def test_la_ficha_aplica_el_ajuste_de_la_liga_y_el_tope_actua_sobre_la_probabilidad_ajustada():
    from qf.model import primer_tiempo as m
    sin, con = pm.filas_primer_tiempo(2.0, 1.6), pm.filas_primer_tiempo(2.0, 1.6, 'mx.liga_mx')
    esperada = m.probs(2.0, 1.6, liga='mx.liga_mx')['gol_1t_si']
    fila = [f for f in con if f['market'] == 'ht_goal']
    assert fila and fila[0]['prob'] == pytest.approx(esperada, abs=1e-3) and m.PROB_MIN_VALIDADA <= esperada <= m.PROB_MAX_VALIDADA
    assert all(f['prob'] <= m.PROB_MAX_VALIDADA for f in con + sin)


def test_el_modulo_generado_cubre_las_competiciones_con_los_dos_mercados():
    from qf.model import ajuste_1t_datos as d
    assert set(d.AJUSTE['pendiente']) == {'gol', 'ambos'} and all(0 < v < 1.5 for v in d.AJUSTE['pendiente'].values())
    assert 'mx.liga_mx' in d.AJUSTE['intercepto'] and 'eu.ucl' in d.AJUSTE['intercepto']
    assert all(set(v) == {'gol', 'ambos'} for v in d.AJUSTE['intercepto'].values())


def test_el_ajuste_recupera_el_desplazamiento_de_una_liga():
    import numpy as np
    import pandas as pd
    from qf.eval import ajuste_primer_tiempo as ap
    rng = np.random.default_rng(3)
    n = 2000
    p = rng.uniform(.5, .9, n)
    liga = np.where(np.arange(n) % 2, 'a', 'b')
    verdad = np.where(liga == 'a', p - .08, p)          # la liga «a» promete 8 puntos de más
    y = (rng.random(n) < verdad).astype(float)
    f = pd.DataFrame({'league_id': liga, 'p_gol': p, 'p_ambos': p * .6, 'y_gol': y, 'y_ambos': (rng.random(n) < verdad * .6).astype(float),
                      'kickoff_utc': pd.date_range('2025-01-01', periods=n, freq='6h', tz='UTC')})
    aj = ap.ajustar(f, min_filas=100)
    assert aj['intercepto']['a']['gol'] < aj['intercepto']['b']['gol'] - .15
    assert aj['meta']['ligas'] == 2 and aj['meta']['filas'] == n
    assert set(ap.ajustar(f.iloc[:50], min_filas=100)['intercepto']) == set()     # sin filas suficientes no se ajusta ninguna


def test_liga_de_partido_es_tolerante_a_filas_incompletas_o_sin_base(monkeypatch):
    monkeypatch.setattr(pm, 'query_one', lambda *a, **k: {'league_id': 'mx.liga_mx'})
    assert pm.liga_de_partido('m1') == 'mx.liga_mx'
    for raro in (None, {}, {'otra': 1}, {'league_id': None}):
        monkeypatch.setattr(pm, 'query_one', lambda *a, _r=raro, **k: _r)
        assert pm.liga_de_partido('m1') is None

    def roto(*a, **k):
        raise RuntimeError('sin base')
    monkeypatch.setattr(pm, 'query_one', roto)
    assert pm.liga_de_partido('m1') is None
