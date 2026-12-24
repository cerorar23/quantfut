"""Tasa por minuto de los que quedan cuando falta un anotador: ajuste, juicio hacia adelante y artefacto (se entrena en LOCAL, decisión D4).

    python apps/nba/ops/entrenar_tasa_ausentes.py CARPETA BASE.json SALIDA.json

CARPETA: la de `exportar_reparto.sql`. BASE: artefacto con `reparto_minutos`; se conserva entero y se añade `tasa_ausentes`.
Los coeficientes salen de una regresión de Poisson con los minutos jugados como exposición y SIN constante: una constante sería calibración
general, no efecto de las ausencias. La sobredispersión y los residuos de minutos no cambian.

Criterio fijado antes de medir (forma elegida solo con 2024-25): en 2025-26, ajustando hasta 2024-25, la pérdida logarítmica de puntos baja con
IC95 (bootstrap por partido) entero bajo cero; ninguna estadística empeora; con 20 minutos o más por cubrir baja el sesgo absoluto de puntos y
no empeora su pérdida; con menos de 20 tampoco empeora; la cobertura del 80 % queda entre 78 y 83 %; y en 2026-27 se mantiene el signo.
Si no se cumple, no se escribe el artefacto.
"""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entrenar_reparto_minutos as er  # noqa: E402  (añade src al camino)
from nba.v2 import minutos, motor_jugadores, parametros, props  # noqa: E402

TOPE = 0.4
E4 = range(len(props.ESTADISTICAS))


def poisson(z: np.ndarray, y: np.ndarray, base: np.ndarray) -> np.ndarray:
    """Newton para y ~ Poisson(base·exp(z·b))."""
    b = np.zeros(z.shape[1])
    for _ in range(50):
        mu = base * np.exp(z @ b)
        paso = np.linalg.solve((z * mu[:, None]).T @ z, z.T @ (y - mu))
        b += paso
        if np.abs(paso).max() < 1e-9:
            return b
    raise ValueError("la regresión no converge")


def tasas(d: pd.DataFrame, prior: np.ndarray, k: float) -> np.ndarray:
    n, den = (d[[f"{a}{i}" for i in E4]].to_numpy() for a in "nd")
    return (n + k * prior[props.nivel(d.mp)]) / (den + k)


def ajustar(d, e, tasa, esperados) -> tuple[props.Ausencias, np.ndarray]:
    """`e`: filas de entrenamiento evaluables. Devuelve los parámetros y las variables de TODAS las filas."""
    y, m = d[[f"y{i}" for i in E4]].to_numpy(), d.m.to_numpy()
    liga = tuple(float(y[e, s].sum() / m[e].sum()) for s in E4)
    grupo = pd.factorize(pd.MultiIndex.from_frame(d[["pid", "equipo"]]))[0]
    v = props.variables_ausencias(tasa, esperados, d.p, d.mp, d.presencia, liga, grupo)
    coef = tuple(tuple(float(c) for c in poisson(v[e, s], y[e, s], tasa[e, s] * m[e])) for s in E4)
    return props.Ausencias(liga, coef, TOPE), v


def evaluar(d: pd.DataFrame, prueba: str, k: float) -> dict:
    ev = d.evaluable.to_numpy()
    e, t = ev & (d.temp < prueba).to_numpy(), ev & (d.temp == prueba).to_numpy()
    q = er.aplicar(d, er.ajustar(d[e]))
    m, y = d.m.to_numpy(), d[[f"y{i}" for i in E4]].to_numpy()
    tasa = tasas(d, props.prior_por_nivel(d.mp.to_numpy()[e], m[e], y[e]), k)
    a, v = ajustar(d, e, tasa, q)
    nueva = tasa * props.factor_ausencias(v, a)
    muestras = minutos.muestras_condicionadas(q[t], minutos.ajustar_residuos(zip(q[e], m[e])), motor_jugadores.N_MINUTOS)
    _, inv = np.unique(d.pid[t], return_inverse=True)
    pesos = np.random.default_rng(20261224).multinomial(inv.max() + 1, np.ones(inv.max() + 1) / (inv.max() + 1), er.REPLICAS)

    def dif(x, sel):
        den = pesos @ np.bincount(inv[sel], minlength=inv.max() + 1)
        return [round(float(z), 5) for z in (x[sel].mean(), *np.percentile((pesos @ np.bincount(inv[sel], x[sel], inv.max() + 1)) / den, [2.5, 97.5]))]

    falta = d.falta.to_numpy()[t]
    grupos = {"todos": falta > -np.inf, "faltan_20": falta >= 20, "completos": np.abs(falta) < 20}
    sal = {"n": int(t.sum()), "partidos": int(inv.max() + 1)}
    for s, nombre in enumerate(props.ESTADISTICAS):
        alfa, real, logp, sesgo = props.estimar_alfa(tasa[e, s] * m[e], y[e, s]), y[t, s].astype(int), [], []
        for r in (tasa[t, s], nueva[t, s]):
            pmf = np.concatenate([props.pmf_mezcla(x, z, alfa, props.TECHO[nombre]) for x, z in zip(np.array_split(r, 40), np.array_split(muestras, 40))])
            pmf /= pmf.sum(1, keepdims=True)
            logp.append(-np.log(pmf[np.arange(len(real)), np.minimum(real, pmf.shape[1] - 1)] + 1e-12))
            sesgo.append(r * q[t] - real)
            u = props.pit_aleatorio(pmf, real, 3)
        sal[nombre] = {"coef": np.round(a.coef[s], 4).tolist(), "cobertura_80": round(float(((u > 0.1) & (u < 0.9)).mean()), 4),
                       "dif_logp": {g: dif(logp[1] - logp[0], sel) for g, sel in grupos.items()},
                       "sesgo": {g: [round(float(x[sel].mean()), 4) for x in sesgo] for g, sel in grupos.items()}}
    return sal


def cumple(j: dict) -> bool:
    p = j["puntos"]
    antes, ahora = p["sesgo"]["faltan_20"]
    return (p["dif_logp"]["todos"][2] < 0 and all(j[s]["dif_logp"]["todos"][1] <= 0 for s in props.ESTADISTICAS)
            and abs(ahora) < abs(antes) and p["dif_logp"]["faltan_20"][0] <= 0 and p["dif_logp"]["completos"][1] <= 0
            and 0.78 <= p["cobertura_80"] <= 0.83)


def main(carpeta: Path, base: Path, salida: Path):
    par = parametros.cargar_props(base)
    if par.reparto is None:
        raise SystemExit("BASE no trae reparto_minutos: ejecuta antes entrenar_reparto_minutos.py")
    d = er.construir(carpeta, par)
    informe = {t: evaluar(d, t, par.k_minutos) for t in (er.JUICIO, er.CONFIRMACION)}
    print(json.dumps(informe))
    if not cumple(informe[er.JUICIO]) or informe[er.CONFIRMACION]["puntos"]["dif_logp"]["todos"][0] >= 0:
        raise SystemExit("no cumple el criterio: no se escribe el artefacto")
    # ajuste final: con las tasas previas y el reparto del propio artefacto, los mismos que usará el motor
    e = d.evaluable.to_numpy() & (d.temp < er.CONFIRMACION).to_numpy()
    a, _ = ajustar(d, e, tasas(d, par.prior, par.k_minutos), er.aplicar(d, par.reparto.coef))
    crudo = json.loads(base.read_text(encoding="utf8"))
    crudo["tasa_ausentes"] = {"liga": np.round(a.liga, 6).tolist(), "coef": np.round(a.coef, 5).tolist(), "tope": a.tope,
                              "filas_entrenamiento": int(e.sum()), "juicio": informe}
    salida.write_text(json.dumps(crudo, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf8", newline="\n")
    print("artefacto", salida, parametros.cargar_props(salida).version, a)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
