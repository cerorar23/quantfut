"""Minutos de un jugador (fichas 9, 11, 18, 58): pronóstico puntual con decaimiento + residuos calibrados + masa en cero.

* Punto: media ponderada de sus últimos partidos jugados con peso `DECAIMIENTO` por partido hacia atrás. Los parámetros
  salen de medir el error en las temporadas 2023-24 y 2024-25 (ver docs/nba_rediseno_s2_resultados_20261102.md): con 0,70
  el error absoluto baja ≈ 3 % frente a la media de los últimos 5 partidos, estable en tres temporadas.
* Incertidumbre: cuantiles de los residuos (real - pronóstico) de temporadas anteriores, por tramo de minutos esperados;
  así la cobertura de los intervalos se calibra sola y la dispersión crece con los minutos esperados, como indica la ficha 58.
* Ausentes: `repartir` corrige el punto de cada jugador según los minutos que le faltan o le sobran a su equipo hasta 240. Escalar en
  proporción a 240 empeora el error (5,00 → 5,31 en 2024-25): los suplentes absorben mucho más que los titulares. Ver
  docs/nba_reparto_minutos_20261224.md.
* No juega: con probabilidad `1 - p_juega` (capa de disponibilidad) la distribución pone 0 minutos.

Solo usa minutos de partidos ANTERIORES del propio jugador; la salida temprana y las entradas tardías ya están en sus residuos.
"""
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from .distribucion import Distribucion

MIN_PARTIDOS = 5          # sin esto no hay base para estimar minutos
VENTANA = 20              # partidos jugados que se consideran
DECAIMIENTO = 0.70        # peso de cada partido respecto del siguiente más reciente
CORTES = (15.0, 25.0)     # tramos de minutos esperados: < 15, 15-25, >= 25
N_CUANTILES = 99
MAXIMO = 60.0             # con prórrogas largas nadie pasa de aquí
MINUTOS_EQUIPO = 240.0


@dataclass(frozen=True)
class Residuos:
    cortes: tuple[float, ...]
    cuantiles: tuple[np.ndarray, ...]       # por tramo: N_CUANTILES residuos ordenados (real - pronóstico)


@dataclass(frozen=True)
class Reparto:
    coef: tuple[float, ...]                 # (1, mp, falta, falta·mp, sobra, sobra·mp)
    tope: float                             # minutos de falta o sobra que se consideran: más allá no hay datos que lo sostengan
    maximo: float


def variables_reparto(mp, falta, tope: float) -> np.ndarray:
    """(N, 6) variables del reparto; `falta` = 240 - minutos esperados del equipo si el jugador juega (negativa si sobran)."""
    mp, falta = np.asarray(mp, float), np.asarray(falta, float)
    f, s = np.clip(falta, 0.0, tope), np.clip(falta, -tope, 0.0)
    return np.column_stack([np.ones_like(mp), mp, f, f * mp, s, s * mp])


def repartir(candidatos: Mapping[int, tuple[float, float]], r: Reparto) -> dict[int, float]:
    """{jugador: (minutos si juega, P(juega))} de UN equipo → minutos si juega tras contar los ausentes y los que vuelven."""
    if not candidatos:
        return {}
    mp, p = np.array(list(candidatos.values()), float).T
    falta = MINUTOS_EQUIPO - ((p * mp).sum() - p * mp + mp)
    return dict(zip(candidatos, np.clip(mp + variables_reparto(mp, falta, r.tope) @ np.array(r.coef), 1.0, r.maximo).tolist()))


def jugados_validos(jugados: Sequence[float | None]) -> list[float]:
    return [m for m in jugados if m is not None and m > 0]


def punto(jugados: Sequence[float | None], ventana: int = VENTANA, decaimiento: float = DECAIMIENTO) -> float | None:
    """Minutos esperados si juega; `jugados` va de más antiguo a más reciente. None si hay poca historia."""
    recientes = jugados_validos(jugados)[-ventana:]
    if len(recientes) < MIN_PARTIDOS:
        return None
    pesos = decaimiento ** np.arange(len(recientes) - 1, -1, -1)
    return float(np.dot(recientes, pesos) / pesos.sum())


def media_ultimos(jugados: Sequence[float | None], n: int = 5) -> float | None:
    """Línea base ingenua obligatoria (ficha 10): media de los últimos n partidos jugados."""
    recientes = jugados_validos(jugados)[-n:]
    return float(np.mean(recientes)) if len(recientes) >= min(n, MIN_PARTIDOS) else None


def tramo(pronostico: float, cortes: Sequence[float] = CORTES) -> int:
    return int(sum(pronostico >= c for c in cortes))


def ajustar_residuos(pares: Iterable[tuple[float, float]], cortes: Sequence[float] = CORTES) -> Residuos:
    """[(pronóstico, real)] de temporadas anteriores → cuantiles de residuo por tramo."""
    por_tramo: list[list[float]] = [[] for _ in range(len(cortes) + 1)]
    for pron, real in pares:
        por_tramo[tramo(pron, cortes)].append(real - pron)
    todos = [r for t in por_tramo for r in t]
    if not todos:
        raise ValueError("sin pares para ajustar residuos")
    niveles = (np.arange(N_CUANTILES) + 0.5) / N_CUANTILES
    return Residuos(tuple(cortes), tuple(np.quantile(t if len(t) >= 200 else todos, niveles) for t in por_tramo))


def condicionada(jugados: Sequence[float | None], residuos: Residuos) -> Distribucion | None:
    """Distribución de los minutos si juega."""
    p = punto(jugados)
    if p is None:
        return None
    muestras = np.clip(p + residuos.cuantiles[tramo(p, residuos.cortes)], 0.0, MAXIMO)
    return Distribucion.de_muestras(muestras)


def prediccion(jugados: Sequence[float | None], p_juega: float, residuos: Residuos) -> Distribucion | None:
    """Mezcla: con probabilidad 1 - p_juega no juega (0 minutos), con p_juega los minutos condicionados."""
    base = condicionada(jugados, residuos)
    if base is None:
        return None
    p = min(max(p_juega, 0.0), 1.0)
    if p >= 1.0:
        return base
    cero = Distribucion.de_muestras([0.0])
    if p <= 0.0:
        return cero
    return Distribucion.mezcla([(1 - p, cero), (p, base)])


def muestras_condicionadas(pronosticos, residuos: Residuos, n: int = 25) -> np.ndarray:
    """(R, n) muestras equiprobables de los minutos de cada jugador SI juega: pronóstico + cuantiles de residuo de su tramo,
    acotadas a [1, MAXIMO]. Es la forma en que los props meten la incertidumbre de minutos dentro de su distribución."""
    pron = np.asarray(pronosticos, float)
    tr = np.array([tramo(x, residuos.cortes) for x in pron])
    cuant = np.array(residuos.cuantiles)
    idx = np.linspace(0, cuant.shape[1] - 1, n).round().astype(int)
    return np.clip(pron[:, None] + cuant[tr][:, idx], 1.0, MAXIMO)
