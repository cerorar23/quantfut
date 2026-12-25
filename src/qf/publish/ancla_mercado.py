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
from ..model import estadisticas_mercado as em
from ..model import pricing
from ..model.devig import two_way_devig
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


# --- Córners y tarjetas ---------------------------------------------------------------------------------------------------
# De la casa se toma UNA media esperada (la de su línea más equilibrada) y con ella se calculan todas las líneas de la ficha.
# Leer cada línea de una fuente distinta mejora menos y se contradice en 23 partidos (docs/ficha_ancla_conteos_20261224.md).
CONTEOS = ('corners', 'cards')
MARGEN_MAX = 1.20      # suma de 1/cuota de los dos lados: por encima (o por debajo de 1) el par no es de fiar


def _media_casa(filas: list[dict], mercado: str, casa: str) -> dict | None:
    pares: dict[float, dict[str, float]] = {}
    for f in filas:
        if f['market'] == mercado and f['line'] is not None and apd.pk.canonical_book(f['bookmaker']) == casa:
            pares.setdefault(float(f['line']), {})[f['selection']] = float(f['price'])
    mejores = []
    for linea, q in pares.items():
        if linea * 2 != round(linea * 2) or not {'over', 'under'} <= set(q) or min(q.values()) <= 1.0:
            continue
        if not 1.0 <= 1 / q['over'] + 1 / q['under'] <= MARGEN_MAX:
            continue
        p = two_way_devig(q['over'], q['under'], settings.devig_method)[0]
        mejores.append((abs(p - .5), linea, p))
    if not mejores:
        return None
    _, linea, p = min(mejores)
    media = em.media_de_linea(mercado, p, linea)
    return None if media is None else {'media': round(media, 4), 'linea': linea, 'p_mas': round(p, 6), 'casa': casa}


def calcular_conteos(match_id: str, kickoff: datetime, ahora: datetime) -> dict | None:
    """{mercado: media esperada} de córners y tarjetas: Pinnacle; si no cotiza los dos lados, la primera casa de `soft_books`
    que sí. Lo que falta no aparece y la ficha usa el modelo. Se guarda en `data_completeness.ancla_conteos` al predecir."""
    if not settings.ficha_ancla_conteos or ahora >= kickoff:
        return None
    from . import escalera_datos                  # importa el camino de la escalera, que a su vez importa alta_prob
    filas = escalera_datos._cuotas_mercados(match_id, ahora)
    out = {}
    for mercado in CONTEOS:
        hallado = next((m for casa in (settings.sharp_book, *settings.soft_books) if (m := _media_casa(filas, mercado, casa))), None)
        if hallado:
            out[mercado] = hallado
    return {**out, 'as_of': ahora.isoformat()} if out else None


def leer_conteos(guardado) -> dict[str, float]:
    """{mercado: media} de lo guardado, solo lo válido; vacío si está apagado."""
    if not settings.ficha_ancla_conteos or not isinstance(guardado, dict):
        return {}
    out = {}
    for mercado in CONTEOS:
        try:
            media = float(guardado[mercado]['media'])
        except (KeyError, TypeError, ValueError):
            continue
        if em.MEDIA_MIN <= media <= em.MEDIA_MAX:
            out[mercado] = media
    return out
