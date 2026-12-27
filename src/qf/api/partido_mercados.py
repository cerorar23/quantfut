"""
Lista de mercados de un partido (pestaña Pronósticos de la app).

Todo sale de (lambda, mu, rho). Desde el 2026-12-24 son las del mercado (Pinnacle sin margen, `publish.ancla_mercado`)
cuando la predicción las trae; si no, las del modelo, con las que `pricing` reproduce EXACTAMENTE lo que
el modelo guarda en `predictions.markets` (comprobado: diferencia 0,0 en 40
predicciones), y para las ligas solo sharp los saca del ajuste a Pinnacle del
pick. Córners y tarjetas usan la media esperada del mercado (`ancla_mercado.calcular_conteos`) y, sin ella, el modelo
estadístico; SOLO en sus líneas validadas
(`estadisticas_mercado.LINEAS_HABILITADAS`): cambiar líneas exige repetir su prueba.

No son picks sellados: es análisis. Lo que el usuario puede ver abierto sale de
`aplicar_acceso`; el resto va con candado y sin línea, selección, probabilidad,
cuota ni orden por probabilidad.
"""
from __future__ import annotations

import math
import time
from datetime import date, datetime, timedelta, timezone

from . import destacado_valor
from ..comercial import acceso_cupos
from ..db import query, query_one
from ..eval.clv import _settle_outcome
from ..model import estadisticas_mercado as em
from ..model import mercados_derivados as derivados
from ..model import primer_tiempo as modelo_1t
from ..model import pricing

NIVEL_ALTA, NIVEL_SOLIDA = .75, .60

# Orden canónico de las categorías (el de los candados, que no ordena por probabilidad).
GRUPOS = ('RESULTADO', 'DOBLE OPORTUNIDAD', 'EMPATE NO ACCIÓN', 'GOLES', 'GOLES DE EQUIPO',
          'AMBOS MARCAN', 'HÁNDICAP', 'ESPECIALES', '1ª MITAD', 'CÓRNERS', 'TARJETAS',
          'COMBINADAS', 'MULTIGOLES', '2ª MITAD')

LINEAS_GOLES = (1.5, 2.5, 3.5, 4.5)
LINEAS_EQUIPO = (0.5, 1.5)
MARCADORES = 5
# Opciones por debajo de esta probabilidad no se listan entre las complementarias (cuota > 33: ruido).
PROB_MIN_OPCION = .03


def nivel(prob: float) -> str:
    return 'alta' if prob >= NIVEL_ALTA else 'solida' if prob >= NIVEL_SOLIDA else 'moderada'


def _fmt(linea: float) -> str:
    return f'{linea:g}'.replace('.', ',')


def clave(market: str, selection: str, line) -> str:
    """Misma clave que usan los picks (market, selection, line) para casar fila y pick."""
    return f"{market}:{selection}:{None if line is None else float(line)}"


def _fila(grupo: str, titulo: str, market: str, selection: str, line, texto: str, prob: float,
          nota: str | None = None) -> dict:
    return {'id': clave(market, selection, line), 'grupo': grupo, 'titulo': titulo,
            'market': market, 'selection': selection, 'line': line, 'seleccion': texto,
            'prob': round(float(prob), 4), 'nivel': nivel(prob),
            'cuota': round(1.0 / prob, 2) if prob > 0 else None, 'cuota_tipo': 'justa',
            'nota': nota, 'locked': False}


def _mejor(par: dict[str, float]) -> tuple[str, float]:
    sel = max(par, key=lambda k: par[k])
    return sel, par[sel]


def filas_goles(lam: float, mu: float, rho: float, local: str, visitante: str):
    """Filas del modelo de goles y los marcadores más probables."""
    m = pricing.score_matrix(lam, mu, rho)
    filas: list[dict] = []
    nombre = {'home': local, 'away': visitante}

    p1x2 = pricing.market_1x2(m)
    sel, p = _mejor(p1x2)
    txt = {'home': f'Gana {local}', 'draw': 'Empate', 'away': f'Gana {visitante}'}[sel]
    filas.append(_fila('RESULTADO', 'Ganador del partido', 'h2h', sel, None, txt, p))

    sel, p = _mejor(pricing.market_double_chance(m))
    txt = {'1X': f'{local} o empate', 'X2': f'{visitante} o empate',
           '12': f'{local} o {visitante} (sin empate)'}[sel]
    filas.append(_fila('DOBLE OPORTUNIDAD', 'Doble oportunidad', 'double_chance', sel, None, txt, p))

    dnb = pricing.market_asian_handicap(m, 0.0)
    side, p = _mejor({'home': dnb['home'], 'away': dnb['away']})
    filas.append(_fila('EMPATE NO ACCIÓN', 'Empate no acción', 'spreads', side, 0.0,
                       f'{nombre[side]} gana (empate devuelve)', p))

    for ln in LINEAS_GOLES:
        t = pricing.market_totals(m, ln)
        sel, p = _mejor({'over': t['over'], 'under': t['under']})
        filas.append(_fila('GOLES', 'Goles totales', 'totals', sel, ln,
                           f"{'Más' if sel == 'over' else 'Menos'} de {_fmt(ln)} goles", p,
                           nota=f'Goles esperados: {lam + mu:.2f}'.replace('.', ',')))

    for side in ('home', 'away'):
        for ln in LINEAS_EQUIPO:
            t = pricing.market_team_total(m, ln, side)
            sel, p = _mejor({'over': t['over'], 'under': t['under']})
            esp = lam if side == 'home' else mu
            filas.append(_fila('GOLES DE EQUIPO', f'Goles de {nombre[side]}',
                               f'team_totals_{side}', sel, ln,
                               f"{'Más' if sel == 'over' else 'Menos'} de {_fmt(ln)} goles", p,
                               nota=f'Goles esperados: {esp:.2f}'.replace('.', ',')))

    sel, p = _mejor(pricing.market_btts(m))
    filas.append(_fila('AMBOS MARCAN', 'Ambos marcan', 'btts', sel, None,
                       'Marcan los dos' if sel == 'yes' else 'No marcan los dos', p))

    fav = 'home' if p1x2['home'] >= p1x2['away'] else 'away'
    dog = 'away' if fav == 'home' else 'home'
    for side, ln in ((fav, -1.0), (fav, -1.5), (dog, 1.5)):
        home_line = ln if side == 'home' else -ln
        p = pricing.market_asian_handicap(m, home_line)[side]
        filas.append(_fila('HÁNDICAP', 'Hándicap asiático', 'spreads', side, ln,
                           f"{nombre[side]} {'+' if ln > 0 else ''}{_fmt(ln)}", p,
                           nota=f'xG: {local} {lam:.2f} · {visitante} {mu:.2f}'.replace('.', ',')))

    nil = {'home': float(m[1:, 0].sum()), 'away': float(m[0, 1:].sum())}
    side, p = _mejor(nil)
    filas.append(_fila('ESPECIALES', 'Gana a cero', 'win_to_nil', side, None,
                       f'{nombre[side]} gana sin recibir gol', p))

    marcadores = [{'marcador': r['score'], 'prob': round(r['prob'], 4)}
                  for r in pricing.market_correct_score(m, MARCADORES)]
    return filas, marcadores


def filas_complementarias(lam: float, mu: float, rho: float, local: str, visitante: str,
                          ya: set[str]) -> list[dict]:
    """
    Opciones de los mercados de goles que `filas_goles` NO lista: `filas_goles` enseña solo el lado más
    probable de cada mercado, así que el otro lado (p. ej. «Menos de 1,5» cuando lo probable es «Más») y los
    otros resultados del 1X2 no podían ser nunca el destacado. Solo la web (`construir(web=True)`) las añade:
    la regla del destacado es «de TODOS los mercados del partido, la mayor probabilidad con cuota >= 1,20 y
    probabilidad >= 75 %» (titular, 5-nov-2026; antes 2-nov: la mayor probabilidad con cuota >= 1,40). Córners, tarjetas y 1ª mitad siguen con sus líneas validadas (no se añade
    ninguna sin prueba histórica). Se descartan las opciones por debajo de `PROB_MIN_OPCION` y las ya listadas.
    """
    m = pricing.score_matrix(lam, mu, rho)
    nombre = {'home': local, 'away': visitante}
    nuevas: list[dict] = []

    def anadir(*args, **kw) -> None:
        f = _fila(*args, **kw)
        if f['prob'] >= PROB_MIN_OPCION and f['id'] not in ya:
            ya.add(f['id'])
            nuevas.append(f)

    p1x2 = pricing.market_1x2(m)
    txt = {'home': f'Gana {local}', 'draw': 'Empate', 'away': f'Gana {visitante}'}
    for sel, p in p1x2.items():
        anadir('RESULTADO', 'Ganador del partido', 'h2h', sel, None, txt[sel], p)

    txt_dc = {'1X': f'{local} o empate', 'X2': f'{visitante} o empate', '12': f'{local} o {visitante} (sin empate)'}
    for sel, p in pricing.market_double_chance(m).items():
        anadir('DOBLE OPORTUNIDAD', 'Doble oportunidad', 'double_chance', sel, None, txt_dc[sel], p)

    dnb = pricing.market_asian_handicap(m, 0.0)
    for side in ('home', 'away'):
        anadir('EMPATE NO ACCIÓN', 'Empate no acción', 'spreads', side, 0.0,
               f'{nombre[side]} gana (empate devuelve)', dnb[side])

    for ln in LINEAS_GOLES:
        t = pricing.market_totals(m, ln)
        for sel in ('over', 'under'):
            anadir('GOLES', 'Goles totales', 'totals', sel, ln,
                   f"{'Más' if sel == 'over' else 'Menos'} de {_fmt(ln)} goles", t[sel],
                   nota=f'Goles esperados: {lam + mu:.2f}'.replace('.', ','))

    for side in ('home', 'away'):
        for ln in LINEAS_EQUIPO:
            t = pricing.market_team_total(m, ln, side)
            esp = lam if side == 'home' else mu
            for sel in ('over', 'under'):
                anadir('GOLES DE EQUIPO', f'Goles de {nombre[side]}', f'team_totals_{side}', sel, ln,
                       f"{'Más' if sel == 'over' else 'Menos'} de {_fmt(ln)} goles", t[sel],
                       nota=f'Goles esperados: {esp:.2f}'.replace('.', ','))

    btts = pricing.market_btts(m)
    for sel in ('yes', 'no'):
        anadir('AMBOS MARCAN', 'Ambos marcan', 'btts', sel, None,
               'Marcan los dos' if sel == 'yes' else 'No marcan los dos', btts[sel])

    fav = 'home' if p1x2['home'] >= p1x2['away'] else 'away'
    dog = 'away' if fav == 'home' else 'home'
    for side, ln in ((fav, -1.0), (fav, -1.5), (dog, 1.0), (dog, 1.5)):
        home_line = ln if side == 'home' else -ln
        p = pricing.market_asian_handicap(m, home_line)[side]
        anadir('HÁNDICAP', 'Hándicap asiático', 'spreads', side, ln,
               f"{nombre[side]} {'+' if ln > 0 else ''}{_fmt(ln)}", p,
               nota=f'xG: {local} {lam:.2f} · {visitante} {mu:.2f}'.replace('.', ','))

    nil = {'home': float(m[1:, 0].sum()), 'away': float(m[0, 1:].sum())}
    for side, p in nil.items():
        anadir('ESPECIALES', 'Gana a cero', 'win_to_nil', side, None, f'{nombre[side]} gana sin recibir gol', p)
    return nuevas


def filas_derivadas(lam: float, mu: float, rho: float, local: str, visitante: str) -> list[dict]:
    """Rangos de goles, combinadas y 2ª mitad (`model.mercados_derivados`): solo con lambdas del mercado, que es como se midieron."""
    equipo = {'home': local, 'away': visitante}
    resultado = {'1X': f'{local} o empate', 'X2': f'{visitante} o empate', '12': f'{local} o {visitante} (sin empate)',
                 'home': f'Gana {local}'}
    filas = []
    for o, p in derivados.opciones(lam, mu, rho):
        if o.market.startswith('multigoles'):
            lado = o.market.removeprefix('multigoles').lstrip('_')
            lo, hi = o.selection.split('-')
            grupo, titulo, texto = 'MULTIGOLES', f'Goles de {equipo[lado]}' if lado else 'Rango de goles', f'Entre {lo} y {hi} goles'
        elif o.market in ('dc_totals', 'h2h_totals'):
            res, sentido = o.selection.split('_')
            grupo, titulo = 'COMBINADAS', 'Resultado y goles'
            texto = f"{resultado[res]} y {'más' if sentido == 'over' else 'menos'} de {_fmt(o.line)} goles"
        else:
            grupo = '2ª MITAD'
            titulo, texto = {'goals_2h': ('Gol en la 2ª mitad', 'Habrá gol en la 2ª mitad'),
                             'home_2h': ('Marca en la 2ª mitad', f'{local} marca en la 2ª mitad'),
                             'away_2h': ('Marca en la 2ª mitad', f'{visitante} marca en la 2ª mitad'),
                             'goal_both_halves': ('Gol en las dos mitades', 'Habrá gol en las dos mitades')}[o.market]
        filas.append(_fila(grupo, titulo, o.market, o.selection, o.line, texto, p))
    return filas


def liga_de_partido(match_id: str) -> str | None:
    """Competición del partido: la columna `league_id` (el prefijo del `match_id` no siempre coincide). None si no se puede saber."""
    try:
        fila = query_one('SELECT league_id FROM matches WHERE match_id=%s', (match_id,))
    except Exception:  # noqa: BLE001 - sin base no hay ajuste por liga, no se cae el detalle
        return None
    liga = fila.get('league_id') if isinstance(fila, dict) else None
    return liga if isinstance(liga, str) else None


def filas_primer_tiempo(lam: float, mu: float, liga: str | None = None) -> list[dict]:
    """
    1ª mitad: SOLO los dos mercados que pasaron la prueba histórica y solo por el lado
    y en el tramo medido (`model/primer_tiempo`): «ambos anotan 1T: no» y «gol en 1T: sí».
    Si la probabilidad cae fuera de lo medido no se publica nada. Con `liga`, las probabilidades llevan el ajuste por competición.
    """
    p = modelo_1t.probs(lam, mu, liga=liga)
    lo, hi = modelo_1t.PROB_MIN_VALIDADA, modelo_1t.PROB_MAX_VALIDADA
    filas: list[dict] = []
    no_ambos = 1 - p['ambos_1t_si']
    if lo <= no_ambos <= hi:
        filas.append(_fila('1ª MITAD', 'Ambos anotan en el 1er tiempo', 'ht_btts', 'no', None,
                           'No marcan los dos en el 1T', no_ambos))
    if lo <= p['gol_1t_si'] <= hi:
        filas.append(_fila('1ª MITAD', 'Gol en el 1er tiempo', 'ht_goal', 'yes', None,
                           'Habrá gol en el 1T', p['gol_1t_si']))
    return filas


def filas_estadisticas(corners: tuple[float, float] | None,
                       tarjetas: tuple[float, float] | None, medias: dict[str, float] | None = None) -> list[dict]:
    """Córners y tarjetas: solo las líneas validadas, por el lado que validó. `medias` (`medias_mercado`) manda sobre el modelo."""
    filas: list[dict] = []
    for mercado, lam, grupo, cosa in (('corners', corners, 'CÓRNERS', 'córners'),
                                      ('cards', tarjetas, 'TARJETAS', 'tarjetas')):
        media = (medias or {}).get(mercado)
        if media is None:
            if lam is None:
                continue
            media = lam[0] + lam[1]
        for lado, ln in em.LINEAS_HABILITADAS[mercado]:
            p = em.prob_total(media, em.PARAMETROS[mercado]['phi'], ln)[lado]
            filas.append(_fila(grupo, f'{cosa.capitalize()} totales', mercado, lado, ln,
                               f"{'Más' if lado == 'over' else 'Menos'} de {_fmt(ln)} {cosa}", p,
                               nota=f'Media esperada: {media:.1f}'.replace('.', ',')))
    return filas


GRUPO_DE_MERCADO = {'h2h': 'RESULTADO', 'double_chance': 'DOBLE OPORTUNIDAD', 'totals': 'GOLES',
                    'team_totals_home': 'GOLES DE EQUIPO', 'team_totals_away': 'GOLES DE EQUIPO',
                    'btts': 'AMBOS MARCAN', 'spreads': 'HÁNDICAP', 'win_to_nil': 'ESPECIALES',
                    'ht_btts': '1ª MITAD', 'ht_goal': '1ª MITAD', 'corners': 'CÓRNERS',
                    'corners_home': 'CÓRNERS', 'corners_away': 'CÓRNERS', 'cards': 'TARJETAS'}


# --- cuota real de las casas (web) ------------------------------------------------------------

MERCADOS_CON_CUOTA = ('h2h', 'double_chance', 'totals', 'team_totals_home', 'team_totals_away', 'btts', 'spreads',
                      'corners', 'cards')
EDAD_MAX_CUOTA = '6 hours'     # la misma que la escalera (`escalera.MAX_EDAD_PRECIO`)
_CASAS = {'bet365': 'bet365', 'betano': 'Betano', '1xbet': '1xBet', 'william_hill': 'William Hill',
          '888sport': '888sport', 'betway': 'Betway', 'betsson': 'Betsson', 'coolbet': 'Coolbet',
          'coderemx': 'Codere MX', 'codere': 'Codere', 'strendus': 'Strendus', 'marcaapuestas': 'Marca Apuestas',
          'sportium': 'Sportium', 'sofascore': 'SofaScore (ref.)', 'bovada': 'Bovada', 'betonlineag': 'BetOnline', 'bookmaker_eu': 'Bookmaker',
          'heritage': 'Heritage', 'jazzsports': 'Jazz Sports', 'pinnacle': 'Pinnacle', 'betmgm': 'BetMGM',
          'draftkings': 'DraftKings', 'hardrock': 'Hard Rock Bet', 'betrivers': 'BetRivers', 'betparx': 'betPARX',
          'ballybet': 'Bally Bet', 'superbet_ro': 'Superbet', 'eplay24': 'E-Play24', 'thescorebet': 'theScore Bet'}


def nombre_casa(casa) -> str | None:
    """Nombre para mostrar de una casa (admite el alias de PropLine); None si no hay casa."""
    if not casa:
        return None
    from ..publish.picks import canonical_book
    k = canonical_book(str(casa))
    return _CASAS.get(k) or k.replace('_', ' ').title()


def cuotas_casas(match_id: str, con_respaldo: bool = True, *,
                 incluir_sharpapi: bool = False) -> dict[str, tuple[float, str, datetime]]:
    """
    Mejor cuota de las casas de los suscriptores (`settings.soft_books`; Pinnacle es la referencia, no una casa
    donde apostar) para cada mercado, lado y línea: `clave -> (cuota, casa, hora de captura)`.
    Última cotización de cada casa hasta el saque inicial (o ahora, si el partido no ha empezado) y con menos de
    `EDAD_MAX_CUOTA` de antigüedad: para un partido terminado es la cuota de justo antes de empezar, así que el
    historial no cambia cuando pasa el tiempo. Empate de precio: gana la casa de nombre menor (reproducible).
    Sin cuota (1ª mitad, gana a cero, ligas sin PropLine) no hay entrada.
    """
    from ..config import settings
    from ..publish.picks import canonical_book
    mercados = ','.join(f"'{m}'" for m in MERCADOS_CON_CUOTA)
    rows = query(f"""WITH t AS (SELECT LEAST(now(), kickoff_utc) AS hasta FROM matches WHERE match_id=%s)
                     SELECT DISTINCT ON (o.bookmaker,o.market,o.selection,o.line)
                            o.bookmaker,o.market,o.selection,o.line,o.price,o.captured_at
                     FROM odds_snapshots o, t
                     WHERE o.match_id=%s AND o.source='propline' AND o.market IN ({mercados}) AND o.price>1
                       AND o.captured_at<=t.hasta AND o.captured_at>=t.hasta-interval '{EDAD_MAX_CUOTA}'
                     ORDER BY o.bookmaker,o.market,o.selection,o.line,o.captured_at DESC""", (match_id, match_id))
    mejores: dict[str, tuple[float, str, datetime]] = {}
    for r in rows:
        casa = canonical_book(r['bookmaker'])
        if casa not in settings.soft_books:
            continue
        k = clave(r['market'], r['selection'], None if r['line'] is None else float(r['line']) + 0.0)
        cand = (float(r['price']), casa, r['captured_at'])
        actual = mejores.get(k)
        if actual is None or (-cand[0], cand[1]) < (-actual[0], actual[1]):
            mejores[k] = cand
    return _con_respaldo(match_id, mejores, incluir_sharpapi=incluir_sharpapi) if con_respaldo else mejores


def _con_respaldo(match_id: str, mejores: dict, *, incluir_sharpapi=False) -> dict:
    """Respaldo de cuotas de fútbol (decisión del titular, 9-nov-2026): PropLine siempre gana y el respaldo
    (The Odds API y, si no, SportsAPIPro; `ingest/cuotas_respaldo_futbol.py`) solo rellena las claves que PropLine
    no trajo. Solo lee un JSON en disco; nunca lanza ni gasta créditos."""
    try:
        from ..config import settings
        from ..ingest import cuotas_respaldo_futbol as rf
        from ..publish.picks import canonical_book
        entradas = rf.leer_cache(rf.ruta_cache())
        if match_id not in entradas and not (incluir_sharpapi and match_id + rf.csh.SUFIJO in entradas):
            return mejores
        hasta = query("SELECT LEAST(now(), kickoff_utc) AS hasta FROM matches WHERE match_id=%s", (match_id,))
        if not hasta:
            return mejores
        extra = rf.cuotas_de_cache(entradas, match_id, hasta[0]['hasta'], settings.soft_books, canonical_book,
                                 incluir_sharpapi=incluir_sharpapi)
        return {**extra, **mejores}
    except Exception:  # noqa: BLE001 — una caché rota no puede romper la ficha del partido
        return mejores


def con_cuotas_casas(filas: list[dict], cuotas: dict[str, tuple[float, str, datetime]]) -> list[dict]:
    """La cuota de la fila pasa a ser la de la mejor casa, con su nombre; sin cuota de casa queda la del modelo."""
    out = []
    for f in filas:
        q = cuotas.get(f['id'])
        if q:
            f = dict(f, cuota=round(q[0], 2), cuota_tipo='casa', casa=nombre_casa(q[1]),
                     cuota_hora=q[2].isoformat() if hasattr(q[2], 'isoformat') else None)
        out.append(f)
    return out


def solo_candados(bloqueados: list[dict]) -> dict | None:
    """
    Partido sin modelo de goles (no hay lista completa que construir) pero con pronósticos VIP
    reales: se avisan SOLO con su categoría, igual que los candados de `aplicar_acceso`. Sin
    marcadores (no hay modelo que los calcule) y marcado `sin_modelo` para que la app no
    prometa lo que ni un VIP vería.
    """
    filas = [{'id': str(p.get('pick_key') or p.get('match_id')), 'grupo': GRUPO_DE_MERCADO[p['market']],
              'locked': True} for p in bloqueados if p.get('market') in GRUPO_DE_MERCADO]
    if not filas:
        return None
    filas.sort(key=lambda f: GRUPOS.index(f['grupo']))
    return {'filas': filas, 'marcadores': None, 'abiertas': 0, 'total': len(filas), 'sin_modelo': True}


def _prob_pick(pick: dict | None) -> float | None:
    try:
        p = float((pick or {})['prob'])
    except (KeyError, TypeError, ValueError):
        return None
    return p if math.isfinite(p) and 0 < p < 1 else None


def _con_pick(f: dict, pick: dict | None) -> dict:
    """Fila abierta con la probabilidad sellada y la cuota publicada del pick, si las trae."""
    prob = _prob_pick(pick)
    if prob is not None:
        f['prob'], f['nivel'], f['cuota'] = round(prob, 4), nivel(prob), round(1.0 / prob, 2)
    price = (pick or {}).get('ref_price', (pick or {}).get('price'))
    if isinstance(price, (int, float)) and price > 1:
        f['cuota'], f['cuota_tipo'] = round(float(price), 2), 'publicada'
        f['casa'] = nombre_casa((pick or {}).get('ref_book'))
        f['oportunidad'] = f['prob'] * float(price) > 1.02
    return f


_TITULO_DE_MERCADO = {'h2h': 'Ganador del partido', 'double_chance': 'Doble oportunidad',
                      'totals': 'Goles totales', 'team_totals_home': 'Goles del local',
                      'team_totals_away': 'Goles del visitante', 'btts': 'Ambos marcan',
                      'spreads': 'Hándicap asiático', 'win_to_nil': 'Gana a cero',
                      'ht_btts': 'Ambos anotan en el 1er tiempo', 'ht_goal': 'Gol en el 1er tiempo',
                      'corners': 'Córners totales', 'corners_home': 'Córners del local',
                      'corners_away': 'Córners del visitante', 'cards': 'Tarjetas totales'}


def _fila_de_pick(pick: dict) -> dict | None:
    """Fila para un pick abierto que el análisis no lista (otro lado u otra línea)."""
    market, prob = pick.get('market'), _prob_pick(pick)
    if market not in GRUPO_DE_MERCADO or prob is None:
        return None
    line = None if pick.get('line') is None else float(pick['line'])
    grupo = 'EMPATE NO ACCIÓN' if market == 'spreads' and line == 0 else GRUPO_DE_MERCADO[market]
    titulo = 'Empate no acción' if grupo == 'EMPATE NO ACCIÓN' else _TITULO_DE_MERCADO[market]
    return _fila(grupo, titulo, market, str(pick.get('selection')), line,
                 str(pick.get('texto') or ''), prob)


def aplicar_acceso(filas: list[dict], marcadores: list[dict], abiertas: dict[str, dict],
                   plus: bool, gratis: frozenset[str] | set[str] = frozenset()) -> tuple[list[dict], list[dict] | None]:
    """
    `gratis` = ids de fila que el cupo del deporte abre sin VIP (`acceso_cupos`, menú /control/cupos): salen
    abiertas como con VIP, pero no regalan los marcadores.
    `abiertas` = picks que el usuario ya puede ver, por clave. Con VIP se ve todo. Un partido
    con un pronóstico abierto (gratis o desbloqueado) enseña además sus marcadores más
    probables (decisión del titular, 2026-10-13): todo lo del pronóstico va abierto; los demás
    mercados siguen siendo VIP.
    Las filas sin acceso salen con candado y SOLO su categoría: sin línea, selección,
    probabilidad, nivel ni cuota, y en orden canónico (el orden por probabilidad
    filtraría cuál es más probable). Las abiertas llevan la cuota publicada del pick.

    Una fila que es un pick abierto enseña la probabilidad SELLADA del pick, no la del
    análisis: la misma selección no puede salir con dos porcentajes en la misma pantalla
    (auditoría 2026-10-25: 76 % en el destacado y 79 % en la lista). Y un pick abierto
    cuyo lado no es el más probable del análisis («Barcelona o empate» cuando la lista da
    «Barcelona o Real Madrid») no desaparece: se añade como fila propia.
    """
    abiertas_f, cerradas = [], []
    usadas: set[str] = set()
    for f in filas:
        pick = abiertas.get(f['id'])
        if plus or pick is not None or f['id'] in gratis:
            f = _con_pick(dict(f), pick)
            if pick is not None:
                usadas.add(f['id'])
            abiertas_f.append(f)
        else:
            cerradas.append({'id': f['id'], 'grupo': f['grupo'], 'locked': True})
    for key, pick in abiertas.items():
        if key not in usadas and (fila := _fila_de_pick(pick)) is not None:
            abiertas_f.append(_con_pick(fila, pick))
    abiertas_f.sort(key=lambda f: -f['prob'])
    cerradas.sort(key=lambda f: GRUPOS.index(f['grupo']) if f['grupo'] in GRUPOS else len(GRUPOS))
    return abiertas_f + cerradas, (marcadores if plus or abiertas else None)


# --- acceso de la WEB (independiente del de la app) -----------------------------------------

# Destacado «probabilidad máxima segura» (titular, 2026-11-05; el valor esperado del mismo día bajó el acierto visible): cuota de
# referencia >= 1,20, probabilidad >= 75 % y gana la mayor probabilidad (`destacado_valor`). Sin tope de cuota: viaja como null en `rango`.
RANGO_DESTACADO = (destacado_valor.CUOTA_MIN, None)
CUOTA_REAL = ('casa', 'publicada')      # `cuota_tipo` de una cuota que paga una casa (la otra es 'justa', del modelo)


def en_rango_destacado(cuota) -> bool:
    return bool(cuota) and cuota >= RANGO_DESTACADO[0] and (RANGO_DESTACADO[1] is None or cuota <= RANGO_DESTACADO[1])


def precio_referencia(fila: dict) -> float | None:
    """Cuota de referencia de una fila: la de la casa si la hay; la del modelo es 1/prob exacta (la `cuota` va redondeada)."""
    if fila.get('cuota_tipo') in CUOTA_REAL:
        return fila.get('cuota')
    prob = fila.get('prob')
    return 1 / prob if isinstance(prob, (int, float)) and prob > 0 else None


GRATIS_WEB = 3                   # mercados abiertos para quien no tiene VIP


def gratis_app(filas: list[dict], limite: int | None) -> set[str]:
    """Ids que el cupo de la app abre sin VIP: los `limite` de mayor probabilidad (None = todos)."""
    orden = sorted(filas, key=lambda f: (-f['prob'], f['id']))
    return {f['id'] for f in (orden if limite is None else orden[:limite])}


def aplicar_acceso_web(filas: list[dict], marcadores: list[dict], abiertas: dict[str, dict], plus: bool,
                       gratis: int | None = GRATIS_WEB,
                       destacado_abierto: bool = True) -> tuple[list[dict], list[dict] | None, dict | None]:
    """
    `gratis` y `destacado_abierto` vienen del cupo del deporte (`acceso_cupos`, menú /control/cupos): cuántos mercados
    se abren sin VIP (None = todos) y si el destacado de este partido es de los gratis del día. Un destacado con candado
    no cuenta entre los gratis: se abren los `gratis` siguientes.
    Regla de la web (decisión del titular, 2026-10-28), distinta de la de la app:
    - Destacado: de TODOS los mercados del partido, también los que sin VIP salen con candado, el de mayor
      probabilidad (`destacado_valor`) entre los de cuota >= 1,20 y probabilidad >= 75 %. Abierto y gratis.
    - Gratis: el destacado y los siguientes de mayor probabilidad que pasan ese filtro hasta sumar `GRATIS_WEB`;
      si el filtro no da para tanto, se completa con los más probables.
    - El resto sigue con candado (solo categoría) y los picks sellados ya abiertos se conservan.
    Con VIP todo va abierto. Los marcadores no se regalan por esto: solo con VIP o con un pick abierto.
    """
    efectivas = {f['id']: _con_pick(dict(f), abiertas.get(f['id'])) for f in filas}
    # Con cuotas reales en el partido, solo cuentan las opciones que una casa cotiza: el precio del modelo (1/prob) es
    # una cuota justa sin margen que ninguna casa paga y no se puede comparar con la de una casa (titular, 2-nov-2026).
    hay_casa = any(f.get('cuota_tipo') in CUOTA_REAL for f in efectivas.values())
    # Los derivados no los cotiza ninguna casa que leamos: no compiten por el destacado ni por los mercados gratis.
    candidatas = [f for f in efectivas.values() if (f.get('cuota_tipo') in CUOTA_REAL if hay_casa
                                                    else f.get('market') not in derivados.MERCADOS)]
    ganador = destacado_valor.elegir_destacado(candidatas, prob='prob', precio=precio_referencia)
    validas = sorted((f for f in candidatas if destacado_valor.cumple_filtro(f.get('prob'), precio_referencia(f))),
                     key=lambda f: -f['prob'])
    vetada = ganador['id'] if ganador and not destacado_abierto else None
    elegidas = ([ganador['id']] if ganador and destacado_abierto else []) + [f['id'] for f in validas if not ganador or f['id'] != ganador['id']]
    tope = len(efectivas) if gratis is None else gratis
    elegidas = elegidas[:tope]
    if len(elegidas) < tope:
        resto = sorted((f for f in efectivas.values() if f['id'] not in elegidas and f['id'] != vetada),
                       key=lambda f: (f.get('market') in derivados.MERCADOS, -f['prob']))
        elegidas += [f['id'] for f in resto[:tope - len(elegidas)]]
    gratis = {key: abiertas.get(key) or {} for key in elegidas}
    filas_out, marcadores_out = aplicar_acceso(filas, marcadores, {**abiertas, **{k: v for k, v in gratis.items() if k not in abiertas}}, plus)
    destacado = None
    if ganador:
        destacado = dict(efectivas[ganador['id']], destacado=True, locked=False)
        pick = abiertas.get(destacado['id'])
        if pick and pick.get('pick_key'):
            destacado['pick_key'] = pick['pick_key']
        for fila in filas_out:
            if fila['id'] == destacado['id']:
                fila['destacado'] = True
    return filas_out, (marcadores if plus or abiertas else None), destacado


# --- resultado de cada mercado (estado Acertó / Falló / Devolución) --------------------------

def _entero(v) -> int | None:
    return None if v is None else int(v)


def resultado_fila(fila: dict, partido: dict) -> str | None:
    """
    'win' | 'loss' | 'push' de una fila contra el resultado del partido, o None si falta el dato.
    Marcador, doble oportunidad, ambos marcan, totales, hándicap y empate no acción reutilizan la
    liquidación de los picks (`eval.clv`); gana a cero, 1ª mitad, córners y tarjetas se liquidan
    aquí con la misma regla que la escalera (tarjetas = amarillas + rojas, rojas nulas = 0).
    """
    market, sel = fila.get('market'), fila.get('selection')
    line = None if fila.get('line') is None else float(fila['line'])
    hg, ag = _entero(partido.get('home_goals')), _entero(partido.get('away_goals'))

    def contra_linea(total: int) -> str:
        if total == line:
            return 'push'
        return 'win' if (total > line) == (sel == 'over') else 'loss'

    try:
        if market == 'corners' or market == 'cards':
            if market == 'corners':
                lado = (partido.get('home_corners'), partido.get('away_corners'))
                total = None if None in lado else int(lado[0]) + int(lado[1])
            else:
                amarillas = (partido.get('home_yellow'), partido.get('away_yellow'))
                total = None if None in amarillas else sum(int(x or 0) for x in (
                    *amarillas, partido.get('home_red'), partido.get('away_red')))
            return None if total is None or line is None else contra_linea(total)
        if hg is None or ag is None:
            return None
        if market == 'win_to_nil':
            gana = hg > ag and ag == 0 if sel == 'home' else ag > hg and hg == 0
            return 'win' if gana else 'loss'
        if market in ('ht_btts', 'ht_goal'):
            h1, a1 = _entero(partido.get('home_goals_ht')), _entero(partido.get('away_goals_ht'))
            if h1 is None or a1 is None:
                return None
            hecho = (h1 > 0 and a1 > 0) if market == 'ht_btts' else h1 + a1 > 0
            return 'win' if hecho == (sel == 'yes') else 'loss'
        if market in derivados.MERCADOS:
            return derivados.liquidar(derivados.Opcion(market, str(sel), line), hg, ag,
                                      _entero(partido.get('home_goals_ht')), _entero(partido.get('away_goals_ht')))
        outcome = _settle_outcome(market, str(sel), line, hg, ag)[0]
    except (ValueError, KeyError, TypeError):
        return None
    return outcome if outcome in ('win', 'loss', 'push') else None


def datos_partido(match_id: str) -> dict | None:
    """Resultado del partido si ya terminó; None si no (entonces ninguna fila lleva resultado)."""
    rows = query("SELECT status, home_goals, away_goals, home_goals_ht, away_goals_ht, home_corners, "
                 "away_corners, home_yellow, away_yellow, home_red, away_red FROM matches "
                 "WHERE match_id=%s", (match_id,))
    row = rows[0] if rows else None
    return row if row and row.get('status') == 'finished' and row.get('home_goals') is not None else None


def con_resultados(filas: list[dict], partido: dict | None) -> list[dict]:
    """Añade `resultado` a las filas abiertas de un partido terminado. Las bloqueadas no cambian:
    su contenido (y por tanto su acierto) sigue reservado."""
    if not partido or partido.get('status') != 'finished':
        return filas
    out = []
    for f in filas:
        r = None if f.get('locked') else resultado_fila(f, partido)
        out.append(dict(f, resultado=r) if r else f)
    return out


# --- fuentes de lambdas ---------------------------------------------------------------------

class Lambdas(tuple):
    """(lambda, mu, rho) que además dice de dónde sale: 'mercado' o 'modelo'."""
    fuente: str

    def __new__(cls, valores, fuente: str):
        self = super().__new__(cls, valores)
        self.fuente = fuente
        return self


def lambdas_goles(match_id: str) -> Lambdas | None:
    """El ancla de mercado guardada con la predicción (`publish.ancla_mercado`); sin ella, la predicción propia; y si la liga
    no tiene modelo o este no conoce a alguno de los equipos (`both_teams_known=false`), el ancla guardada con su destacado
    (`destacado_mercado`, db/124) o, si falta, el ajuste a Pinnacle del pick."""
    from ..publish import ancla_mercado
    row = query_one("SELECT home_lambda, away_lambda, rho, "
                    "data_completeness->>'both_teams_known' AS conocido, data_completeness->'ancla_mercado' AS ancla "
                    f'FROM predictions WHERE match_id=%s ORDER BY {ancla_mercado.ORDEN_SQL} LIMIT 1', (match_id,))
    ancla = ancla_mercado.leer(row.get('ancla')) if row else None
    if ancla:
        return Lambdas((ancla['lambda'], ancla['mu'], ancla['rho']), 'mercado')
    fuente = 'modelo'
    if row and str(row.get('conocido')).lower() != 'false':
        vals = (float(row['home_lambda']), float(row['away_lambda']), float(row['rho'] or 0))
    else:
        row = query_one('SELECT ancla FROM destacado_mercado WHERE match_id=%s', (match_id,))
        ancla = ancla_mercado.leer(row.get('ancla')) if row else None
        if ancla:
            return Lambdas((ancla['lambda'], ancla['mu'], ancla['rho']), 'mercado')
        row = query_one('SELECT fit FROM alta_prob_picks WHERE match_id=%s AND fit IS NOT NULL '
                        'ORDER BY decided_at DESC LIMIT 1', (match_id,))
        fit = row['fit'] if row else None
        fuente = 'mercado'
        try:
            vals = (float(fit['lambda']), float(fit['mu']), float(fit.get('rho') or 0))
        except (TypeError, KeyError, ValueError, AttributeError):
            return None
    ok = all(math.isfinite(v) and abs(v) < 10 for v in vals) and vals[0] > 0 and vals[1] > 0
    return Lambdas(vals, fuente) if ok else None


_TTL = 3600.0
_acc: dict[tuple, tuple[float, object]] = {}


def _acumulador(liga: str, mercado: str, corte: datetime | None = None):
    """Estado anterior al corte, reutilizable por hora sin admitir datos posteriores."""
    corte = (corte or datetime.now(timezone.utc)).replace(minute=0, second=0, microsecond=0)
    clave_ = (liga, mercado, corte.isoformat())
    hit = _acc.get(clave_)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    from ..publish import escalera_datos
    acc = escalera_datos.Modelos(corte).de(liga, mercado)
    if len(_acc) >= 512:
        _acc.clear()
    _acc[clave_] = (time.monotonic(), acc)
    return acc


def lambdas_estadisticas(match_id: str) -> tuple[tuple[float, float] | None, tuple[float, float] | None]:
    """(córners, tarjetas) esperados por equipo; None si el modelo no tiene datos suficientes."""
    m = query_one('SELECT league_id, kickoff_utc, home_team_id, away_team_id, referee '
                  'FROM matches WHERE match_id=%s', (match_id,))
    if not m:
        return None, None
    out = []
    for mercado in ('corners', 'cards'):
        try:
            corte = min(datetime.now(timezone.utc), m['kickoff_utc'])
            acc = _acumulador(m['league_id'], mercado, corte)
            out.append(acc.lambdas(m['kickoff_utc'], m['home_team_id'], m['away_team_id'],
                                   m['referee']) if acc else None)
        except Exception:  # noqa: BLE001 - un fallo del modelo estadístico no tumba el detalle
            out.append(None)
    return out[0], out[1]


def medias_mercado(match_id: str) -> dict[str, float]:
    """Medias de córners y tarjetas del mercado guardadas con la predicción más reciente que las traiga (o con el destacado
    de un partido sin modelo)."""
    from ..publish import ancla_mercado
    row = query_one("SELECT data_completeness->'ancla_conteos' AS conteos FROM predictions WHERE match_id=%s "
                    "AND data_completeness ? 'ancla_conteos' ORDER BY generated_at DESC LIMIT 1", (match_id,))
    row = row or query_one('SELECT conteos FROM destacado_mercado WHERE match_id=%s', (match_id,))
    return ancla_mercado.leer_conteos(row.get('conteos')) if row else {}


_gratis_dia: dict[tuple, tuple[float, set[str]]] = {}


def destacados_gratis_del_dia(kickoff: datetime, limite: int) -> set[str]:
    """Partidos del día (de México) de `kickoff` cuyo destacado sellado va abierto sin VIP: los `limite` de mayor
    probabilidad. Solo cuentan destacados ya congelados antes del inicio (`publish.destacado_web`)."""
    from ..publish.ventana import MEXICO
    dia = kickoff.astimezone(MEXICO).date()
    ahora = time.monotonic()
    hit = _gratis_dia.get((dia, limite))
    if hit and ahora - hit[0] < 60.0:
        return hit[1]
    inicio = datetime(dia.year, dia.month, dia.day, tzinfo=MEXICO)
    filas = query("""(SELECT DISTINCT ON (p.match_id) p.match_id,
               p.data_completeness->'web_destacado'->'fila'->>'prob' AS prob
        FROM predictions p JOIN matches m USING(match_id)
        WHERE m.kickoff_utc >= %s AND m.kickoff_utc < %s AND p.generated_at < m.kickoff_utc
          AND jsonb_typeof(p.data_completeness->'web_destacado'->'fila')='object'
        ORDER BY p.match_id, p.generated_at, p.prediction_id)
        UNION ALL
        SELECT d.match_id, d.web_destacado->'fila'->>'prob'
        FROM destacado_mercado d JOIN matches m USING(match_id)
        WHERE m.kickoff_utc >= %s AND m.kickoff_utc < %s AND d.decided_at < m.kickoff_utc
          AND jsonb_typeof(d.web_destacado->'fila')='object'""", (inicio, inicio + timedelta(days=1)) * 2)
    candidatos = []
    for f in filas:
        try:
            candidatos.append((f['match_id'], float(f['prob'])))
        except (TypeError, ValueError):
            continue
    abiertos = acceso_cupos.abiertos_del_dia(candidatos, limite) or set()
    _gratis_dia[(dia, limite)] = (ahora, abiertos)
    return abiertos


def _candado_destacado(filas: list[dict], destacado: dict) -> tuple[list[dict], dict]:
    """El destacado de un partido que no entra en el cupo del día: solo categoría, también en la lista."""
    candado = {'id': destacado['id'], 'grupo': destacado.get('grupo'), 'locked': True, 'destacado': True}
    return [dict(candado) if f['id'] == destacado['id'] else f for f in filas], candado


def construir(match_id: str, local: str, visitante: str, abiertas: dict[str, dict],
              plus: bool, web: bool = False, kickoff: datetime | None = None) -> dict | None:
    """Lista completa del partido con el acceso ya aplicado; None si no hay modelo de goles.

    `web=True` aplica la regla de la web (`aplicar_acceso_web`); la app sigue con `aplicar_acceso`. Cuántos mercados
    y destacados van gratis lo dice el cupo de fútbol de cada cliente (`acceso_cupos`, menú /control/cupos)."""
    cupo = acceso_cupos.cupo('futbol', 'web' if web else 'app')
    lam = lambdas_goles(match_id)
    if lam is None:
        return None
    filas, marcadores = filas_goles(*lam, local, visitante)
    filas += filas_primer_tiempo(lam[0], lam[1], liga_de_partido(match_id))
    corners, tarjetas = lambdas_estadisticas(match_id)
    filas += filas_estadisticas(corners, tarjetas, medias_mercado(match_id))
    if web:
        filas += filas_complementarias(*lam, local, visitante, {f['id'] for f in filas})
        if getattr(lam, 'fuente', 'modelo') == 'mercado':
            filas += filas_derivadas(*lam, local, visitante)
        filas = con_cuotas_casas(filas, cuotas_casas(match_id))
        dest_abierto = (plus or cupo.destacados_gratis_dia is None or not isinstance(kickoff, datetime)
                        or match_id in destacados_gratis_del_dia(kickoff, cupo.destacados_gratis_dia))
        filas, marcadores, destacado = aplicar_acceso_web(filas, marcadores, abiertas, plus,
                                                          cupo.mercados_gratis_partido, dest_abierto)
        partido = datos_partido(match_id)
        from ..publish.destacado_web import obtener
        registro = obtener(match_id, consulta=query_one)
        if registro:
            destacado = dict(registro['fila'])
        elif partido:
            # Un análisis reconstruido después del resultado no se presenta como pronóstico acertado.
            destacado = None
        if registro:
            for i, fila in enumerate(filas):
                fila = dict(fila)
                fila.pop('destacado', None)
                filas[i] = dict(destacado) if fila['id'] == destacado['id'] else fila
        if destacado and not dest_abierto and destacado['id'] not in abiertas:
            filas, destacado = _candado_destacado(filas, destacado)
        filas = con_resultados(filas, partido)
        if destacado and not destacado.get('locked'):
            destacado = con_resultados([destacado], partido)[0]
        return {'filas': filas, 'marcadores': marcadores, 'destacado': destacado,
                'fuente': getattr(lam, 'fuente', 'modelo'), 'rango': list(RANGO_DESTACADO), 'abiertas': sum(not f['locked'] for f in filas),
                'total': len(filas)}
    filas, marcadores = aplicar_acceso(filas, marcadores, abiertas, plus,
                                       gratis_app(filas, cupo.mercados_gratis_partido))
    filas = con_resultados(filas, datos_partido(match_id))
    return {'filas': filas, 'marcadores': marcadores,
            'abiertas': sum(not f['locked'] for f in filas), 'total': len(filas)}


def pick_de_destacado(fila: dict | None) -> dict | None:
    """El destacado de la web con la forma de un pick, para que la app lo pinte con su panel de siempre.

    Decisión del titular (2026-11-16): web y app muestran el MISMO destacado del partido. Es abierto y gratis
    (como en la web); la cuota solo se marca de casa cuando lo es, y si es la justa del modelo viaja como `price`."""
    if not fila or fila.get('locked'):     # con candado solo viaja la categoría: no hay pick que pintar
        return None
    real = fila.get('cuota_tipo') in CUOTA_REAL
    resultado = fila.get('resultado') if fila.get('resultado') in ('win', 'loss') else None
    return {'market': fila['market'], 'selection': fila['selection'], 'line': fila.get('line'),
            'texto': fila['seleccion'], 'prob': round(float(fila['prob']), 4), 'price': fila.get('cuota'),
            'ref_price': fila['cuota'] if real else None, 'ref_book': fila.get('casa') if real else None,
            'free': True, 'started': resultado is not None, 'outcome': resultado}


# --- historial: el destacado de cada partido terminado ----------------------------------------

_TTL_DESTACADOS = 600.0
_destacados: dict[str, tuple[float, list[dict]]] = {}


def _escudo(team_id) -> str | None:
    """URL propia del escudo del equipo (la misma que la agenda), o None; la tarjeta de un partido terminado no tiene agenda."""
    if team_id is None:
        return None
    from .fichas import escudo
    return escudo(team_id)


def destacados_resueltos(desde: date) -> list[dict]:
    """El destacado de la web de cada partido terminado desde `desde` (acertó o falló).

    Se liquida exclusivamente la fila registrada antes del inicio y sellada, con su
    probabilidad y cuota originales. No se recalcula el modelo ni se elige otra opción.
    Un partido sin registro previo o sin resultado no entra. Se pide un día antes de
    `desde` para que el cliente corte por su día local; caché de diez minutos.
    """
    clave_ = desde.isoformat()
    hit = _destacados.get(clave_)
    if hit and time.monotonic() - hit[0] < _TTL_DESTACADOS:
        return hit[1]
    corte = datetime.combine(desde, datetime.min.time(), tzinfo=timezone.utc) - timedelta(days=1)
    partidos = query("SELECT m.match_id, m.league_id, m.kickoff_utc, m.home_team_id, m.away_team_id, "
                     "COALESCE(th.display_name, th.canonical_name) AS local, "
                     "COALESCE(ta.display_name, ta.canonical_name) AS visitante, m.home_goals, m.away_goals "
                     "FROM matches m JOIN teams th ON th.team_id=m.home_team_id "
                     "JOIN teams ta ON ta.team_id=m.away_team_id "
                     "WHERE m.status='finished' AND m.home_goals IS NOT NULL AND m.kickoff_utc >= %s "
                     # Solo los que tienen destacado registrado y sin tope: un LIMIT dejaba fuera los partidos más recientes.
                     "AND (EXISTS (SELECT 1 FROM predictions p WHERE p.match_id=m.match_id "
                     "AND jsonb_typeof(p.data_completeness->'web_destacado'->'fila')='object') "
                     "OR EXISTS (SELECT 1 FROM destacado_mercado d WHERE d.match_id=m.match_id)) "
                     "ORDER BY m.kickoff_utc, m.match_id", (corte,))
    out = []
    from ..publish.destacado_web import obtener
    for p in partidos:
        registro = obtener(p['match_id'], consulta=query_one)
        if not registro:
            continue
        d = con_resultados([dict(registro['fila'])], datos_partido(p['match_id']))[0]
        if not d or d.get('resultado') not in ('win', 'loss'):
            continue
        out.append({'match_id': p['match_id'], 'league_id': p['league_id'], 'kickoff_utc': p['kickoff_utc'],
                    'local': p['local'], 'visitante': p['visitante'], 'market': d['market'],
                    'selection': d['selection'], 'line': d.get('line'), 'texto': d['seleccion'],
                    'prob': round(float(d['prob']), 4), 'outcome': d['resultado'],
                    'ref_price': d['cuota'] if d.get('cuota_tipo') in CUOTA_REAL else None,
                    'ref_book': d.get('casa') if d.get('cuota_tipo') in CUOTA_REAL else None,
                    'home_goals': p['home_goals'], 'away_goals': p['away_goals'],
                    'local_escudo': _escudo(p.get('home_team_id')), 'visitante_escudo': _escudo(p.get('away_team_id'))})
    _destacados[clave_] = (time.monotonic(), out)
    return out
