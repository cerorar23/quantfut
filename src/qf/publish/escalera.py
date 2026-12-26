"""
Reto escalera: cada escalón apuesta TODO el saldo a un pronóstico; el reto se
completa al ganar sus escalones (3 a 6) y se pierde al fallar uno (pedido del
usuario, 2026-10-08). Es una apuesta combinada en la que cada partido se elige
cuando el anterior ya terminó.

LO QUE DECÍA LA REGLA DE PARTIDA Y LO QUE SE MIDIÓ
---------------------------------------------------
La regla del usuario: cuotas de 1,25 a 1,40, de 5 a 7 pasos, retirar la
inversión al llegar a ×2,5 y no forzar escalones. La probabilidad que daba
salía de la cuota (1 / cuota), es decir, CON el margen de la casa.

Medido sobre football-data (7 ligas, 2019-2025, pre-cierre, mejor de bet365 y
1xBet; `eval/escalera_prueba.py`): en 1,25-1,40 la probabilidad real (Pinnacle
sin margen) es 72,6 % y se acierta el 74,3 %, pero cada escalón pierde un
−3,4 % de valor esperado, y la escalera lo multiplica: 6 pasos se completan el
15,7 % de las veces y dejan −23,7 % por reto (−19,2 % retirando a ×2,5).

LA REGLA DESDE EL 2026-10-08 (decisión del usuario)
--------------------------------------------------
Se elige el escalón MÁS PROBABLE con cuota 1,25-1,40, sin filtro de valor:
con el filtro (cuota ≥ precio justo) salían muy pocos. Medido antes de
cambiarlo (`eval/escalera_prueba.py`, regla "rango_mas_probable"): −11,5 %
por reto a 3 pasos y −26 % a 6, porque el margen de la casa se queda en cada
escalón. Se publica igual, con su historial entero, y el valor esperado de
cada escalón se guarda y se enseña.

1. Probabilidad real: de Pinnacle sin margen (1X2, goles, ambos anotan,
   hándicap) o, en córners y tarjetas, del modelo estadístico
   `model/estadisticas_mercado.py` (equipos, liga y árbitro, sin cuotas).
   Solo líneas que pasaron la prueba de calibración.
2. `EV_MIN` = None: sin filtro de valor (se puede volver a poner un número).
3. La cuota es la mejor de las casas de la lista (`SOFT_BOOKS`) en el mismo
   instante: es la que se puede tomar y la que sube el saldo.
4. Un escalón al día como máximo por reto y solo cuando el anterior está
   liquidado. Si ningún partido cumple, no se apuesta: un reto puede durar semanas.
5. Freeroll: al llegar a `FREEROLL_X` veces el stake se retira la inversión y
   el resto sigue sin riesgo propio.
6. Retos de 3 a 6 escalones, varios a la vez (decisión del usuario,
   2026-10-08). Acortar sube el % de retos completados pero
   NO el valor esperado (con escalones a precio justo es el mismo a cualquier
   longitud): solo cambia la varianza.
7. Hándicap asiático protector (+1, +1,5, +2...) solo en las líneas que
   pasaron la prueba de calibración (`eval/escalera_handicap.py`).

Lo que NO promete: elegir por probabilidad sube el acierto por escalón, no
el valor esperado; con el margen de la casa, la escalera pierde de media.

LA REGLA DESDE EL 2026-10-28 (decisión del usuario): RETO AL 80 % EN 7 DÍAS
---------------------------------------------------------------------------
El usuario pide que el reto COMPLETO se cumpla al menos el 80 % de las veces,
que busque el acierto y no la cuota, que pueda esperar al pronóstico seguro y
que dure como mucho 7 días (varios escalones un día o terminar en 2-3 días).

Matemática. Con escalones independientes y calibrados, P(completar) = ∏ p_i.
Con el mercado calibrado P × cobro ≈ 1 − margen: no hay combinación que suba P
sin bajar el cobro (Dubins y Savage: en un juego desfavorable, menos apuestas
es mejor). Por eso el reto tiene DOS escalones y un presupuesto de
probabilidad: cada escalón exige p ≥ (PROB_RETO / ∏ p elegidos)^(1/faltan)
(`umbral`), de modo que al terminar ∏ p ≥ 0,80 siempre; un primer escalón muy
seguro deja margen al segundo (0,95 → 0,842). Lo que más resta no son los
fallos sino quedarse sin segundo escalón en la ventana (`DIAS_MAX`): pasado
el plazo el reto queda «expirado» (no pierde dinero, no cuenta como cumplido).

- 2 escalones, hasta `POR_DIA` = 2 el mismo día en partidos distintos (es lo
  mismo que una combinada de los dos) y como mucho `DIAS_MAX` = 7 días.
- El MÁS PROBABLE primero (mide algo mejor que el de más valor: 85,9 % frente
  a 84,3 % de retos cumplidos con fútbol + tenis 2019-2025).
- Cuota ≥ 1,03 y como mucho 95 % por escalón en fútbol y NBA (`PROB_MAX`, lo
  calibrado) y 97 % en tenis (`PROB_MAX_DEPORTE`).
- Fútbol, NBA (ganador) y tenis (ganador): los dos últimos desde el archivo
  PropLine compartido (`escalera_ext.py`), con Pinnacle sin margen.
- Un reto abierto a la vez: el siguiente empieza cuando se cierra.
- Los retos abiertos con una regla anterior (`prob_objetivo` NULL) terminan
  con su rango de cuota y el más probable.

Medido (`python -m qf.eval.escalera_multideporte`; football-data 7 ligas,
NBA ganador al cierre de bet365 vía BetsAPI, tenis ATP/WTA de Tennis-Data con
Pinnacle sin margen y la cuota de bet365; el plazo cuenta desde el primer
escalón): fútbol + tenis 2019-2025, 539 retos, 85,9 % cumplidos, 10,6 %
fallidos, 3,5 % expirados, 2,0 días de media, cobro ×1,14 (+1,8 % por reto,
sin valor demostrado). Fútbol + NBA + tenis oct-2023 a may-2025: 230 retos,
84,3 % cumplidos, 0,9 % expirados, −3,3 % por reto. Con 3 escalones expira
uno de cada cuatro (63 % cumplidos). Solo fútbol con 1X2 y goles 2,5: 41 %
cumplidos y 52 % expirados: la regla necesita tenis y NBA, o las líneas de
vivo (hándicap, goles 1,5/3,5, córners), para no expirar.

LA REGLA DESDE EL 2026-12-26 (decisión del usuario): ×2 · ×3,50 · ×4,50 · ×6 · ×7 · ×9 EN 10 DÍAS
-----------------------------------------------------------------------------------------------
Los objetivos anteriores (×2 a ×20) se jugaban con hasta 6 escalones de ≈ 1,25: se completó el
26 % y los de ×4,5 a ×20 no podían pagar más de ×3,9. Ahora (`docs/escalera_cobros_20261226.md`):

- **Cuotas de 1,30 a 1,40** (`CUOTA_PASO`, decisión del usuario del mismo día): de 4 a 7 pasos que se
  aciertan ≈ 73 % cada uno. Probabilidad × cobro ≈ (1 − margen)^pasos: con 2-4 pasos de más cuota se
  completaba 0,2 puntos más, pero cada paso se acertaba el 58 %. El ×2 va en 2 pasos de ≈ 1,42.
- **La cuota que falta se reparte** entre los pasos que quedan (`cuota_por_paso`) y se toma el MÁS
  PROBABLE que la da: el último paso siempre alcanza el objetivo. Si un aplazamiento deja menos días
  que pasos, se reparte entre los días y la cuota puede pasar de 1,40.
- **Precio casi justo** (`EV_MIN`): probabilidad × cuota ≥ 0,98. Si hoy no hay ninguno y sobran
  días, se espera; sin días de sobra vale el más probable.
- **Sin freeroll:** retirar la inversión a ×2,5 obligaba a recuperarla después y alejaba el objetivo.
- Solo mercados medidos en ese rango (`MERCADOS_COBRO`). En las líneas de NBA no se toma un
  precio mejor que el justo (`EV_MAX_CONSENSO`).

Los retos con esta regla son los que llevan `target_cuota` y `ev_min`. Los anteriores terminan con
la suya.

Este módulo es la parte pura. La base de datos está en `escalera_datos.py`.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from .alta_prob import Candidato

# Rediseño del 2026-11-07/08 (decisión del usuario): el reto apunta a un MÚLTIPLO DE COBRO
# (`TARGETS`), con hasta `MAX_ESCALONES` escalones de uno en uno, cuota 1,25-2,10 y
# probabilidad mínima por escalón `PROB_MIN`. Los retos abiertos con la regla del 80 %
# (`prob_objetivo` = 0,80, sin `target_cuota`) terminan con la suya.
# Desde el 2026-12-26: cobro → pasos previstos.
PASOS: dict[float, int] = {2.0: 2, 3.5: 4, 4.5: 5, 6.0: 6, 7.0: 6, 9.0: 7}
TARGETS: tuple[float, ...] = tuple(PASOS)
MAX_ESCALONES: int = max(PASOS.values())
# Cuota de cada escalón en la regla de cobros. Solo se pasa del máximo si lo que falta no cabe (`_elegir_cobro`).
CUOTA_PASO: tuple[float, float] = (1.30, 1.40)
# Límites absolutos (y rango por defecto de los retos anteriores).
CUOTA_MIN = 1.15
CUOTA_MAX = 2.50
# Lo que un escalón puede pagar de más cuando la cuota que le toca no cabe en `CUOTA_PASO`.
HOLGURA_CUOTA = 1.05
# Probabilidad mínima por escalón con la regla de cobros.
PROB_MIN_PASO = 0.45
# Probabilidad mínima por escalón de los retos ya abiertos con la regla del 2026-11-08.
PROB_MIN = 0.69
# Presupuesto de probabilidad que se guarda en los retos nuevos (PROB_MIN al cuadrado).
PROB_RETO = 0.4761
# Tope por escalón en esa regla: hasta aquí llegan los tramos de calibración
# de hándicap y alta probabilidad (0,90-0,95); por encima no está medido.
PROB_MAX = 0.95
# Por deporte: el tenis está calibrado hasta 0,97 (Tennis-Data 2019-2026, Pinnacle
# sin margen: 95-100 % prometido 95,8 %, real 98,0 %, n=201; eval/escalera_multideporte).
PROB_MAX_DEPORTE = {"futbol": PROB_MAX, "nba": PROB_MAX, "tenis": 0.97}
# Objetivos posibles por orden (sustituye a las longitudes fijas de la regla anterior).
LONGITUDES: tuple[float | int, ...] = TARGETS
# Escalones de un mismo reto que se pueden elegir el mismo día (partidos distintos).
POR_DIA = 1
# Días que un reto puede seguir abierto desde que se crea; luego, «expirado».
DIAS_MAX = 10
STAKE = Decimal("10.00")
# None: el saldo entero sigue hasta el objetivo. Retirar la inversión a ×2,5 (regla anterior, que
# conservan sus retos) bajaba la probabilidad de llegar.
FREEROLL_X: float | None = None
# Margen máximo que se paga por escalón: probabilidad × cuota − 1 ≥ −2 %.
EV_MIN: float = -0.02
# Tope en las líneas de NBA, cuya probabilidad sale del consenso de casas: si una paga más que el precio
# justo, suele fallar el consenso (medido: de 1 a 7 puntos menos de lo prometido) y al buscar el más probable
# entre cientos de líneas salían justo esas.
EV_MAX_CONSENSO: float = 0.0
MAX_EDAD_PRECIO = timedelta(hours=6)
HORIZONTE = timedelta(hours=36)
# Líneas de goles candidatas: las validadas para alta probabilidad más la 2,5,
# que es la línea que Pinnacle cotiza directamente (sin ajuste).
LINEAS_GOLES: tuple[tuple[str, float], ...] = (
    ("over", 0.5), ("over", 1.5), ("under", 2.5), ("over", 2.5),
    ("under", 3.5), ("under", 4.5), ("under", 5.5))
# Hándicap asiático: solo líneas enteras y medias (las de cuarto liquidan
# medias ganadas/perdidas). Prueba histórica del 2026-10-08
# (eval/escalera_handicap.py, firma d5cbc3151164, rho −0,0613, criterio de
# alta probabilidad): pasan −1, −0,5, 0, +0,5, +1, +1,5 y +2 (las protectoras
# se aciertan ~1 punto MÁS de lo prometido: +1 79,55→80,72; +1,5 79,94→80,98;
# +2 81,87→82,97). −1,5 no pasa (66,69→64,21) y queda fuera. Añadir una
# línea exige repetir la prueba.
LINEAS_HANDICAP: tuple[float, ...] = (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
MERCADOS = ("h2h", "totals", "team_totals_home", "team_totals_away", "spreads",
            "btts", "corners", "cards", "corners_home", "corners_away")
# El reto también acepta la doble oportunidad (rediseño 2026-11-08); el parley la suma aparte.
# Desde 2026-11-10 también el total y el hándicap de juegos de tenis (`escalera_ext`; en NBA ya
# valen `totals` y `spreads`).
MERCADOS_RETO = MERCADOS + ("double_chance", "total_games", "handicap_games")
# Mercados de la regla de cobros: los medidos con probabilidad de 0,45 a 0,95. Quedan fuera ambos
# marcan (margen del 6 %), córners y tarjetas (prometen de más) y las líneas de juegos de tenis.
MERCADOS_COBRO: dict[str, frozenset[str]] = {
    "futbol": frozenset({"h2h", "double_chance", "spreads", "totals", "team_totals_home", "team_totals_away"}),
    "nba": frozenset({"h2h", "spreads", "totals"}),
    "tenis": frozenset({"h2h"}),
}
# Mercados del modelo estadístico (se liquidan con la estadística del partido).
ESTADISTICOS = ("corners", "cards", "corners_home", "corners_away")
# Ambos anotan desde el ajuste de goles de Pinnacle. Prueba histórica del
# 2026-10-08 (eval/escalera_estadistica.py --goles, firma d5cbc3151164,
# criterio de alta probabilidad): "sí" pasa (n=1.220, 62,82 % prometido,
# 65,33 % real); "no" no pasa (n=468, 62,71 → 58,12) y queda fuera.
BTTS_LADOS: tuple[str, ...] = ("yes",)
_CENT = Decimal("0.01")


@dataclass(frozen=True)
class Opcion:
    """
    Un candidato con la cuota que de verdad se puede tomar. En NBA y tenis
    (`escalera_ext`) `match_id` es «deporte:id de PropLine» y `evento` lleva lo
    que no está en `matches`: (id de PropLine, deporte de PropLine, inicio,
    local, visitante).
    """
    match_id: str
    cand: Candidato
    price: float
    book: str
    odds_source: str = ""
    odds_as_of: datetime | None = None
    deporte: str = "futbol"
    evento: tuple | None = None

    @property
    def ev(self) -> float:
        return self.cand.prob * self.price - 1.0


def prob_handicap(p: dict[str, float], m, lado: str, linea: float) -> float | None:
    """
    Probabilidad justa de `lado` con hándicap asiático `linea`, condicionada a
    que no haya devolución. 0 y ±0,5 salen exactas del 1X2; el resto, de la
    matriz de marcadores `m` del ajuste de goles (None si el ajuste falló).
    """
    if linea == 0.0:
        return p[lado] / (p["home"] + p["away"])
    if linea == 0.5:
        return p[lado] + p["draw"]
    if linea == -0.5:
        return p[lado]
    if m is None:
        return None
    from ..model.pricing import market_asian_handicap
    return market_asian_handicap(m, linea if lado == "home" else -linea)[lado]


def candidatos_handicap(p: dict[str, float], m, lineas: tuple[float, ...] | None = None
                        ) -> list[Candidato]:
    lineas = LINEAS_HANDICAP if lineas is None else lineas
    out = []
    for lado in ("home", "away"):
        for linea in lineas:
            prob = prob_handicap(p, m, lado, linea)
            if prob is not None:
                out.append(Candidato("spreads", lado, linea, prob))
    return out


def texto_handicap(selection: str, line: float, local: str, visitante: str) -> str:
    equipo = local if selection == "home" else visitante
    if line == 0:
        return f"{equipo} gana (empate devuelve)"
    if line == 0.5:
        return f"{equipo} o empate"
    if line == -0.5:
        return f"Gana {equipo}"
    return f"{equipo} {'+' if line > 0 else ''}{f'{line:g}'.replace('.', ',')} (hándicap asiático)"


@dataclass(frozen=True)
class Abierto:
    """Un reto que necesita escalón (`reto_id` None: uno nuevo de `objetivo` pasos)."""
    reto_id: int | None
    ganados: int
    objetivo: int = MAX_ESCALONES
    prob_ganada: float = 1.0           # ∏ p de los escalones elegidos que cuentan
    prob_objetivo: float | None = PROB_RETO   # None: regla anterior (rango de cuota)
    cuota_min: float = CUOTA_MIN
    cuota_max: float = CUOTA_MAX
    target_cuota: float | None = None
    saldo_actual: Decimal = Decimal("10.00")
    ev_min: float | None = None        # con `target_cuota`: regla de cobros del 2026-12-26
    dias_restantes: int | None = None  # días en los que aún se puede elegir, contando hoy


def _faltan(reto: Abierto) -> int:
    """Escalones que quedan, o los días que quedan si son menos (uno por día)."""
    pasos = reto.objetivo - reto.ganados
    return max(1, pasos if reto.dias_restantes is None else min(pasos, reto.dias_restantes))


def cuota_por_paso(reto: Abierto) -> float:
    """La cuota que le toca al siguiente escalón: lo que falta para el objetivo, a partes iguales."""
    falta = float(STAKE) * float(reto.target_cuota) / float(reto.saldo_actual)
    return falta ** (1.0 / _faltan(reto))


def prob_completar(target: float, pasos: int, ganados: int = 0, saldo: Decimal = STAKE) -> float:
    """
    Probabilidad de que el reto llegue a su objetivo desde `saldo`, pagando el margen máximo en cada
    paso que falta. No usa el escalón en juego: así no delata el pronóstico VIP.
    """
    falta = float(STAKE) * float(target) / float(saldo)
    return min(1.0, (1.0 + EV_MIN) ** max(0, pasos - ganados) / falta)


def apta(o: Opcion) -> bool:
    """Lo que admite la regla de cobros, sin mirar el margen mínimo (`EV_MIN` se exige al elegir)."""
    if o.deporte == "nba" and o.cand.market != "h2h" and o.ev > EV_MAX_CONSENSO:
        return False
    return (o.cand.market in MERCADOS_COBRO.get(o.deporte, frozenset())
            and CUOTA_PASO[0] <= o.price <= CUOTA_MAX
            and PROB_MIN_PASO <= o.cand.prob <= PROB_MAX_DEPORTE.get(o.deporte, PROB_MAX))


def _elegir_cobro(opciones: list[Opcion], reto: Abierto, usados: set[str]) -> Opcion | None:
    toca = cuota_por_paso(reto)
    maxima = CUOTA_PASO[1] if toca <= CUOTA_PASO[1] else toca * HOLGURA_CUOTA
    dentro = [o for o in opciones if o.match_id not in usados and apta(o)
              and toca - 1e-9 <= o.price <= maxima]
    justas = [o for o in dentro if o.ev >= reto.ev_min]
    if not justas and reto.dias_restantes is not None and reto.dias_restantes > _faltan(reto):
        return None                    # sobran días: mejor esperar un precio justo
    return max(justas or dentro, key=_orden, default=None)


def umbral(prob_objetivo: float, prob_ganada: float, restantes: int) -> float:
    """
    Probabilidad mínima del siguiente escalón para que el reto entero quede en
    ≥ `prob_objetivo`: lo que falta se reparte a partes iguales entre los
    `restantes`. No baja nunca de `PROB_MIN`.
    """
    if restantes <= 0:
        return PROB_MIN
    return max(PROB_MIN, (prob_objetivo / prob_ganada) ** (1.0 / restantes))


def valida(o: Opcion, cuota_min: float = CUOTA_MIN, cuota_max: float = CUOTA_MAX,
           ev_min: float | None = None, prob_min: float = 0.0, prob_max: float = 1.0) -> bool:
    return (o.cand.market in MERCADOS_RETO and cuota_min <= o.price <= cuota_max
            and prob_min <= o.cand.prob <= prob_max and (ev_min is None or o.ev >= ev_min))


def _orden(o: Opcion) -> tuple:
    """El más probable; a igualdad, el de más valor y la cuota más alta."""
    return (round(o.cand.prob, 6), round(o.ev, 6), o.price)


def elegir(opciones: list[Opcion], reto: Abierto,
           usados: set[str] = frozenset()) -> Opcion | None:
    """El escalón de `reto` entre las opciones de partidos no `usados`."""
    if reto.target_cuota is not None and reto.ev_min is not None:
        return _elegir_cobro(opciones, reto, usados)
    if reto.prob_objetivo is None:
        # Regla anterior: solo fútbol, como cuando se abrió el reto.
        opciones = [o for o in opciones if o.deporte == "futbol"]
        prob_min = 0.0
    elif reto.target_cuota is not None:
        prob_min = PROB_MIN
    else:
        # Reto del 80 % ya abierto: sigue con su presupuesto de probabilidad.
        prob_min = umbral(reto.prob_objetivo, reto.prob_ganada, max(1, reto.objetivo - reto.ganados))
    dentro = [o for o in opciones if o.match_id not in usados
              and valida(o, reto.cuota_min, reto.cuota_max, prob_min=prob_min,
                         prob_max=PROB_MAX_DEPORTE.get(o.deporte, PROB_MAX)
                         if reto.prob_objetivo is not None else 1.0)]
    return max(dentro, key=_orden, default=None)


def _del_dia(opciones: list[Opcion], reto: Abierto, usados: set[str]) -> list[Opcion]:
    """
    Los escalones de `reto` hoy: hasta POR_DIA en partidos distintos (uno solo
    en los retos de la regla anterior). Cada uno gasta su parte del presupuesto
    como si el anterior ya se hubiera ganado: es lo que hace falta para cobrar.
    """
    tope = POR_DIA if reto.prob_objetivo is not None else 1
    out: list[Opcion] = []
    saldo = reto.saldo_actual
    cobro = (Decimal("10.00") * Decimal(str(reto.target_cuota))) if reto.target_cuota is not None else None
    while len(out) < tope and reto.ganados < reto.objetivo:
        if cobro is not None and saldo >= cobro:
            break
        o = elegir(opciones, reto, usados)
        if o is None:
            break
        usados.add(o.match_id)
        out.append(o)
        saldo = _q(saldo * Decimal(str(o.price)))
        reto = replace(reto, ganados=reto.ganados + 1, prob_ganada=reto.prob_ganada * o.cand.prob,
                       saldo_actual=saldo)
    return out


def planificar(en_curso: list[Abierto], abiertos: list[int | float], opciones: list[Opcion],
               ocupados: set[str] = frozenset()
               ) -> list[tuple[int | None, int | float | None, list[Opcion]]]:
    """
    Reparto del día: [(reto_id, None, escalones)] para los retos que necesitan
    escalón y [(None, target_o_pasos, escalones)] para los retos nuevos.

    - `en_curso`: los retos que esperan su siguiente escalón (no vencidos); se
      sirven primero, el más avanzado antes. Que uno espere un precio justo no
      impide abrir los demás: cada objetivo busca una cuota distinta.
    - `abiertos`: objetivos de cobro que ya tienen un reto abierto con esta regla
      (también los que esperan resultado).
    - Un partido no se repite el mismo día ni coincide con un escalón aún sin
      liquidar (`ocupados`): dos retos no dependen del mismo resultado.
    """
    usados = set(ocupados)
    plan: list[tuple[int | None, int | float | None, list[Opcion]]] = []
    for reto in sorted(en_curso, key=lambda r: -r.ganados):
        escalones = _del_dia(opciones, reto, usados)
        if escalones:
            plan.append((reto.reto_id, None, escalones))
    ocupa = {float(x) for x in abiertos}
    for t in TARGETS:
        if t in ocupa:
            continue
        escalones = _del_dia(opciones, Abierto(None, 0, PASOS[t], target_cuota=t, ev_min=EV_MIN,
                                               dias_restantes=DIAS_MAX), usados)
        if escalones:
            plan.append((None, t, escalones))
    return plan


@dataclass(frozen=True)
class Paso:
    paso: int
    price: float
    outcome: str | None        # None: sin liquidar · 'win' · 'loss' · 'void'


def _q(x: Decimal) -> Decimal:
    return x.quantize(_CENT, rounding=ROUND_HALF_UP)


def estado(stake: Decimal, objetivo: int, freeroll_x: float | None,
           pasos: list[Paso], vencido: bool = False,
           target_cuota: float | None = None,
           cerrado: bool = False) -> dict:
    """
    El estado de un reto a partir de sus escalones, sin guardar nada:

    - 'esperando': el último escalón no está liquidado (`en_juego` es lo apostado).
    - 'en_curso': hace falta elegir el siguiente escalón.
    - 'completado' / 'fallido': cerrado; `ganancia` = lo cobrado − stake.
    - 'expirado': `vencido` (pasó DIAS_MAX) sin escalón pendiente ni completar;
      se cobra el saldo y no cuenta como cumplido.

    Un escalón 'void' (aplazado) o 'push' (hándicap entero devuelto) no cuenta
    y no mueve el saldo.
    """
    stake = Decimal(stake)
    saldo, retirado, ganados = stake, Decimal("0"), 0
    meta = _q(stake * Decimal(str(target_cuota))) if target_cuota is not None else None
    extra = {"target_cuota": target_cuota}
    for p in sorted(pasos, key=lambda p: p.paso):
        if p.outcome is None:
            if cerrado:
                break
            return {"estado": "esperando", "saldo": _q(saldo), "retirado": _q(retirado),
                    "ganados": ganados, "en_juego": _q(saldo), "ganancia": None, **extra}
        if p.outcome in ("void", "push"):
            continue
        if p.outcome == "loss":
            return {"estado": "fallido", "saldo": Decimal("0.00"), "retirado": _q(retirado),
                    "ganados": ganados, "en_juego": None, "ganancia": _q(retirado - stake), **extra}
        saldo = _q(saldo * Decimal(str(p.price)))
        ganados += 1
        if freeroll_x and retirado == 0 and saldo >= Decimal(str(freeroll_x)) * stake:
            retirado, saldo = stake, saldo - stake
        # Reto de cobro objetivo: se cierra al alcanzar el múltiplo o al llegar al tope de escalones.
        # Reto de la regla anterior: al ganar sus `objetivo` escalones.
        if ganados >= objetivo or (meta is not None and saldo + retirado >= meta):
            return {"estado": "completado", "saldo": _q(saldo), "retirado": _q(retirado),
                    "ganados": ganados, "en_juego": None,
                    "ganancia": _q(saldo + retirado - stake), **extra}
    if vencido or cerrado:
        return {"estado": "expirado", "saldo": _q(saldo), "retirado": _q(retirado),
                "ganados": ganados, "en_juego": None, "ganancia": _q(saldo + retirado - stake), **extra}
    return {"estado": "en_curso", "saldo": _q(saldo), "retirado": _q(retirado),
            "ganados": ganados, "en_juego": None, "ganancia": None, **extra}


CERRADOS = ("completado", "fallido", "expirado")


def resumen(retos: list[dict]) -> dict:
    """Historial de retos cerrados (también los expirados): cuántos se completan y lo que dejan."""
    cerrados = [r for r in retos if r["estado"] in CERRADOS]
    if not cerrados:
        return {"cerrados": 0, "completados": 0, "expirados": 0, "tasa_completados": None,
                "invertido": "0.00", "ganancia": "0.00", "roi": None}
    invertido = sum(Decimal(str(r["stake_inicial"])) for r in cerrados)
    ganancia = sum(Decimal(str(r["ganancia"])) for r in cerrados)
    completados = sum(1 for r in cerrados if r["estado"] == "completado")
    return {"cerrados": len(cerrados), "completados": completados,
            "expirados": sum(1 for r in cerrados if r["estado"] == "expirado"),
            "tasa_completados": round(completados / len(cerrados) * 100, 1),
            "invertido": str(_q(invertido)), "ganancia": str(_q(ganancia)),
            "roi": round(float(ganancia / invertido) * 100, 1)}


def texto_total(market: str, selection: str, line: float,
                local: str = "", visitante: str = "") -> str:
    cosa = {"corners": "córners", "cards": "tarjetas",
            "corners_home": f"córners de {local}",
            "corners_away": f"córners de {visitante}"}[market]
    return f"{'Más' if selection == 'over' else 'Menos'} de {f'{line:g}'.replace('.', ',')} {cosa}"


def texto_btts(selection: str) -> str:
    return "Ambos equipos marcan" if selection == "yes" else "No marcan los dos"
