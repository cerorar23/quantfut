"""
Ambos marcan con una matriz de marcadores CON DEPENDENCIA anclada a Pinnacle (27-dic-2026).

Pregunta del titular: ¿hay un método mejor que Dixon-Coles para «Ambos marcan», sin
pretender ganarle al mercado? La auditoría del 21-oct vio que los datos piden a la vez
menos 0-0, más «ambos marcan» y menos goleadas, algo que la familia Poisson + tau no da.
Aquí se compara, en «ambos marcan», Dixon-Coles (lo desplegado) con el conteo Weibull
unido por cópula de Frank (Boshnakov, Kharrat y McHale, 2017; `model/structure.py`).

Las dos matrices se anclan IGUAL al mercado: (lambda, mu) por partido que reproducen el
1X2 y el más/menos 2,5 de Pinnacle sin margen (pesos 1 y 0,5, los de
`market_anchor._targets`), y se descarta el partido si el error máximo pasa de
`alta_prob.MAX_RESIDUO_AJUSTE_ALTA`. Solo cambia la forma de la matriz.

Sin fugas: la forma (c, kappa) y el rho de Dixon-Coles reajustado se estiman por máxima
verosimilitud del marcador exacto SOLO en las temporadas de ajuste; la prueba usa las
siguientes. El resultado solo se usa al evaluar. Criterio de `alta_prob_calibracion`,
fijado antes de ver los datos.

Uso: python -m qf.eval.btts_estructura [--cache .local/fd_cache]
"""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize

from ..config import settings
from ..model import structure as st
from ..model.devig import devig, two_way_devig
from ..publish import alta_prob as ap
from . import soft_vs_sharp as sv
from .alta_prob_calibracion import COLS, LIGAS, RHO_POR_DEFECTO, TRAMOS_AMPLIOS, evaluar

AJUSTE = ("1920", "2021", "2122")
PRUEBA = ("2223", "2324", "2425")
_PESOS = np.sqrt(np.array([1.0, 1.0, 1.0, 0.5]))
_BAJO = (st._H + st._A) <= 2            # marcadores con 2 goles o menos


@lru_cache(maxsize=64)
def _beta(c: float) -> np.ndarray:
    return st._weibull_beta(c)


def matriz(modelo: str, lam: np.ndarray, mu: np.ndarray, t: tuple) -> np.ndarray:
    if modelo == "dc":
        return st.dc_tau_matrix(lam, mu, t[0])
    c, kappa = t
    b = _beta(round(float(c), 6))
    return st.copula_matrix(st.weibull_marginal(lam, c, b), st.weibull_marginal(mu, c, b), kappa)


def _probs(m: np.ndarray) -> np.ndarray:
    """(local, empate, visitante, más de 2,5) de cada matriz."""
    ph = np.tril(np.ones((st.G + 1, st.G + 1)), -1)
    return np.stack([(m * ph).sum((1, 2)), np.trace(m, axis1=1, axis2=2),
                     (m * ph.T).sum((1, 2)), 1 - (m * _BAJO).sum((1, 2))], axis=1)


def anclar(modelo: str, t: tuple, obj: np.ndarray, iters: int = 20
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(lambda, mu, error máximo) por partido: Levenberg-Marquardt vectorizado."""
    ph, pd_, pa = obj[:, 0], obj[:, 1], obj[:, 2]
    sup = 0.5 * np.log(np.maximum(ph, 1e-6) / np.maximum(pa, 1e-6))
    tot = np.log(np.maximum(2.7 * (1 - pd_) / 0.75, 0.4))
    x = np.stack([tot / 2 + sup, tot / 2 - sup], axis=1)
    x = np.clip(x, np.log(0.05), np.log(6.0))
    h, amort = 1e-4, np.full(len(obj), 1e-3)

    def res(xx):
        return (_probs(matriz(modelo, np.exp(xx[:, 0]), np.exp(xx[:, 1]), t)) - obj) * _PESOS

    r = res(x)
    for _ in range(iters):
        j = np.stack([(res(x + [h, 0]) - r) / h, (res(x + [0, h]) - r) / h], axis=2)
        jtj = np.einsum("nki,nkj->nij", j, j) + amort[:, None, None] * np.eye(2)
        paso = np.linalg.solve(jtj, -np.einsum("nki,nk->ni", j, r)[:, :, None])[:, :, 0]
        xn = np.clip(x + paso, np.log(0.05), np.log(6.0))
        rn = res(xn)
        mejor = (rn ** 2).sum(1) < (r ** 2).sum(1)
        x[mejor], r[mejor] = xn[mejor], rn[mejor]
        amort = np.where(mejor, amort / 3, amort * 4)
    err = np.abs(r / _PESOS).max(axis=1)
    return np.exp(x[:, 0]), np.exp(x[:, 1]), err


def cargar(cache: Path) -> pd.DataFrame:
    raw, _ = sv.load_csvs(LIGAS, sv.DEFAULT_SEASONS, cache)
    df = sv._prepare(raw)
    df[COLS] = df[COLS].apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=COLS + ["FTHG", "FTAG"])
    df = df[(df[COLS] > 1.0).all(axis=1)].reset_index(drop=True)
    p = np.array([devig([a, b, c], settings.devig_method)
                  for a, b, c in df[["PSH", "PSD", "PSA"]].to_numpy()])
    po = np.array([two_way_devig(o, u, settings.devig_method)[0]
                   for o, u in df[["P>2.5", "P<2.5"]].to_numpy()])
    df[["ph", "pd", "pa"]] = p
    df["po"] = po
    df["hg"], df["ag"] = df["FTHG"].astype(int), df["FTAG"].astype(int)
    return df


def _obj(df: pd.DataFrame) -> np.ndarray:
    return df[["ph", "pd", "pa", "po"]].to_numpy(float)


def nll(modelo: str, t: tuple, df: pd.DataFrame) -> float:
    lam, mu, err = anclar(modelo, t, _obj(df))
    ok = err <= ap.MAX_RESIDUO_AJUSTE_ALTA
    m = matriz(modelo, lam[ok], mu[ok], t)
    hg, ag = np.minimum(df["hg"].to_numpy()[ok], st.G), np.minimum(df["ag"].to_numpy()[ok], st.G)
    return float(-np.mean(np.log(np.maximum(m[np.arange(ok.sum()), hg, ag], 1e-12))))


def ajustar(df: pd.DataFrame) -> dict:
    """Parámetros de forma por máxima verosimilitud del marcador, solo con `df` (ajuste)."""
    rho = optimize.minimize_scalar(lambda r: nll("dc", (r,), df), bounds=(-0.3, 0.2),
                                   method="bounded", options={"xatol": 1e-4})
    wb = optimize.minimize(lambda t: nll("wb", (float(t[0]), float(t[1])), df),
                           x0=[1.0, 0.5], method="Nelder-Mead",
                           options={"xatol": 1e-3, "fatol": 1e-6, "maxiter": 120})
    return {"rho_dc": float(rho.x), "nll_dc": float(rho.fun),
            "c": float(wb.x[0]), "kappa": float(wb.x[1]), "nll_wb": float(wb.fun)}


def btts(modelo: str, t: tuple, df: pd.DataFrame) -> pd.DataFrame:
    lam, mu, err = anclar(modelo, t, _obj(df))
    m = matriz(modelo, lam, mu, t)
    si = 1 - m[:, 0, :].sum(1) - m[:, :, 0].sum(1) + m[:, 0, 0]
    return pd.DataFrame({"match": df["match"], "season": df["season"], "si": si,
                         "ok": err <= ap.MAX_RESIDUO_AJUSTE_ALTA,
                         "ambos": (df["hg"] > 0) & (df["ag"] > 0)})


def _filas(b: pd.DataFrame) -> pd.DataFrame:
    b = b[b["ok"]]
    si = pd.DataFrame({"mercado": "btts yes", "prob": b["si"], "won": b["ambos"]})
    no = pd.DataFrame({"mercado": "btts no", "prob": 1 - b["si"], "won": ~b["ambos"]})
    return pd.concat([si, no], ignore_index=True)


def informe(b: pd.DataFrame, dias: int) -> dict:
    f = _filas(b)
    ok = b[b["ok"]]
    y, p = ok["ambos"].to_numpy(float), np.clip(ok["si"].to_numpy(), 1e-9, 1 - 1e-9)
    alta = f[(f["prob"] >= ap.PROB_MIN_EXT) & (f["prob"] <= 0.95)]
    return {"partidos": int(len(ok)), "sin_ajuste": int((~b["ok"]).sum()),
            "logloss": round(float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))), 5),
            "prob_media_si": round(float(p.mean()) * 100, 2),
            "real_si": round(float(y.mean()) * 100, 2),
            "por_tramo_si": evaluar(f[f["mercado"] == "btts yes"],
                                    ((0.0, 0.45), (0.45, 0.55), (0.55, 0.62)) + TRAMOS_AMPLIOS),
            "candidatos_62_95": {k: int(v) for k, v in alta["mercado"].value_counts().items()},
            "por_dia": {k: round(v / dias, 3)
                                    for k, v in alta["mercado"].value_counts().items()},
            "prueba_62_95": evaluar(alta, TRAMOS_AMPLIOS)}


def run(cache: Path) -> dict:
    df = cargar(cache)
    aj, pr = df[df["season"].isin(AJUSTE)], df[df["season"].isin(PRUEBA)]
    par = ajustar(aj)
    dias = int(pd.to_datetime(pr["date"]).dt.date.nunique())
    brazos = {"dc_produccion": ("dc", (RHO_POR_DEFECTO,)),
              "dc_reajustado": ("dc", (par["rho_dc"],)),
              "weibull_frank": ("wb", (par["c"], par["kappa"]))}
    out = {"partidos_ajuste": int(len(aj)), "partidos_prueba": int(len(pr)),
           "dias_prueba": dias, "parametros": par,
           "nll_marcador_prueba": {k: round(nll(m, t, pr), 5) for k, (m, t) in brazos.items()}}
    bs = {k: btts(m, t, pr) for k, (m, t) in brazos.items()}
    out["brazos"] = {k: informe(b, dias) for k, b in bs.items()}
    # Diferencia pareada de log-loss frente a lo desplegado, con IC95 por bloques semanales.
    base = bs["dc_produccion"]
    semana = pd.to_datetime(pr["date"]).dt.to_period("W").astype(str).to_numpy()
    for k in ("dc_reajustado", "weibull_frank"):
        ok = (base["ok"] & bs[k]["ok"]).to_numpy()
        y = base["ambos"].to_numpy(float)[ok]

        def ll(s):
            q = np.clip(s.to_numpy()[ok], 1e-9, 1 - 1e-9)
            return -(y * np.log(q) + (1 - y) * np.log(1 - q))
        d = pd.Series(ll(base["si"]) - ll(bs[k]["si"])).groupby(semana[ok]).sum()
        rng = np.random.default_rng(0)
        boot = [d.sample(len(d), replace=True, random_state=rng.integers(1 << 31)).sum() / ok.sum()
                for _ in range(2000)]
        out["brazos"][k]["mejora_logloss_vs_produccion"] = {
            "media": round(float(d.sum() / ok.sum()), 6),
            "ic95": [round(float(np.percentile(boot, 2.5)), 6),
                     round(float(np.percentile(boot, 97.5)), 6)]}
    return out


def cargar_vivo(csv: Path) -> pd.DataFrame:
    """1X2 y 2,5 de Pinnacle de PropLine a la hora de selección (extracción en docs/btts_estructura_20261227.md)."""
    raw = pd.read_csv(csv)
    raw["k"] = raw["market"] + ":" + raw["selection"]
    w = raw.pivot_table(index=["match_id", "league_id", "sel", "home_goals", "away_goals"],
                        columns="k", values="price").reset_index()
    need = ["h2h:home", "h2h:draw", "h2h:away", "totals:over", "totals:under"]
    w = w.dropna(subset=need).reset_index(drop=True)
    p = np.array([devig([a, b, c], settings.devig_method) for a, b, c in w[need[:3]].to_numpy()])
    w[["ph", "pd", "pa"]] = p
    w["po"] = [two_way_devig(o, u, settings.devig_method)[0] for o, u in w[need[3:]].to_numpy()]
    w["hg"], w["ag"] = w["home_goals"].astype(int), w["away_goals"].astype(int)
    return w.rename(columns={"match_id": "match"}).assign(season="vivo", date=w["sel"])


def run_vivo(csv: Path, c: float, kappa: float, rho: float = RHO_POR_DEFECTO) -> dict:
    """Prueba fuera de tiempo (23-oct a hoy, todas las ligas) con los parámetros YA ajustados."""
    df = cargar_vivo(csv)
    dias = int(pd.to_datetime(df["sel"]).dt.date.nunique())
    return {"partidos": int(len(df)), "dias": dias,
            "brazos": {k: informe(btts(m, t, df), dias) for k, (m, t) in
                       {"dc_produccion": ("dc", (rho,)), "weibull_frank": ("wb", (c, kappa))}.items()}}


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--cache", type=Path, default=Path(".local/fd_cache"))
    print(json.dumps(run(a.parse_args().cache), indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
