"""
Córners por equipo con cuota real desde 1,20 (decisión del titular, 27-dic-2026).

Un pronóstico por partido: la línea de más probabilidad entre las validadas
(`estadisticas_mercado.LINEAS_HABILITADAS`) que alguna casa paga a 1,20 o más.

* Probabilidad: la MENOR entre el modelo y la media sin margen de las casas que cotizan los dos lados, la misma
  regla prudente de los demás córners (9-oct-2026). Entre 65 y 85 %.
* Cuota: la mediana de las casas, no la mejor: es un precio que de verdad ofrece una de ellas.
* Las cuotas se leen del archivo compartido de PropLine, con todas sus casas. En `odds_snapshots` solo entran
  Pinnacle y las casas de los suscriptores, que casi nunca cotizan estas líneas. No gasta peticiones.

Se guarda en `alta_prob_ext` y se sella y liquida con ella. Validación en `docs/corners_equipo_20261227.md`.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass
from datetime import datetime, timedelta

from ..config import settings
from ..db import query
from ..model import estadisticas_mercado as em
from ..model.devig import two_way_devig
from . import alta_prob as ap

PROB_MIN, PROB_MAX = 0.65, 0.85
CUOTA_MIN = 1.20
MERCADOS = ("corners_home", "corners_away")
_CONTRARIO = {"over": "under", "under": "over"}
_DESFASE_MAX = timedelta(minutes=15)      # el mismo margen de hora que la captura horaria

Precios = dict[tuple[str, str, float], dict[str, float]]      # (mercado, lado, línea) -> {casa: cuota}


@dataclass(frozen=True)
class Elegido:
    cand: ap.Candidato
    cuota: float
    casa: str
    fit: dict


def prob_mercado(precios: Precios, mercado: str, lado: str, linea: float) -> tuple[float, int] | None:
    """(probabilidad media sin margen, casas) de las que cotizan los dos lados; None si no hay ninguna."""
    a = precios.get((mercado, lado, linea), {})
    b = precios.get((mercado, _CONTRARIO[lado], linea), {})
    ps = [two_way_devig(a[c], b[c], settings.devig_method)[0] for c in sorted(a.keys() & b.keys())]
    return (sum(ps) / len(ps), len(ps)) if ps else None


def elegir(lam: tuple[float, float] | None, supremacia: float | None, precios: Precios,
           excluir: set[str] | frozenset = frozenset()) -> Elegido | None:
    if lam is None or not precios:
        return None
    dentro = []
    for mercado in MERCADOS:
        if mercado in excluir:
            continue
        for lado, linea in em.LINEAS_HABILITADAS[mercado]:
            casas = precios.get((mercado, lado, linea))
            if not casas or not em.disponible(mercado, lado, linea, supremacia):
                continue
            mercado_p = prob_mercado(precios, mercado, lado, linea)
            cuota = statistics.median_low(sorted(casas.values()))
            if mercado_p is None or cuota < CUOTA_MIN:
                continue
            modelo = em.prob(mercado, lam, lado, linea, supremacia)
            prob = min(modelo, mercado_p[0])
            if not PROB_MIN <= prob <= PROB_MAX:
                continue
            fit = {"motor": "corners_equipo", "modelo": round(modelo, 6), "mercado": round(mercado_p[0], 6),
                   "casas": mercado_p[1], "lambdas": [round(lam[0], 4), round(lam[1], 4)],
                   "supremacia": None if supremacia is None else round(supremacia, 4)}
            dentro.append(Elegido(ap.Candidato(mercado, lado, linea, prob), cuota,
                                  min(c for c, q in casas.items() if q == cuota), fit))
    return max(dentro, key=lambda e: (e.cand.prob, e.cuota, e.cand.market, e.cand.selection), default=None)


def precios_archivo(partidos: list[dict], now: datetime) -> dict[str, tuple[Precios, datetime]]:
    """match_id -> (cuotas de córners por equipo, recepción) de la última captura horaria recibida antes de `now`."""
    from ..ingest import propline_ingest as pi
    from ..ingest.odds_worker import match_events, match_meta
    if getattr(settings, "odds_provider", "the_odds_api") != "propline" or not partidos:
        return {}
    claves = {r["league_id"]: r["odds_api_key"] for r in query(
        "SELECT league_id, odds_api_key FROM leagues WHERE odds_api_key IS NOT NULL")}
    por_deporte: dict[str, list[str]] = {}
    for m in partidos:
        clave = claves.get(m["league_id"])
        if clave:
            por_deporte.setdefault(pi.ALIASES.get(clave, clave), []).append(m["match_id"])
    out = {}
    for deporte, ids in por_deporte.items():
        eventos, recibo = pi.newest(settings.propline_archive, f"/v1/sports/{deporte}/odds", now)
        if recibo is None:
            continue
        observado, meta = pi.parse_time(recibo["received_at"]), match_meta(ids)
        originales = {str(e["id"]): e for e in eventos}
        for ev, mid in match_events(pi.football_feed(eventos, recibo["received_at"]), meta, otras_fuentes=("propline",)):
            inicio = meta[mid]["kickoff_utc"]
            if observado >= inicio or abs(pi.parse_time(ev["commence_time"]) - inicio) > _DESFASE_MAX:
                continue
            precios: Precios = {}
            for f in pi.football_rows(originales[str(ev["id"])], mid, observado, inicio, "corners_equipo"):
                _, casa, mercado, lado, linea, cuota = f[:6]
                if mercado in MERCADOS:
                    precios.setdefault((mercado, lado, float(linea)), {})[casa] = float(cuota)
            if precios:
                out[mid] = (precios, observado)
    return out


def pronosticos(partidos: list[dict], now: datetime, modelos, excluir: set[str] | frozenset = frozenset()
                ) -> list[tuple[dict, Elegido, datetime]]:
    """[(partido, elegido, recepción de la cuota)]: como mucho uno por partido."""
    from . import escalera_datos as ed
    cuotas, out = precios_archivo(partidos, now), []
    for m in partidos:
        if m["match_id"] not in cuotas:
            continue
        precios, observado = cuotas[m["match_id"]]
        acc = modelos.de(m["league_id"], "corners")
        lam = acc.lambdas(now, m["home_team_id"], m["away_team_id"]) if acc is not None else None
        e = elegir(lam, ed.supremacia_modelo(m["match_id"]), precios, excluir)
        if e is not None:
            out.append((m, e, observado))
    return out
