"""Capa de partidos largos (24-dic-2026): reparte la conjunta hacia los marcadores con más juegos sin mover al ganador.

    P'(m) ∝ P(m) · exp(θ · (juegos(m) − 22) / 10),   normalizado por separado dentro de cada ganador

- El simulador supone puntos independientes y se queda corto en juegos (≈ +0,7 ATP, +0,5 WTA) y en terceros sets todos los años
  desde 2019. θ se ajusta por máxima verosimilitud del total de juegos condicionado al ganador, solo con temporadas anteriores a la prueba.
- Todos los mercados siguen saliendo de la MISMA conjunta y P'(gana A) = P(gana A) exactamente.
- Solo se aplica al formato con el que se midió: mejor de 3 con tie-break a 7 en el decisivo.
"""
import math
from dataclasses import asdict, dataclass, replace

import numpy as np

CENTRO, ESCALA = 22.0, 10.0
FORMATO = (3, "tiebreak_7")


@dataclass(frozen=True)
class CapaJuegos:
    theta: float
    n: int
    desde: int
    hasta: int

    def __post_init__(self):
        if not (math.isfinite(self.theta) and abs(self.theta) <= 1.0):
            raise ValueError("θ fuera de [−1, 1]: el ajuste no es creíble")

    def como_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def desde_dict(cls, d: dict) -> "CapaJuegos":
        return cls(**{k: d[k] for k in ("theta", "n", "desde", "hasta")})


def aplicable(formato) -> bool:
    return (formato.mejor_de, formato.decisivo) == FORMATO


def pesos(prob: np.ndarray, juegos: np.ndarray, gana_a: np.ndarray, theta: float) -> np.ndarray:
    nueva = prob * np.exp(theta * (juegos - CENTRO) / ESCALA)
    for lado in (gana_a, ~gana_a):
        masa = nueva[lado].sum()
        if masa > 0:
            nueva[lado] *= prob[lado].sum() / masa
    return nueva


def inclinar(dist, capa: CapaJuegos):
    if not aplicable(dist.formato):
        return dist
    return replace(dist, prob=pesos(dist.prob, dist.juegos, dist.sets_a > dist.sets_b, capa.theta))
