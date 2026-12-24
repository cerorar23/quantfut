"""Capa de mercado (24-dic-2026): el precio de PropLine al corte sustituye a π cuando existe.

    p = mediana entre casas de la probabilidad sin margen (reparto proporcional);   logit π' = b · logit p

- Va DESPUÉS del modelo: el filtro Ψ, su entrenamiento y la suma de saques Ŝ siguen sin ver una sola cuota.
- Sin mezcla con π propio: ajustada con dos pesos, la verosimilitud deja el del modelo en ≈ 0 (medido en ATP y WTA).
- Sin intercepto y con el reparto proporcional, π'(A, B) + π'(B, A) = 1. `b` > 1 corrige el sesgo favorito-no favorito.
- Punto en el tiempo: solo la última captura recibida ANTES del corte y con menos de `EDAD_MAXIMA`. Si falta, si hay menos de
  `min_casas` casas utilizables o si dos eventos apuntan al mismo partido, no hay precio y se sella con π propio.
"""
import math
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import timedelta
from statistics import median

EDAD_MAXIMA = timedelta(hours=3)
MARGEN_MAXIMO = 0.20        # suma de inversas − 1; por encima (o ≤ 0) no es un mercado de dos lados fiable
# Bolsas y juegos de fantasía: su precio no es el de una casa de apuestas (comisión, liquidez o pago distinto).
CASAS_EXCLUIDAS = frozenset({
    "kalshi", "polymarket", "polymarket_us", "matchbook", "smarkets", "novig", "prophetx", "sx_bet", "betfair", "betfair_exchange",
    "betfair_ex", "betfair_ex_eu", "betfair_ex_au", "betfair_ex_uk", "prizepicks", "underdog", "sleeper", "dabble", "parlayplay",
    "draftkings_pick6", "thrillzz", "courtside"})


@dataclass(frozen=True)
class CapaMercado:
    pendiente: float
    min_casas: int
    n: int
    desde: int
    hasta: int

    def __post_init__(self):
        if not (math.isfinite(self.pendiente) and 0.5 <= self.pendiente <= 2.0):
            raise ValueError("pendiente de mercado fuera de [0,5, 2]")
        if self.min_casas < 1:
            raise ValueError("min_casas debe ser ≥ 1")

    def como_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def desde_dict(cls, d: dict) -> "CapaMercado":
        return cls(**{k: d[k] for k in ("pendiente", "min_casas", "n", "desde", "hasta")})


def aplicar(p: float, capa: CapaMercado) -> float:
    if not 0.0 < p < 1.0:
        raise ValueError("la probabilidad de mercado debe estar en (0, 1)")
    return 1.0 / (1.0 + math.exp(-capa.pendiente * math.log(p / (1.0 - p))))


def consenso(cuotas: dict[str, tuple[float, float]]) -> tuple[float, int] | None:
    """{casa: (cuota lado 1, cuota lado 2)} → (probabilidad mediana del lado 1 sin margen, nº de casas) o None."""
    ps = []
    for casa, (c1, c2) in cuotas.items():
        if casa in CASAS_EXCLUIDAS or c1 <= 1.0 or c2 <= 1.0:
            continue
        suma = 1.0 / c1 + 1.0 / c2
        if 0.0 < suma - 1.0 < MARGEN_MAXIMO:
            ps.append(1.0 / c1 / suma)
    return (float(median(ps)), len(ps)) if ps else None


def precio_al_corte(db, partido_id: int, corte) -> dict | None:
    """Consenso del ganador en la última captura de PropLine recibida antes del corte. Solo lectura."""
    filas = db.execute(
        "WITH v AS (SELECT evento_fuente, casa, lado, cuota_decimal, recibido_en FROM precio_mercado "
        "           WHERE partido_id = %s AND fuente = 'propline' AND mercado = 'ganador' AND periodo = 'completo' "
        "             AND recibido_en <= %s AND recibido_en > %s) "
        "SELECT evento_fuente, casa, lado, cuota_decimal, recibido_en FROM v WHERE recibido_en = (SELECT max(recibido_en) FROM v)",
        (partido_id, corte, corte - EDAD_MAXIMA)).fetchall()
    if not filas or len({f[0] for f in filas}) != 1:        # sin precio, o pareja repetida en dos eventos (decisión del 24-oct)
        return None
    por_casa: dict[str, dict[str, float]] = defaultdict(dict)
    for _, casa, lado, cuota, _ in filas:
        por_casa[casa][lado] = float(cuota)
    c = consenso({k: (v["1"], v["2"]) for k, v in por_casa.items() if set(v) == {"1", "2"}})
    return None if c is None else {"p": c[0], "casas": c[1], "recibido_en": filas[0][4], "evento": filas[0][0]}
