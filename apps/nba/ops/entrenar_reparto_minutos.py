"""Reparto de los minutos de los ausentes: ajuste, juicio hacia adelante y artefacto (se entrena en LOCAL, decisión D4).

    python apps/nba/ops/entrenar_reparto_minutos.py CARPETA BASE.json SALIDA.json

CARPETA: partidos, jugadores, inicio, estados y caja (.csv.gz) de `exportar_reparto.sql`. BASE: artefacto de `entrenar_props.py`; de él se
conservan tasas previas, sobredispersión y P(juega); se sustituyen los residuos de minutos (ahora alrededor del punto repartido) y se añade
`reparto_minutos`. Cada fila usa solo partidos anteriores y el parte oficial recibido hasta 60 minutos antes del salto; las temporadas sin
hora de salto traen un único parte por partido, ya elegido con ese corte al importarlo.

Criterio fijado antes de medir: en 2025-26, ajustando hasta 2024-25, el error absoluto de minutos y la pérdida logarítmica de puntos bajan con
IC95 (bootstrap por partido) entero bajo cero, ninguna otra estadística empeora y la cobertura del 80 % de puntos queda entre 78 y 83 %.
Si no se cumple, no se escribe el artefacto.
"""
from collections import defaultdict, deque
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nba.v2 import minutos, motor_jugadores, parametros, plantilla_pit, props  # noqa: E402

TOPE, MAXIMO = 60.0, 42.0
JUICIO, CONFIRMACION = "2025-26", "2026-27"
METRICAS = ["puntos", "rebotes", "asistencias", "triples_anotados"]
REPLICAS = 1000


def leer(carpeta: Path):
    part, jug, ini, est, caja = (pd.read_csv(carpeta / f"{n}.csv.gz") for n in ("partidos", "jugadores", "inicio", "estados", "caja"))
    canon_p, canon_j = dict(zip(part.entidad_id, part.canonica_id)), dict(zip(jug.entidad_id, jug.canonica_id))
    caja["partido_id"], caja["entidad_id"] = caja.partido_id.map(canon_p), caja.entidad_id.map(canon_j).fillna(caja.entidad_id).astype(int)
    caja = caja.sort_values(["prioridad", "rec"], ascending=[True, False]).drop_duplicates(["partido_id", "entidad_id", "nombre"])
    caja = caja.pivot(index=["partido_id", "entidad_id"], columns="nombre", values="valor").reset_index()
    caja = caja[caja.minutos.gt(0) & caja.minutos.le(plantilla_pit.MINUTOS_MAXIMOS) & caja.equipo_del_jugador.notna()]
    part = part[(part.entidad_id == part.canonica_id) & part.entidad_id.isin(caja.partido_id) & part.l.notna() & part.v.notna()]
    est["t"] = [pd.Timestamp(x).timestamp() for x in est.recibido_en]
    partes = defaultdict(list)
    for p, j, s, t in zip(est.partido_id.map(canon_p), est.entidad_id, est.etiqueta, est.t):
        partes[p].append((j, s, t))
    nombre = dict(zip(jug.entidad_id, jug.nn))
    por_nombre = defaultdict(set)
    for c, n in zip(jug.canonica_id, jug.nn):
        por_nombre[n].add(c)
    homonimos = {j: por_nombre[nombre[j]] | {canon_j[j]} for j in set(est.entidad_id) if isinstance(nombre.get(j), str)}
    return part.sort_values(["fecha", "entidad_id"]), caja, partes, homonimos, {canon_p.get(a, a): b for a, b in zip(ini.partido_id, ini.valor)}


def construir(carpeta: Path, par) -> pd.DataFrame:
    """Una fila por candidato y partido, con la misma plantilla que ve el motor. `evaluable`: el motor lo pronostica y jugó."""
    part, caja, partes, homonimos, inicio = leer(carpeta)
    por_partido = defaultdict(list)
    for p, j, q, m, *s in caja[["partido_id", "entidad_id", "equipo_del_jugador", "minutos", *METRICAS]].itertuples(index=False):
        por_partido[p].append((j, int(q), m, s))
    hm, hs = (defaultdict(lambda: deque(maxlen=plantilla_pit.V)) for _ in range(2))
    recientes, ultimo, filas = defaultdict(lambda: deque(maxlen=plantilla_pit.VENTANA_EQUIPO)), {}, []
    for pid, temp, l, v in part[["entidad_id", "temporada", "l", "v"]].itertuples(index=False):
        eqs = (int(l), int(v))
        if temp < CONFIRMACION or pid in inicio:              # sin hora de salto no se puede acreditar el corte de la temporada en curso
            corte = inicio.get(pid, float("inf")) - 3600
            lado_de = {j: q for j, q in ultimo.items() if q in eqs}
            estados = plantilla_pit.cruzar_parte([f for f in partes.get(pid, ()) if f[2] <= corte], homonimos, lado_de)
            real = {j: (m, s) for j, _, m, s in por_partido[pid]}
            for q in eqs:
                plantel = set().union(*recientes[q]) if recientes[q] else set()
                presencia = {j: sum(j in s for s in recientes[q]) / len(recientes[q]) for j in plantel}
                cand = {}
                for j in sorted(j for j, eq in lado_de.items() if eq == q and (j in plantel or j in estados) and len(hm[j]) >= plantilla_pit.MIN_PARTIDOS):
                    jugador = plantilla_pit.JugadorPlantilla(j, "", estados.get(j), tuple(hm[j]), ())
                    cand.update(motor_jugadores._candidatos([jugador], par))
                total = sum(p * mp for mp, p in cand.values())
                for j, (mp, p) in cand.items():
                    m, y = real.get(j, (0.0, [np.nan] * 4))
                    evaluable = m > 0 and mp >= motor_jugadores.MINUTOS_MINIMOS and p >= motor_jugadores.P_MINIMA and not np.isnan(y).any()
                    # (Σ w·s, Σ w·m) por estadística: la tasa se completa después con el prior de cada ajuste
                    mh, sh = np.array(hm[j])[None], np.array(hs[j], float).T
                    w = par.decaimiento ** np.arange(len(hm[j]) - 1, -1, -1)
                    ok = ~np.isnan(sh)
                    filas.append((pid, temp, q, evaluable, p, presencia.get(j, 0.0), mp, minutos.MINUTOS_EQUIPO - (total - p * mp + mp), m, *y,
                                  *(np.where(ok, sh, 0) * w).sum(1), *(np.where(ok, mh, 0) * w).sum(1)))
        for j, q, m, s in por_partido[pid]:
            hm[j].append(m)
            hs[j].append(s)
            ultimo[j] = q
        for q in eqs:
            recientes[q].append({j for j, eq, _, _ in por_partido[pid] if eq == q})
    d = pd.DataFrame(filas, columns=["pid", "temp", "equipo", "evaluable", "p", "presencia", "mp", "falta", "m", *(f"{a}{i}" for a in "ynd" for i in range(4))])
    return d


def ajustar(d: pd.DataFrame) -> np.ndarray:
    return np.linalg.lstsq(minutos.variables_reparto(d.mp, d.falta, TOPE), d.m - d.mp, rcond=None)[0]


def aplicar(d: pd.DataFrame, coef) -> np.ndarray:
    return np.clip(d.mp + minutos.variables_reparto(d.mp, d.falta, TOPE) @ np.asarray(coef), 1.0, MAXIMO).to_numpy()


def evaluar(d: pd.DataFrame, prueba: str, k: float) -> dict:
    e, t = d[d.temp < prueba], d[d.temp == prueba]
    coef = ajustar(e)
    _, inv = np.unique(t.pid, return_inverse=True)
    n = np.bincount(inv)
    pesos = np.random.default_rng(20261224).multinomial(len(n), np.ones(len(n)) / len(n), REPLICAS)

    def dif(nuevo, viejo):
        x = np.asarray(nuevo) - np.asarray(viejo)
        return [round(float(v), 5) for v in (x.mean(), *np.percentile((pesos @ np.bincount(inv, x)) / (pesos @ n), [2.5, 97.5]))]

    puntos = {"sin": (e.mp.to_numpy(), t.mp.to_numpy()), "con": (aplicar(e, coef), aplicar(t, coef))}
    err = {c: np.abs(t.m - q[1]) for c, q in puntos.items()}
    sal = {"n": len(t), "partidos": len(n), "coef": coef.round(5).tolist(),
           "mae_minutos": [round(float(err[c].mean()), 4) for c in ("sin", "con")], "dif_mae": dif(err["con"], err["sin"])}
    y = e[[f"y{i}" for i in range(4)]].to_numpy()
    prior = props.prior_por_nivel(e.mp.to_numpy(), e.m.to_numpy(), y)
    residuos = {c: minutos.ajustar_residuos(zip(q[0], e.m)) for c, q in puntos.items()}
    for i, nombre in enumerate(props.ESTADISTICAS):
        tasa_e, tasa_t = ((x[f"n{i}"].to_numpy() + k * prior[props.nivel(x.mp), i]) / (x[f"d{i}"].to_numpy() + k) for x in (e, t))
        alfa, real = props.estimar_alfa(tasa_e * e.m.to_numpy(), y[:, i]), t[f"y{i}"].to_numpy().astype(int)
        logp, cob = {}, {}
        for c, q in puntos.items():
            muestras = minutos.muestras_condicionadas(q[1], residuos[c], motor_jugadores.N_MINUTOS)
            pmf = np.concatenate([props.pmf_mezcla(a, b, alfa, props.TECHO[nombre]) for a, b in zip(np.array_split(tasa_t, 40), np.array_split(muestras, 40))])
            pmf /= pmf.sum(1, keepdims=True)
            logp[c] = -np.log(pmf[np.arange(len(real)), np.minimum(real, pmf.shape[1] - 1)] + 1e-12)
            u = props.pit_aleatorio(pmf, real, 3)
            cob[c] = round(float(((u > 0.1) & (u < 0.9)).mean()), 4)
        sal[nombre] = {"dif_logp": dif(logp["con"], logp["sin"]), "cobertura_80": cob["con"]}
    return sal


def cumple(j: dict) -> bool:
    return (j["dif_mae"][2] < 0 and j["puntos"]["dif_logp"][2] < 0 and 0.78 <= j["puntos"]["cobertura_80"] <= 0.83
            and all(j[s]["dif_logp"][1] <= 0 for s in props.ESTADISTICAS))


def main(carpeta: Path, base: Path, salida: Path):
    par = parametros.cargar_props(base)
    d = construir(carpeta, par)
    d = d[d.evaluable].reset_index(drop=True)
    informe = {t: evaluar(d, t, par.k_minutos) for t in (JUICIO, CONFIRMACION)}
    print(json.dumps(informe, indent=1))
    if not cumple(informe[JUICIO]) or informe[CONFIRMACION]["puntos"]["dif_logp"][0] >= 0:
        raise SystemExit("no cumple el criterio: no se escribe el artefacto")
    e = d[d.temp < CONFIRMACION]
    coef = ajustar(e)
    res = minutos.ajustar_residuos(zip(aplicar(e, coef), e.m))
    a = json.loads(base.read_text(encoding="utf8"))
    a["residuos_minutos"] = {"cortes": list(res.cortes), "cuantiles": [np.round(c, 4).tolist() for c in res.cuantiles]}
    a["reparto_minutos"] = {"coef": coef.round(6).tolist(), "tope": TOPE, "maximo": MAXIMO, "filas_entrenamiento": len(e), "juicio": informe}
    salida.write_text(json.dumps(a, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf8", newline="\n")
    print("artefacto", salida, parametros.cargar_props(salida).version)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
