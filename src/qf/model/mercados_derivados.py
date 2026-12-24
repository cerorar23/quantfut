"""
Mercados derivados del ajuste a Pinnacle: rangos de goles, combinadas y 2ª mitad.

Solo entran los que pasaron DOS pruebas (`eval/mercados_derivados.py`, 2026-12-24, criterio fijado antes de medir):
14.216 partidos de football-data 2019-2025 con el criterio de `alta_prob_calibracion` (ningún tramo con n ≥ 100 a más de
2 errores por debajo de lo prometido, déficit total ≤ 1 punto, n ≥ 300) y los de producción de 2026/27 con ≥ 50 partidos.
Valen SOLO con las lambdas del mercado y dentro de [PROB_MIN, PROB_MAX]: con las del modelo no se han medido.

Fuera: «12» sin goles (promete 1,4 de más), 2ª mitad ambos marcan «no», 1ª mitad menos de 1,5 y hándicap −1,5/−2.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .pricing import score_matrix
from .primer_tiempo import PROPORCION_1T

PROB_MIN, PROB_MAX = 0.62, 0.95


@dataclass(frozen=True)
class Opcion:
    market: str
    selection: str
    line: float | None = None


CATALOGO: tuple[Opcion, ...] = (
    *(Opcion('multigoles', r) for r in ('1-3', '1-4', '2-4', '2-5')),
    Opcion('multigoles_home', '1-3'), Opcion('multigoles_away', '1-3'),
    Opcion('dc_totals', '1X_over', 1.5), Opcion('dc_totals', '1X_over', 2.5), Opcion('dc_totals', '1X_under', 4.5),
    Opcion('dc_totals', 'X2_over', 1.5), Opcion('dc_totals', 'X2_under', 4.5),
    Opcion('dc_totals', '12_over', 1.5), Opcion('dc_totals', '12_over', 2.5), Opcion('dc_totals', '12_under', 4.5),
    Opcion('h2h_totals', 'home_over', 1.5),
    Opcion('goals_2h', 'over', 0.5), Opcion('home_2h', 'yes'), Opcion('away_2h', 'yes'), Opcion('goal_both_halves', 'yes'),
)
MERCADOS = frozenset(o.market for o in CATALOGO)
_SEGUNDA = ('goals_2h', 'home_2h', 'away_2h', 'goal_both_halves')
_RESULTADO = {'1X': lambda h, a: h >= a, 'X2': lambda h, a: a >= h, '12': lambda h, a: h != a, 'home': lambda h, a: h > a}


def _gana(o: Opcion, h, a):
    """¿Gana con el marcador final (h, a)? Vale para enteros y para matrices de goles."""
    if o.market.startswith('multigoles'):
        lo, hi = (int(x) for x in o.selection.split('-'))
        v = {'multigoles': h + a, 'multigoles_home': h, 'multigoles_away': a}[o.market]
        return (v >= lo) & (v <= hi)
    res, lado = o.selection.split('_')
    return _RESULTADO[res](h, a) & ((h + a > o.line) if lado == 'over' else (h + a < o.line))


def prob(o: Opcion, lam: float, mu: float, rho: float, matriz: np.ndarray | None = None) -> float:
    if o.market in _SEGUNDA:
        l1, m1 = lam * PROPORCION_1T[0], mu * PROPORCION_1T[1]
        gol2 = 1 - math.exp(-(lam - l1 + mu - m1))
        return {'goals_2h': gol2, 'home_2h': 1 - math.exp(-(lam - l1)), 'away_2h': 1 - math.exp(-(mu - m1)),
                'goal_both_halves': (1 - math.exp(-(l1 + m1))) * gol2}[o.market]
    m = score_matrix(lam, mu, rho) if matriz is None else matriz
    h, a = np.indices(m.shape)
    return float(m[_gana(o, h, a)].sum())


def opciones(lam: float, mu: float, rho: float) -> list[tuple[Opcion, float]]:
    """Las del catálogo cuya probabilidad cae en el tramo validado."""
    m = score_matrix(lam, mu, rho)
    return [(o, p) for o in CATALOGO if PROB_MIN <= (p := prob(o, lam, mu, rho, m)) <= PROB_MAX]


def liquidar(o: Opcion, hg: int, ag: int, h1: int | None, a1: int | None) -> str | None:
    """'win' | 'loss', o None si falta el marcador al descanso que el mercado necesita."""
    if o.market in _SEGUNDA:
        if h1 is None or a1 is None:
            return None
        h2, a2 = hg - h1, ag - a1
        ok = {'goals_2h': h2 + a2 > 0, 'home_2h': h2 > 0, 'away_2h': a2 > 0,
              'goal_both_halves': h1 + a1 > 0 and h2 + a2 > 0}[o.market]
    else:
        ok = bool(_gana(o, hg, ag))
    return 'win' if ok else 'loss'
