"""Props de jugador (fichas 12, 13, 62): estadística = minutos × tasa por minuto, con conteo binomial negativo.

* Tasa por minuto: media con decaimiento de los últimos partidos del jugador, encogida hacia la tasa típica de su nivel de minutos
  (jerarquía por rol, ficha 62) con un peso de `k` minutos de evidencia previa.
* Minutos: muestras de la distribución condicionada a jugar del módulo `minutos` (las casas anulan la apuesta si no juega).
* Conteo: dado el minuto, binomial negativa con media `tasa · minutos` y sobredispersión `alfa` estimada con temporadas anteriores;
  la distribución final es la mezcla sobre las muestras de minutos, así la incertidumbre de minutos queda dentro de la cuota.
* Ausencias: si falta un anotador, los que quedan tiran más por minuto. `factor_ausencias` compara la producción por minuto que se espera
  del equipo con la de la liga y con la de quienes venían jugando. Medición: `docs/nba_tasa_ausentes_20261224.md`.
"""
from dataclasses import dataclass

import numpy as np
from scipy.special import gammaln
from scipy.stats import nbinom

ESTADISTICAS = ("puntos", "rebotes", "asistencias", "triples")
TECHO = {"puntos": 70, "rebotes": 35, "asistencias": 30, "triples": 15}
BORDES_ROL = (10.0, 16.0, 22.0, 28.0, 34.0)       # minutos esperados que separan los niveles de rol


@dataclass(frozen=True)
class Ausencias:
    liga: tuple[float, ...]                 # producción media por minuto de cada estadística
    coef: tuple[tuple[float, float], ...]   # por estadística: (frente a la liga, frente a quienes venían jugando)
    tope: float                             # cambio logarítmico máximo de la tasa


def variables_ausencias(tasa, esperados, p_juega, mp, presencia, liga, grupo=None) -> np.ndarray:
    """(N, E, 2): cuánta producción por minuto le falta al equipo de cada jugador si él juega, en logaritmo.

    Filas = todos los candidatos, dados de baja incluidos; `grupo` separa equipos (None: uno solo). `presencia` = parte de los últimos
    partidos del equipo que jugó cada uno: así la baja larga, ya recogida en el historial de sus compañeros, no se cuenta dos veces."""
    tasa, q, p, mp, w = (np.asarray(x, float) for x in (tasa, esperados, p_juega, mp, presencia))
    g = np.zeros(len(q), int) if grupo is None else np.asarray(grupo)
    n = g.max() + 1

    def otros(x):
        return np.bincount(g, p * x, n)[g] - p * x + x

    peso = np.bincount(g, w * mp, n)[g]
    salida = np.zeros((*tasa.shape, 2))
    for s in range(tasa.shape[1]):
        ahora = np.maximum(otros(q * tasa[:, s]) / otros(q), 1e-6)
        antes = np.bincount(g, w * mp * tasa[:, s], n)[g]
        salida[:, s, 0] = np.log(liga[s] / ahora)
        salida[:, s, 1] = np.log(np.divide(antes, peso, out=ahora.copy(), where=(peso > 0) & (antes > 0)) / ahora)
    return salida


def factor_ausencias(variables: np.ndarray, a: Ausencias) -> np.ndarray:
    return np.exp(np.clip((variables * np.array(a.coef)[None]).sum(axis=2), -a.tope, a.tope))


def nivel(minutos_esperados) -> np.ndarray:
    return np.searchsorted(np.asarray(BORDES_ROL), np.asarray(minutos_esperados), side="right")


def prior_por_nivel(min_esperados, minutos, stats) -> np.ndarray:
    """Tasa típica por minuto de cada nivel de rol: (n_niveles, n_estadísticas); `stats` es (n, n_estadísticas)."""
    niv = nivel(min_esperados)
    n_niv = len(BORDES_ROL) + 1
    salida = np.zeros((n_niv, stats.shape[1]))
    for i in range(n_niv):
        sel = niv == i
        total_min = minutos[sel].sum()
        salida[i] = stats[sel].sum(axis=0) / total_min if total_min > 0 else stats.sum(axis=0) / minutos.sum()
    return salida


def tasa_por_minuto(m_hist: np.ndarray, s_hist: np.ndarray, prior: np.ndarray, k: float, decaimiento: float) -> np.ndarray:
    """m_hist (N, V) minutos y s_hist (N, E, V) estadísticas de los V últimos partidos (NaN = no existe), del más antiguo al más
    reciente; prior (N, E). Devuelve (N, E): (Σ w·s + k·prior) / (Σ w·m + k)."""
    V = m_hist.shape[1]
    w = decaimiento ** np.arange(V - 1, -1, -1)
    # un dato que falta NO vale 0: ese partido sale de la tasa de esa estadística (ni sus puntos ni sus minutos cuentan)
    validos = ~np.isnan(s_hist) & ~np.isnan(m_hist)[:, None, :]
    num = np.where(validos, s_hist, 0.0) * w
    den = np.where(validos, m_hist[:, None, :], 0.0) * w
    return (num.sum(axis=2) + k * prior) / (den.sum(axis=2) + k)


def estimar_alfa(mu: np.ndarray, y: np.ndarray, minimo_mu: float = 0.5) -> float:
    """Sobredispersión por momentos (var = mu + alfa·mu²) con la media dada."""
    sel = mu > minimo_mu
    return float(max(0.001, np.mean(((y[sel] - mu[sel]) ** 2 - mu[sel]) / mu[sel] ** 2)))


def pmf_mezcla(tasa: np.ndarray, muestras_min: np.ndarray, alfa: float, techo: int) -> np.ndarray:
    """tasa (R,), muestras_min (R, S) → pmf (R, techo+1) de la mezcla binomial negativa sobre las S muestras de minutos."""
    mu = np.maximum(tasa[:, None] * muestras_min, 1e-9)[:, :, None]            # (R, S, 1)
    k = np.arange(techo + 1)[None, None, :]
    n = 1.0 / alfa
    logp = (gammaln(k + n) - gammaln(n) - gammaln(k + 1) + n * np.log(n / (n + mu)) + k * np.log(mu / (n + mu)))
    return np.exp(logp).mean(axis=1)


def pmf_mezcla_adaptativa(tasa: np.ndarray, muestras_min: np.ndarray, alfa: float, techo: int,
                         tolerancia: float = 1e-10, maximo: int = 4096) -> np.ndarray:
    """Conserva la cola de cada componente; solo normaliza después de comprobar su masa omitida."""
    tasa, muestras_min = np.asarray(tasa, float), np.asarray(muestras_min, float)
    if tasa.ndim != 1 or muestras_min.ndim != 2 or len(tasa) != len(muestras_min) or not muestras_min.shape[1]:
        raise ValueError("dimensiones de conteo inválidas")
    if not np.isfinite(tasa).all() or not np.isfinite(muestras_min).all() or (tasa < 0).any() or (muestras_min < 0).any():
        raise ValueError("exposición o tasa inválida")
    if not np.isfinite(alfa) or alfa <= 0 or not 0 < tolerancia < 1 or not 0 <= techo <= maximo:
        raise ValueError("parámetros de cola inválidos")
    mu = np.maximum(tasa[:, None] * muestras_min, 1e-9)
    n = 1 / alfa
    limite = nbinom.isf(tolerancia / 2, n, n / (n + mu))
    if not np.isfinite(limite).all() or limite.max() > maximo:
        raise ValueError("cola fuera del presupuesto de soporte; no se renormaliza una ley truncada")
    soporte = max(techo, int(limite.max()))
    p = pmf_mezcla(tasa, muestras_min, alfa, soporte)
    masa = p.sum(axis=1)
    cola = nbinom.sf(soporte, n, n / (n + mu)).mean(axis=1)
    if (cola > tolerancia).any() or not np.isfinite(p).all() or (np.abs(1 - masa) > tolerancia + 1e-12).any():
        raise ValueError("masa omitida fuera de tolerancia")
    return p / masa[:, None]


def probabilidades_contrato(pmf: np.ndarray, linea: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Masas de over, push y under condicionadas a participar, no a evitar el push."""
    pmf = np.asarray(pmf, float)
    if pmf.ndim != 2 or not pmf.shape[1] or not np.isfinite(pmf).all() or (pmf < 0).any():
        raise ValueError("PMF inválida")
    masa = pmf.sum(axis=1)
    if (np.abs(masa - 1) > 1e-4).any():
        raise ValueError("PMF incompleta; no se valora una cola desconocida")
    k = np.arange(pmf.shape[1])[None, :]
    linea = np.asarray(linea)[:, None]
    if linea.shape[0] != pmf.shape[0] or not np.isfinite(linea).all():
        raise ValueError("línea inválida")
    return tuple((pmf * mascara).sum(axis=1) / masa for mascara in (k > linea, k == linea, k < linea))


def prob_mas_de(pmf: np.ndarray, linea: np.ndarray) -> np.ndarray:
    """P(over | participación, no push). NaN significa contrato siempre devuelto, no una apuesta al 50 %."""
    gana, _, pierde = probabilidades_contrato(pmf, linea)
    accion = gana + pierde
    return np.divide(gana, accion, out=np.full_like(gana, np.nan), where=accion > 1e-15)


def pit_medio(pmf: np.ndarray, y: np.ndarray) -> np.ndarray:
    """F(y-1) + pmf(y)/2 por fila: uniforme en [0,1] si la distribución está calibrada."""
    acum = np.cumsum(pmf, axis=1) / pmf.sum(axis=1)[:, None]
    idx = np.clip(y.astype(int), 0, pmf.shape[1] - 1)
    r = np.arange(len(y))
    previo = np.where(idx > 0, acum[r, np.maximum(idx - 1, 0)], 0.0)
    masa = acum[r, idx] - previo
    return previo + masa / 2


def pit_aleatorio(pmf: np.ndarray, y: np.ndarray, semilla: int = 0) -> np.ndarray:
    """F(y-1) + U·pmf(y) con U uniforme: exactamente uniforme en [0,1] si la distribución discreta está calibrada
    (el PIT de punto medio no lo es en conteos bajos y sesga la cobertura)."""
    u = np.random.default_rng(semilla).random(len(y))
    acum = np.cumsum(pmf, axis=1) / pmf.sum(axis=1)[:, None]
    idx = np.clip(y.astype(int), 0, pmf.shape[1] - 1)
    r = np.arange(len(y))
    previo = np.where(idx > 0, acum[r, np.maximum(idx - 1, 0)], 0.0)
    return previo + u * (acum[r, idx] - previo)
