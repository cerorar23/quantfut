"""Parley por probabilidad mínima: la estrategia PUBLICADA desde la auditoría del 24-dic-2026.

El parley v2.1 (``parley_v2``) persigue cuotas fijas (2,10 · 3,10 · 8,20 · 12,10) con la
probabilidad del mercado sin margen, así que cada boleto acierta ≈ 1 / cuota: los dos
escalones altos están hechos para perder 9 de cada 10 veces (medido: 4 de 79). Este
selector invierte la regla: primero la PROBABILIDAD del boleto y después la cuota.

* Cuatro niveles (``NIVELES``) con probabilidad conjunta mínima, cuota total mínima y un máximo
  de patas. Dentro de cada nivel se maximiza la probabilidad conjunta. El número de patas es
  libre (2 o más): cada pata paga su margen (≈ 2-5 %), así que a igual cuota suelen ganar menos.
* Solo patas con ``P_PATA`` en los mercados que cumplen lo que prometen (``MERCADOS``): fuera
  ambos marcan, córners, tarjetas y props de jugador (a las 03:35 no hay alineación
  confirmada), y el ganador de tenis por debajo de ``P_TENIS_GANADOR``.
* La probabilidad es la del consenso de casas sin margen, igual para todas las patas. Restar la
  incertidumbre del artefacto solo a las categorías que lo tienen favorecía a las no medidas.
* Una pata por evento y ningún evento repetido entre niveles; se resuelve del nivel más
  probable al más arriesgado, para que el primero se quede con las mejores patas.

Módulo puro, sin base de datos: sella ``parley_v2_datos``. Medición con 55 días repetidos a las
09:35 UTC con las cuotas de ese momento: ``docs/parley_auditoria_20261224.md``. No hay ventaja
sobre las casas: se acierta más a menudo y se cumple lo prometido, no se promete ganancia.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import parley_v2 as v2
from .escalera import Opcion

ESTRATEGIA = "parley_probabilidad"
VERSION = "v3.0"


@dataclass(frozen=True)
class Nivel:
    indice: int
    nombre: str
    patas_max: int
    p_min: float          # probabilidad conjunta mínima del boleto
    cuota_min: float      # cuota total mínima: por debajo no compensa combinar
    cuota_max: float      # tope del rango que se enseña: un boleto VIP bloqueado nunca puede pagar otra cosa


NIVELES: tuple[Nivel, ...] = (
    Nivel(1, "probable", 2, 0.60, 1.40, 1.60),
    Nivel(2, "medio", 3, 0.45, 1.80, 2.10),
    Nivel(3, "arriesgado", 4, 0.33, 2.40, 2.80),
    Nivel(4, "alto", 5, 0.25, 3.10, 3.60),      # el último: solo usa los partidos que dejan los otros tres
)

MIN_PATAS = 2
P_PATA = (0.60, 0.93)          # fuera de aquí no entra ninguna pata
CUOTA_PATA_MIN = 1.15          # por debajo la pata solo añade riesgo
P_TENIS_GANADOR = 0.75         # ganador de tenis: solo favoritos claros
MERCADOS = {
    "futbol": {"h2h", "double_chance", "spreads", "totals", "team_totals_home", "team_totals_away"},
    "nba": {"h2h", "spreads", "totals"},
    "tenis": {"h2h", "handicap_games", "total_games", "spreads", "totals"},
}

_PASO = 0.005                  # resolución del logaritmo de la cuota en la búsqueda
_HAZ = 3                       # combinaciones guardadas por estado
_TRAMOS = (1.25, 1.40, 1.60)     # por evento entra a la búsqueda la pata de mejor precio de cada tramo de cuota


def deporte(op: Opcion) -> str:
    return getattr(op, "deporte", None) or "futbol"


def p_pata(op: Opcion) -> float:
    """Probabilidad del consenso de casas sin margen, la misma vara para todas las categorías."""
    return v2._p(op)


def elegible(op: Opcion) -> bool:
    if not (math.isfinite(op.price) and op.price >= CUOTA_PATA_MIN):
        return False
    dep, mercado = deporte(op), op.cand.market
    if mercado not in MERCADOS.get(dep, set()):
        return False
    p = p_pata(op)
    if not (P_PATA[0] <= p <= P_PATA[1]):
        return False
    return not (dep == "tenis" and mercado == "h2h" and p < P_TENIS_GANADOR)


@dataclass(frozen=True)
class Boleto:
    nivel: Nivel
    legs: tuple[Opcion, ...]
    cuota: float
    p: float


def _podar(lista: list[Opcion]) -> list[Opcion]:
    """De un evento, la pata con menos margen (mayor p × cuota) de cada tramo de cuota.

    Quedarse con las más probables dejaba solo cuotas de 1,15-1,25 y obligaba a añadir patas para llegar a la cuota.
    """
    mejor: dict[int, Opcion] = {}
    for o in sorted(lista, key=lambda o: (-p_pata(o) * o.price, -p_pata(o), o.cand.market, o.cand.selection, str(o.cand.line))):
        mejor.setdefault(sum(o.price >= t for t in _TRAMOS), o)
    return [mejor[t] for t in sorted(mejor)]


def _buscar(grupos: dict[str, list[Opcion]], nivel: Nivel) -> Boleto | None:
    """Máxima probabilidad conjunta con ``MIN_PATAS`` a ``nivel.patas_max`` eventos y cuota dentro del rango del nivel.

    Programación dinámica por evento: estado = (patas, cuota acumulada discretizada y topada en
    la mínima). Topar la cuota hace la búsqueda casi exacta y barata; la cuota real se comprueba
    al final contra el mínimo y el máximo (solo se pasa en días con muy pocos partidos).
    """
    qmin, qmax = math.log(nivel.cuota_min), math.log(nivel.cuota_max) + 1e-12
    tope = int(qmin / _PASO) + 1
    estados: dict[tuple[int, int], list[tuple[float, tuple, float]]] = {(0, 0): [(0.0, (), 0.0)]}
    for opts in grupos.values():
        nuevos = {k: list(v) for k, v in estados.items()}
        for (n, _), lista in estados.items():
            if n >= nivel.patas_max:
                continue
            for lp, legs, lq in lista:
                for o in opts:
                    q = lq + math.log(o.price)
                    celda = nuevos.setdefault((n + 1, min(int(q / _PASO), tope)), [])
                    celda.append((lp + math.log(p_pata(o)), legs + (o,), q))
                    celda.sort(key=lambda e: (-e[0], tuple(x.match_id for x in e[1])))
                    del celda[_HAZ:]
        estados = nuevos
    finales = [e for (n, _), lista in estados.items() if n >= MIN_PATAS for e in lista if qmin - 1e-12 <= e[2] <= qmax]
    if not finales:
        return None
    # Más probable; a igualdad, menos patas y mejor cuota (la entrada es determinista: eventos ordenados).
    lp, legs, lq = max(finales, key=lambda e: (round(e[0], 12), -len(e[1]), e[2]))
    p = math.exp(lp)
    if p < nivel.p_min:
        return None
    return Boleto(nivel, tuple(legs), math.exp(lq), p)


def armar(ops: list[Opcion]) -> tuple[list[Boleto], list[tuple[Nivel, str]]]:
    """Boletos de los cuatro niveles sin repetir eventos, y los niveles sin boleto con su motivo."""
    usados: set[str] = set()
    boletos, sin = [], []
    for nivel in NIVELES:
        grupos: dict[str, list[Opcion]] = {}
        for o in ops:
            if o.match_id not in usados and elegible(o):
                grupos.setdefault(o.match_id, []).append(o)
        grupos = {m: _podar(lista) for m, lista in sorted(grupos.items())}
        if len(grupos) < MIN_PATAS:
            sin.append((nivel, f"solo {len(grupos)} eventos con patas elegibles"))
            continue
        b = _buscar(grupos, nivel)
        if b is None:
            sin.append((nivel, f"ninguna combinación llega a p ≥ {nivel.p_min:.2f} con cuota {nivel.cuota_min:.2f}-{nivel.cuota_max:.2f}"))
            continue
        boletos.append(b)
        usados |= {o.match_id for o in b.legs}
    return boletos, sin


def a_plan(ops: list[Opcion], estado: str = "solo_referencia") -> v2.Plan:
    """Mismo formato que el v2 (``v2.Plan``) para reutilizar el sellado y la liquidación.

    ``target`` = cuota mínima del nivel (única por lote, como exige la tabla). ``estado`` lo decide quien
    sella: ``publicado`` en el lote diario con artefacto aprobado; ``solo_referencia`` en el resto.
    """
    boletos, sin = armar(ops)
    tickets = []
    for b in boletos:
        motivos = (f"nivel {b.nivel.nombre}: {len(b.legs)} patas, p ≥ {b.nivel.p_min:.2f}, cuota ≥ {b.nivel.cuota_min:.2f}",
                   "la combinación más probable del nivel, en mercados que cumplen lo prometido")
        tickets.append(v2.Ticket(b.nivel.cuota_min, b.legs, b.cuota, b.p, estrategia=ESTRATEGIA,
                                 version=VERSION, estado=estado, motivos=motivos, p_prudente=b.p))
    abst = tuple(v2.Abstencion(n.cuota_min, motivo) for n, motivo in sin)
    return v2.Plan(tuple(tickets), abst, {"niveles": [n.nombre for n in NIVELES],
                                          "elegibles": sum(1 for o in ops if elegible(o))})
