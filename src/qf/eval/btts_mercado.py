"""
Ambos marcan con la probabilidad del MERCADO (Pinnacle sin margen; si no cotiza los dos
lados, la media de las casas de los suscriptores): prueba de la ampliación 62-95 %.

Diseño (2026-12-27, pedido por el titular): hoy la probabilidad de ambos marcan sale de la
matriz de Dixon-Coles, que lo subestima ~2 puntos (auditoría 21-oct), y por eso el «no» no
pasó la prueba del 11-oct y el «sí» casi nunca llega al 62 %. Aquí se usa directamente
`escalera_datos.prob_mercado`, la misma función que recorta córners y tarjetas.

Datos: cuotas de PropLine guardadas en `odds_snapshots` desde el 23-oct (football-data no
trae ambos marcan). Para cada partido terminado se toma la última cotización de cada casa
recibida en las 6 h anteriores (MAX_EDAD_PRECIO) a la pasada de las 09:00 UTC que lo elige
(la última 09:00 ≤ saque − 15 min). El resultado solo se usa al evaluar.

Mismo CRITERIO que `alta_prob_calibracion` (fijado antes de ver resultados): tramos de
TRAMOS_AMPLIOS, real ≥ prometido − 2·SE en cada tramo con n ≥ MIN_N_TRAMO, y déficit global
≤ MAX_DEFICIT_PTS. Se publica solo con cuota de una casa de los suscriptores (`_ref_casa`).

Extracción (en el VPS, ver docs/btts_mercado_20261227.md) → CSV con columnas
match_id, league_id, kickoff_utc, sel, home_goals, away_goals, bookmaker, selection, price,
captured_at.

Uso: python -m qf.eval.btts_mercado .local/btts/filas.csv
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from ..publish import alta_prob as ap
from ..publish import escalera_datos as ed
from .alta_prob_calibracion import TRAMOS_AMPLIOS, evaluar


def _filas_partido(g: pd.DataFrame) -> list[dict]:
    return [{"bookmaker": r.bookmaker, "market": "btts", "selection": r.selection,
             "line": None, "price": float(r.price), "provider_updated_at": r.captured_at}
            for r in g.itertuples()]


def candidatos(raw: pd.DataFrame, prob_min: float = ap.PROB_MIN_EXT,
               prob_max: float = 0.95) -> pd.DataFrame:
    """Un candidato por partido y lado con probabilidad de mercado en [prob_min, prob_max]."""
    out = []
    for mid, g in raw.groupby("match_id"):
        filas = _filas_partido(g)
        f0 = g.iloc[0]
        ambos = int(f0.home_goals) > 0 and int(f0.away_goals) > 0
        for lado in ("yes", "no"):
            c = ap.Candidato("btts", lado, None, 0.0)
            p = ed.prob_mercado(filas, c)
            if p is None:
                continue
            precio, casa, _ = ed._ref_casa(filas, c)
            out.append({"match_id": mid, "league_id": f0.league_id, "sel": f0.sel,
                        "mercado": f"btts {lado}", "prob": p,
                        "pinnacle": any(ed.pk.canonical_book(r["bookmaker"]) == "pinnacle"
                                        for r in filas),
                        "con_cuota": precio is not None, "cuota": precio, "casa": casa,
                        "won": ambos if lado == "yes" else not ambos})
    f = pd.DataFrame(out)
    if f.empty:
        return f
    return f[(f["prob"] >= prob_min) & (f["prob"] <= prob_max)]


def run(csv: Path) -> dict:
    raw = pd.read_csv(csv)
    todos = candidatos(raw, prob_min=0.0, prob_max=1.0)
    f = candidatos(raw)
    pub = f[f["con_cuota"]]
    dias = max(1, pd.to_datetime(raw["sel"]).dt.date.nunique())
    return {
        "partidos_con_cuota": int(raw["match_id"].nunique()),
        "dias": dias,
        "tasa_ambos_marcan": round(float(todos[todos["mercado"] == "btts yes"]["won"].mean()) * 100, 2),
        "prob_media_si": round(float(todos[todos["mercado"] == "btts yes"]["prob"].mean()) * 100, 2),
        "candidatos_62_95": {m: int(n) for m, n in f["mercado"].value_counts().items()},
        "publicables_por_dia": {m: round(n / dias, 2) for m, n in pub["mercado"].value_counts().items()},
        "todo_el_rango": evaluar(todos, tramos_def=((0.0, 0.45), (0.45, 0.55), (0.55, 0.62))
                                 + TRAMOS_AMPLIOS),
        "prueba_62_95": evaluar(f, TRAMOS_AMPLIOS),
        "prueba_62_95_con_cuota": evaluar(pub, TRAMOS_AMPLIOS),
        "por_liga_no": (pub[pub["mercado"] == "btts no"].groupby("league_id")
                        .agg(n=("won", "size"), prometido=("prob", "mean"), real=("won", "mean"))
                        .round(3).reset_index().to_dict("records")),
    }


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("csv", type=Path)
    print(json.dumps(run(a.parse_args().csv), indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
