"""Ajusta, evalúa y congela las capas de la 2.3 (mercado y partidos largos). No toca la base de datos ni el artefacto de partida.

Uso: PYTHONPATH=apps/tenis/src python apps/tenis/ops/evaluar_capas_23.py --datos <carpeta rediseno_20261104>
          --base apps/tenis/artefactos/tenis-2.2-capa-edad.json --salida apps/tenis/artefactos/tenis-2.3-capas.json
          --informe apps/tenis/artefactos/informes/tenis-2.3-capas.json

- Ajuste con temporadas ≤ 2024 y prueba en 2025-26; mejor de 3 con tie-break a 7. Los coeficientes congelados son los del ajuste, sin reajustar.
- La conjunta de cada partido se interpola de una rejilla del simulador en (Ŝ, logit π, varianza): recalcular 74 mil conjuntas no aporta
  nada. El informe incluye el error medio frente a las probabilidades exactas guardadas.
- Compuertas, por circuito, con IC95 bootstrap por partido y extremo superior < 0:
    G_capa_mercado: Δ log-loss del ganador con precio (capa − π propio).
    G_capa_juegos:  Δ log-verosimilitud negativa del total de juegos condicionado al ganador (capa − sin capa).
- Límite: el histórico solo tiene cuotas de CIERRE y de cuadro principal; al sellar (T−60 min) el precio es algo peor.
"""
import argparse
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from tenis.modelo import capa_juegos as cj
from tenis.modelo import capa_mercado as cm
from tenis.modelo import hiperparametros as hp
from tenis.modelo.union import sigma_m, unir
from tenis.simulador.formato import Formato
from tenis.simulador.mezcla import distribucion_mezclada

CORTE_AJUSTE, MIN_CASAS, REPLICAS = 2024, 3, 1000
FORMA = (2, 2, 40, 2, 2)            # gana B, tercer set, juegos, primer set de A, algún tie-break
LOGIT_PI, VARIANZA = np.linspace(-4.2, 4.2, 29), np.array([0, .02, .06, .14])
INDICES = np.stack(np.meshgrid(*[np.arange(k) for k in FORMA], indexing="ij"), -1).reshape(-1, 5)


def nodo(a):
    s, lp, v, se, re, c_inf = a
    u = unir(s, 1 / (1 + np.exp(-lp)), 0, se, re, v + c_inf)
    d = distribucion_mezclada(u.p_a, u.p_b, Formato(*cj.FORMATO), sigma_m(se, re, v + c_inf))
    out = np.zeros(FORMA)
    np.add.at(out, ((d.sets_a < d.sets_b).astype(int), (d.sets_a + d.sets_b == 3).astype(int), d.juegos.round().astype(int),
                    d.primer_set_a.astype(int), (d.n_tb > 0).astype(int)), d.prob)
    return out.ravel()


def rejilla(ex, d, psi_r) -> tuple:
    ejes = (np.linspace(*d.S_hat.quantile([.001, .999]), 9), LOGIT_PI, VARIANZA)
    nodos = [(*x, psi_r["sigma_eps"], psi_r["rho_eps"], psi_r["c_inf"]) for x in itertools.product(*ejes)]
    return np.array(list(ex.map(nodo, nodos, chunksize=12)), dtype=np.float32).reshape(*map(len, ejes), -1), ejes


def interpolar(g, ejes, *puntos):
    pos = []
    for eje, x in zip(ejes, puntos):
        x = np.clip(x, eje[0], eje[-1])
        i = np.clip(np.searchsorted(eje, x) - 1, 0, len(eje) - 2)
        pos.append((i, ((x - eje[i]) / (eje[i + 1] - eje[i])).astype(np.float32)))
    out = 0
    for esq in itertools.product((0, 1), repeat=3):
        w = np.prod([f if e else 1 - f for e, (_, f) in zip(esq, pos)], axis=0)
        out = out + g[tuple(i + e for e, (i, _) in zip(esq, pos))] * w[:, None]
    return out


def nlog(y, p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def ic(z, semilla=7) -> dict:
    rng = np.random.default_rng(semilla)
    b = [z[rng.integers(len(z), size=len(z))].mean() for _ in range(REPLICAS)]
    return {"dif": round(float(z.mean()), 5), "lo": round(float(np.quantile(b, .025)), 5), "hi": round(float(np.quantile(b, .975)), 5), "n": len(z)}


def minimo_1d(f, a, b):
    from scipy.optimize import minimize_scalar
    return float(minimize_scalar(f, bounds=(a, b), method="bounded", options={"xatol": 1e-6}).x)


def evaluar(ex, d, cfg) -> tuple[dict, dict]:
    logit = lambda p: np.log(p / (1 - p))                                                   # noqa: E731
    g, ejes = rejilla(ex, d, cfg["psi_r"])
    util = g.reshape(-1, g.shape[-1]).max(0) > 1e-10
    I = INDICES[util]
    x = (I[:, 2] - cj.CENTRO) / cj.ESCALA
    y, juegos = d.y_ganador.to_numpy(float), d.y_total_juegos.to_numpy(float)
    aj, con = (d.temporada <= CORTE_AJUSTE).to_numpy(), d.p_cierre_lado1.notna().to_numpy()
    lm, lp = logit(d.p_cierre_lado1.fillna(.5).to_numpy(float)), logit(d.pi_ganador.to_numpy(float))
    conj = lambda l, s: interpolar(g[..., util], ejes, d.S_hat.to_numpy()[s], l[s], d.var_rho.to_numpy()[s])     # noqa: E731

    s = aj & con
    b = minimo_1d(lambda b: np.mean(np.logaddexp(0, b * lm[s]) - y[s] * b * lm[s]), .5, 2)

    def nll_juegos(p, sel, theta):                       # −log P'(total observado | ganador)
        lado = I[:, 0][None, :] == (1 - y[sel]).astype(int)[:, None]
        q = np.where(lado, p, 0) * np.exp(theta * x)
        obs = np.where(I[:, 2][None, :] == juegos[sel][:, None], q, 0).sum(1)
        return -np.log(np.maximum(obs, 1e-12) / q.sum(1))
    pa = conj(lp, aj)
    theta = minimo_1d(lambda t: nll_juegos(pa, aj, t).mean(), -1, 1)
    del pa

    def inclinada(p):
        w = p * np.exp(theta * x)
        for lado in (0, 1):
            m = I[:, 0] == lado
            w[:, m] *= (p[:, m].sum(1) / w[:, m].sum(1))[:, None]
        return w
    pr = ~aj
    base = conj(lp, pr)
    capas = {"capa_mercado": cm.CapaMercado(round(b, 6), MIN_CASAS, int(s.sum()), int(d.temporada[s].min()), CORTE_AJUSTE).como_dict(),
             "capa_juegos": cj.CapaJuegos(round(theta, 6), int(aj.sum()), int(d.temporada[aj].min()), CORTE_AJUSTE).como_dict()}
    sp = pr & con
    inf = {"G_capa_mercado": ic(nlog(y[sp], 1 / (1 + np.exp(-b * lm[sp]))) - nlog(y[sp], d.pi_ganador.to_numpy(float)[sp])),
           "G_capa_juegos": ic(nll_juegos(base, pr, theta) - nll_juegos(base, pr, 0.)),
           "error_medio_rejilla": {"tiebreak": round(float(np.abs(base[:, I[:, 4] == 1].sum(1) - d.prob_tiebreak[pr]).mean()), 5),
                                   "ganador": round(float(np.abs(base[:, I[:, 0] == 0].sum(1) - d.pi_ganador[pr]).mean()), 5),
                                   "juegos": round(float(np.abs(base @ I[:, 2] - d.media_juegos[pr]).mean()), 4)}}
    ms = d.y_marcador_sets
    mercados = {"ganador": (I[:, 0] == 0, y), "primer_set": (I[:, 3] == 1, d.y_1er_set), "handicap_sets_-1.5": ((I[:, 0] == 0) & (I[:, 1] == 0), ms == "2-0"),
                "handicap_sets_+1.5": ((I[:, 0] == 0) | (I[:, 1] == 1), ms != "0-2"), "tercer_set": (I[:, 1] == 1, ms.isin(["2-1", "1-2"])),
                "tiebreak": (I[:, 4] == 1, d.y_tiebreak)} | {f"juegos_mas_{L}": (I[:, 2] > L, juegos > L) for L in (20.5, 21.5, 22.5)}
    for nombre, sel, l in (("con_precio", sp, np.where(con, b * lm, lp)), ("sin_precio", pr & ~con, lp)):
        v0, v1 = conj(lp, sel), inclinada(conj(l, sel))
        inf[nombre] = {}
        for k, (mask, obs) in mercados.items():
            yy = np.asarray(obs, dtype=float)[sel]
            p0, p1 = v0[:, mask].sum(1), v1[:, mask].sum(1)
            inf[nombre][k] = {"real": round(yy.mean(), 4), "dicho_2_2": round(float(p0.mean()), 4), "dicho_2_3": round(float(p1.mean()), 4),
                              "acierto_2_2": round(float(((p0 > .5) == yy).mean()), 4), "acierto_2_3": round(float(((p1 > .5) == yy).mean()), 4),
                              "logloss": ic(nlog(yy, p1) - nlog(yy, p0))}
    return capas, inf


def main():
    import pandas as pd
    ap = argparse.ArgumentParser()
    for x in ("datos", "base", "salida", "informe"):
        ap.add_argument(f"--{x}", required=True, type=Path)
    a = ap.parse_args()
    base = hp.leer(a.base)
    m = pd.concat([pd.read_parquet(a.datos / f"modelo_s4/evaluacion_mercados{x}.parquet") for x in ("", "_reserva_2025_2026")])
    p = pd.read_parquet(a.datos / "modelo_s5/precios_enlazados.parquet", columns=["partido_key", "S_hat", "var_rho", "p_cierre_lado1"])
    d = m.drop_duplicates("partido_key").merge(p.drop_duplicates("partido_key"), on="partido_key")
    d = d[(d.mejor_de == cj.FORMATO[0]) & (d.formato_decisivo == cj.FORMATO[1])]
    informe = {"sha256_base": hp.huella(base), "ajuste_hasta": CORTE_AJUSTE, "prueba": [CORTE_AJUSTE + 1, int(d.temporada.max())], "circuitos": {}}
    nuevo = json.loads(json.dumps(base))
    with ProcessPoolExecutor(6) as ex:
        for c in nuevo["circuitos"]:
            capas, inf = evaluar(ex, d[d.circuito == c].reset_index(drop=True), base["circuitos"][c])
            for k, v in capas.items():
                g = inf[f"G_{k}"]
                g["pasa"] = g["hi"] < 0
                print(c, k, v, g, flush=True)
                if g["pasa"]:
                    nuevo["circuitos"][c][k] = v
            informe["circuitos"][c] = inf
    nuevo["nota_capas_2_3"] = "24-dic-2026: precio de PropLine al corte y corrección de partidos largos. Ver docs/tenis_capas_23_20261224.md."
    print("sha256_contenido", hp.escribir(a.salida, nuevo))
    a.informe.write_text(json.dumps(informe, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
