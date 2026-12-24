"""
Prueba histórica de `model/mercados_derivados.CATALOGO` con el ajuste a Pinnacle pre-cierre de football-data (2019-2025).

CRITERIO (el de `alta_prob_calibracion`, fijado antes de medir): n ≥ 300; ningún tramo con n ≥ 100 a más de 2 errores por
debajo de lo prometido; déficit total ≤ 1 punto. El ajuste es el de `market_lambdas` (mismo coste) resuelto a la vez para todos
los partidos: comprobado contra él con una diferencia máxima de 2e-7.

Uso: python -m qf.eval.mercados_derivados [--rho -0.0347]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln

from ..config import settings
from ..model import mercados_derivados as md
from ..model.devig import devig, two_way_devig
from ..model.primer_tiempo import PROPORCION_1T
from . import soft_vs_sharp as sv
from .alta_prob_calibracion import COLS, LIGAS, MAX_DEFICIT_PTS, MIN_N_TRAMO, TRAMOS_AMPLIOS

G = 13
H, A = np.indices((G, G))
MIN_N = 300
_PESOS = np.sqrt([1, 1, 1, .5])          # los de `market_anchor._targets`


def matrices(lam: np.ndarray, mu: np.ndarray, rho: float) -> np.ndarray:
    k = np.arange(G)
    a, b = (np.exp(np.log(x)[:, None] * k - x[:, None] - gammaln(k + 1)) for x in (lam, mu))
    m = a[:, :, None] * b[:, None, :]
    m[:, 0, 0] *= 1 - lam * mu * rho
    m[:, 0, 1] *= 1 + lam * rho
    m[:, 1, 0] *= 1 + mu * rho
    m[:, 1, 1] *= 1 - rho
    return m / m.sum((1, 2), keepdims=True)


def ajustar(objetivo: np.ndarray, rho: float) -> tuple[np.ndarray, np.ndarray]:
    """(lambdas, residuo) por Gauss-Newton; `objetivo`: local, empate, visita, más de 2,5."""
    zonas = (H > A, H == A, H < A, H + A > 2.5)

    def error(x):
        m = matrices(np.exp(x[:, 0]), np.exp(x[:, 1]), rho)
        return np.stack([m[:, z].sum(1) for z in zonas], 1) - objetivo

    sup = .4 * np.log(objetivo[:, 0] / objetivo[:, 2])
    x = np.stack([np.log(1.35) + sup, np.log(1.35) - sup], 1)
    for _ in range(25):
        r = error(x) * _PESOS
        jac = np.stack([(error(x + np.eye(2)[k] * 1e-5) * _PESOS - r) / 1e-5 for k in (0, 1)], 2)
        normal = np.einsum('nij,nik->njk', jac, jac) + np.eye(2) * 1e-9
        x = x - np.clip(np.linalg.solve(normal, np.einsum('nij,ni->nj', jac, r)[..., None])[..., 0], -.5, .5)
    return np.exp(x), np.abs(error(x)).max(1)


def _prob(o: md.Opcion, m: np.ndarray, lm: np.ndarray) -> np.ndarray:
    if o.market in md._SEGUNDA:
        return np.array([md.prob(o, lam, mu, 0.0, m[0]) for lam, mu in lm])
    return m[:, md._gana(o, H, A)].sum(1)


def run(rho: float = -0.0347, cache_dir: Path = Path('.local/fd_cache')) -> dict:
    raw, dataset = sv.load_csvs(LIGAS, sv.DEFAULT_SEASONS, cache_dir)
    df = sv._prepare(raw)
    df[COLS] = df[COLS].apply(pd.to_numeric, errors='coerce')
    df = df.dropna(subset=COLS)
    df = df[(df[COLS] > 1).all(axis=1)]
    objetivo = np.array([[*devig([a, b, c], settings.devig_method), two_way_devig(o, u, settings.devig_method)[0]]
                         for a, b, c, o, u in df[COLS].to_numpy(float)])
    lm, _ = ajustar(objetivo, rho)
    m = matrices(lm[:, 0], lm[:, 1], rho)
    marcador = df[['FTHG', 'FTAG']].astype(int).to_numpy()
    descanso = df[['HTHG', 'HTAG']].apply(pd.to_numeric, errors='coerce').to_numpy(float)
    salida = {}
    for o in md.CATALOGO:
        p = _prob(o, m, lm)
        dentro = np.flatnonzero((p >= md.PROB_MIN) & (p <= md.PROB_MAX))
        pares = []
        for i in dentro:
            ht = (None, None) if np.isnan(descanso[i]).any() else tuple(int(x) for x in descanso[i])
            r = md.liquidar(o, int(marcador[i, 0]), int(marcador[i, 1]), *ht)
            if r is not None:
                pares.append((p[i], r == 'win'))
        pr, gana = np.array(pares, float).reshape(-1, 2).T
        falla = False
        for lo, hi in TRAMOS_AMPLIOS:
            t = (pr >= lo) & (pr < hi)
            if t.sum() >= MIN_N_TRAMO:
                q = pr[t].mean()
                falla |= bool(gana[t].mean() < q - 2 * np.sqrt(q * (1 - q) / t.sum()))
        dif = 100 * (gana.mean() - pr.mean()) if len(pr) else float('nan')
        salida[f'{o.market} {o.selection} {o.line or ""}'.strip()] = {
            'n': len(pr), 'prometido': round(100 * pr.mean(), 2), 'real': round(100 * gana.mean(), 2),
            'diferencia_pts': round(dif, 2), 'pasa': bool(len(pr) >= MIN_N and not falla and dif >= -MAX_DEFICIT_PTS)}
    return {'dataset_sha256': dataset['sha256'], 'partidos': len(df), 'rho': rho, 'proporcion_1t': PROPORCION_1T,
            'mercados': salida, 'no_pasan': [k for k, v in salida.items() if not v['pasa']]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--rho', type=float, default=-0.0347)
    ap.add_argument('--cache', type=Path, default=Path('.local/fd_cache'))
    a = ap.parse_args()
    print(json.dumps(run(a.rho, a.cache), indent=1, ensure_ascii=False))
