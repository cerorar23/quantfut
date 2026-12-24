"""
Ancla de mercado de la ficha: (lambda, mu) que reproducen el 1X2 y la línea de goles de Pinnacle sin margen.

Medido el 2026-12-24 (docs/ficha_ancla_mercado_20261224.md): en los partidos de producción desde el 25-sep el Dixon-Coles
pierde 0,027 ± 0,005 de log-loss en 1X2 frente a Pinnacle, su peso óptimo en la mezcla es 0 y, cuando discrepa, acierta el
mercado. Por eso la lista de mercados y el destacado salen de aquí cuando hay cuota válida, y del modelo si no.

Se calcula UNA vez, al predecir, y se guarda en `predictions.data_completeness.ancla_mercado`: la fila es inmutable. NO
va en el lote sellado ni en `/matches/{id}`: es el precio justo de Pinnacle, que no se publica desde el 3-oct-2026 (el
destacado sí se sella, como siempre). Las lambdas del modelo no se tocan (columnas `home_lambda`/`away_lambda`), así que el motor se sigue midiendo igual.
"""
from __future__ import annotations

import math
from datetime import datetime

from ..config import settings
from ..model import pricing
from . import alta_prob as ap
from . import alta_prob_datos as apd

# Por encima, el 1X2 y los goles de Pinnacle no caben en una pareja de lambdas: ahí el ancla empata con el modelo.
MAX_RESIDUO = ap.MAX_RESIDUO_AJUSTE_ALTA
# Prefiere la predicción más reciente CON ancla: si la final se quedó sin cuotas, vale la de la mañana.
ORDEN_SQL = "((data_completeness->'ancla_mercado') IS NOT NULL) DESC, generated_at DESC"
_SEL = ('home', 'draw', 'away')


def calcular(match_id: str, kickoff: datetime, rho: float, ahora: datetime) -> dict | None:
    """El ancla con la captura vigente más reciente que traiga a Pinnacle completo, o None."""
    if not settings.ficha_ancla_mercado or ahora >= kickoff:
        return None
    for snap in apd._capturas(match_id, ahora):
        if snap is None or ahora - snap.as_of > ap.MAX_EDAD_PRECIO:
            continue
        q = snap.books.get(settings.sharp_book, {})
        if set(q) != set(_SEL) or min(q.values()) <= 1.0:
            continue
        linea = apd.linea_pinnacle(apd._totales(match_id, snap.as_of))
        if linea is None:
            continue
        fit = ap.ajuste_goles(apd.referencia_1x2(snap), linea[0], linea[1], rho, max_residuo=MAX_RESIDUO)
        if fit is None:
            return None
        p = pricing.market_1x2(pricing.score_matrix(fit['lambda'], fit['mu'], rho))
        return {**fit, 'as_of': snap.as_of.isoformat(), 'casa': settings.sharp_book,
                'p1x2': {k: round(float(p[k]), 6) for k in _SEL}}
    return None


def leer(ancla) -> dict | None:
    """El ancla guardada si está encendida y es válida."""
    if not settings.ficha_ancla_mercado or not isinstance(ancla, dict):
        return None
    try:
        lam, mu, rho = float(ancla['lambda']), float(ancla['mu']), float(ancla['rho'])
        p = {k: float(ancla['p1x2'][k]) for k in _SEL}
    except (KeyError, TypeError, ValueError):
        return None
    if not all(math.isfinite(x) for x in (lam, mu, rho, *p.values())) or not (0 < lam < 10 and 0 < mu < 10):
        return None
    return {'lambda': lam, 'mu': mu, 'rho': rho, 'p1x2': p}
