"""Precision y calibracion REALES de los pronosticos sellados de tenis v2 frente a los resultados de TML (3-dic-2026).

Uso: python apps/tenis/ops/medir_sellos.py sellos_tml.json     (el JSON sale de `ops/extraer_sellos.sql`; solo lectura, sin base)

Reglas (las mismas del walk-forward, plan §I.3):
- Un sello entra si tiene EXACTAMENTE un partido de TML con resultado (si encuentra mas de uno es ambiguo y queda fuera).
- Retirada sin ningun set completo no liquida; sin ganador no liquida. Los mercados de sets y de juegos solo miden partidos completados.
- Orientacion: `gana_a` es la probabilidad de que gane `jugador_1` de la base; en TML el orden de jugadores es el mismo (id menor primero).
- Intervalos: bootstrap por partido (4.000 replicas). Con pocos partidos los intervalos son anchos: NO concluir nada que el intervalo no sostenga.
"""
from __future__ import annotations

import collections
import json
import sys

import numpy as np

LINEAS_JUEGOS = ("20.5", "21.5", "22.5")


def liquidables(datos: list[dict]) -> list[dict]:
    """Un diccionario por sello con resultado liquidable y sin ambiguedad: resultado y probabilidades selladas."""
    filas = []
    for x in datos:
        rs = x.get("resultados_tml")
        if not rs or len(rs) > 1:
            continue
        r = rs[0]
        sets, sc = r.get("sets") or [], r.get("sets_completos") or 0
        if (r["estado"] == "retirada" and sc < 1) or r.get("ganador") not in (1, 2):
            continue
        m = x["mercados"]
        f = {"y": 1.0 if r["ganador"] == 1 else 0.0, "pi": float(m["gana_a"]), "ver": x["version_modelo"][:9], "circ": x["circuito"],
             "pi_base": float(x["pi_base"]) if x.get("pi_base") else None, "edad": x.get("edad_dif") is not None,
             "completado": r["estado"] == "completado", "sets3": 1.0 if sc == 3 else 0.0,
             "p3": float(m.get("sets_mas_de", {}).get("2.5", "nan")),
             "set1": (1.0 if sets[0][0] > sets[0][1] else 0.0) if sets and sets[0][0] is not None else None,
             "p_set1": float(m["primer_set_a"]) if "primer_set_a" in m else None,
             "juegos": sum((s[0] or 0) + (s[1] or 0) for s in sets if s and s[0] is not None)}
        for ln in LINEAS_JUEGOS:
            f["pj" + ln] = float(m["juegos_mas_de"][ln]) if ln in m.get("juegos_mas_de", {}) else None
        filas.append(f)
    return filas


def _ll(y, p):
    p = np.clip(np.asarray(p, dtype=float), 1e-9, 1 - 1e-9)
    y = np.asarray(y, dtype=float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def _ic(v, rng, reps=4000):
    v = np.asarray(v)
    b = [v[rng.integers(len(v), size=len(v))].mean() for _ in range(reps)]
    return float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def linea(nombre, y, p, rng, ref=0.5) -> str:
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    l = _ll(y, p)
    d = l - _ll(y, np.full(len(y), ref))
    lo, hi = _ic(l, rng)
    dlo, dhi = _ic(d, rng)
    return (f"{nombre:34s} n={len(y):3d} acierto {np.mean((p >= .5) == (y == 1)):.3f} | logloss {l.mean():.4f} [{lo:.3f},{hi:.3f}] | "
            f"Brier {np.mean((y - p) ** 2):.4f} | vs referencia {d.mean():+.4f} [{dlo:+.3f},{dhi:+.3f}] | "
            f"prob media {p.mean():.3f} frecuencia {y.mean():.3f}")


def informe(datos: list[dict], semilla: int = 20261203) -> str:
    rng = np.random.default_rng(semilla)
    filas = liquidables(datos)
    out = [f"sellos: {len(datos)} | con resultado liquidable y sin ambiguedad: {len(filas)} | "
           f"con capa de edad activa: {sum(f['edad'] for f in filas)} | por circuito {dict(collections.Counter(f['circ'] for f in filas))}"]
    if len(filas) < 5:
        return "\n".join(out + ["(muy pocos partidos para medir nada)"])
    y, p = [f["y"] for f in filas], [f["pi"] for f in filas]
    out += ["", "== GANADOR (probabilidad sellada; referencia = moneda, logloss 0,693) =="]
    out.append(linea("todos", y, p, rng))
    for v in sorted({f["ver"] for f in filas}):
        s = [f for f in filas if f["ver"] == v]
        if len(s) >= 8:
            out.append(linea(f"  version {v}", [f["y"] for f in s], [f["pi"] for f in s], rng))
    s = [f for f in filas if f["edad"] and f["pi_base"] is not None]
    if len(s) >= 8:
        yy = np.array([f["y"] for f in s])
        a, b = _ll(yy, [f["pi_base"] for f in s]), _ll(yy, [f["pi"] for f in s])
        lo, hi = _ic(b - a, rng)
        out += ["", "== CAPA DE EDAD (sellos con edad): sin capa frente a con capa =="]
        out.append(f"n={len(s)} logloss sin capa {a.mean():.4f} | con capa {b.mean():.4f} | diferencia {np.mean(b - a):+.4f} [{lo:+.4f},{hi:+.4f}]  "
                   "(esperado en el walk-forward: -0,004)")
    fav = np.maximum(p, 1 - np.array(p))
    acierta = np.array([(pp >= .5) == (yy == 1) for pp, yy in zip(p, y)])
    out += ["", "== CALIBRACION (tramos de la probabilidad del favorito) =="]
    for lo, hi in ((0.5, .6), (.6, .7), (.7, .8), (.8, 1.01)):
        m = (fav >= lo) & (fav < hi)
        if m.sum():
            out.append(f"  favorito {lo:.1f}-{min(hi, 1):.1f}: n={int(m.sum()):3d} prob media {fav[m].mean():.3f} | acierto real {acierta[m].mean():.3f}")
    out += ["", "== OTROS MERCADOS SELLADOS (referencia = frecuencia de la propia muestra: es OPTIMISTA para la referencia) =="]
    v = [f for f in filas if f["completado"] and f["p3"] == f["p3"]]
    if v:
        out.append(linea("3 sets (sets_mas_de 2.5)", [f["sets3"] for f in v], [f["p3"] for f in v], rng, ref=np.mean([f["sets3"] for f in v])))
    v = [f for f in filas if f["p_set1"] is not None and f["set1"] is not None]
    if v:
        out.append(linea("gana el 1er set", [f["set1"] for f in v], [f["p_set1"] for f in v], rng))
    for ln in LINEAS_JUEGOS:
        v = [f for f in filas if f["completado"] and f.get("pj" + ln) is not None]
        if v:
            yy = [1.0 if f["juegos"] > float(ln) else 0.0 for f in v]
            out.append(linea(f"juegos > {ln}", yy, [f["pj" + ln] for f in v], rng, ref=np.mean(yy)))
    return "\n".join(out)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    with open(argv[0], encoding="utf-8") as f:
        datos = json.load(f)
    print(informe(datos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
