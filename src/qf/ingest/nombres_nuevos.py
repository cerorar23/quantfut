"""Reconoce la forma nueva de escribir un equipo que YA juega la liga, o se abstiene.

El 24-dic-2026 faltaban unos 35 partidos porque PropLine cambió la grafía de algunos clubes («QPR»,
«Tromsø», «Parma Calcio 1913») y el calendario los descartaba. El difuso general no sirve para crear
partidos (empareja «Rangers» con «Angers»). Aquí la búsqueda se cierra a los equipos con partidos en
esa liga y temporada, y se comparan palabras completas, no letras parecidas:

- vale el nombre igual, o que todas las palabras de uno estén en el otro;
- el candidato tiene que ser único, y en una coincidencia parcial las palabras comunes, exclusivas de ese
  club en todo el país;
- filiales, juveniles y femeninos nunca se confunden con el primer equipo.

Ante la duda devuelve None: un partido asignado al club equivocado es peor que uno que falta.
"""
from __future__ import annotations

import re
import unicodedata

_LETRAS = str.maketrans({"ø": "o", "å": "a", "æ": "ae", "œ": "oe", "ß": "ss", "ł": "l", "đ": "d", "ð": "d", "ı": "i"})
# Siglas y palabras que no distinguen a un club de otro.
_RUIDO = frozenset(
    "fc cf afc cd ud sc ac as ss sv if bk fk sk il ik ff club de del da do dos la the sad ssd cp rc rcd ca ea us es aj "
    "ssc osc losc tsg tsv vfl vfb fsv sd ce ad ec cr gd cs calcio futbol football fotball toppfotball fotboll soccer "
    "deportivo".split())
_FILIAL = re.compile(r"\b(ii|iii|u ?\d\d|sub ?\d\d|women|femenin[oa]|feminino|reserves?|jong|youth|castilla)\b| [bcw]$")


def palabras(nombre: str) -> frozenset[str]:
    s = str(nombre or "").lower().translate(_LETRAS)
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", " ", s.replace("'", "").replace("`", ""))
    out = set()
    for t in s.split():
        if t in _RUIDO or t.isdigit() or len(t) == 1:
            continue
        # «Lillestroem», «Vaalerenga» y «Malmö» llegan con y sin diéresis transcrita.
        out.add(re.sub(r"aa", "a", t.replace("oe", "o").replace("ae", "a").replace("ue", "u")))
    return frozenset(out)


def es_filial(nombre: str) -> bool:
    s = "".join(c for c in unicodedata.normalize("NFKD", str(nombre or "").lower()) if not unicodedata.combining(c))
    return bool(_FILIAL.search(re.sub(r"[^a-z0-9]+", " ", s).strip()))


def _coincidencia(p: frozenset[str], nombres) -> tuple[int, int]:
    """(2 si es igual, 1 si uno contiene al otro, 0 si no; palabras en común) del mejor nombre del equipo."""
    mejor = (0, 0)
    for n in nombres:
        q = palabras(n)
        if q and (p == q or p <= q or q <= p):
            mejor = max(mejor, (2 if p == q else 1, len(p & q)))
    return mejor


def reconocer(nombre: str, plantel: set[int], nombres: dict[int, set[str]]) -> int | None:
    """Equipo de `plantel` (los que juegan la liga) para `nombre`; `nombres` incluye a todos los del país."""
    p = palabras(nombre)
    if not p:
        return None
    filial = es_filial(nombre)
    puntos = {t: c for t, ns in nombres.items()
              if any(es_filial(n) for n in ns) == filial and (c := _coincidencia(p, ns))[0]}
    if not puntos:
        return None
    mejor = max(puntos.values())
    ganadores = [t for t, c in puntos.items() if c == mejor]
    if len(ganadores) != 1 or ganadores[0] not in plantel:
        return None
    if mejor[0] == 1:
        # Coincidencia parcial: las palabras comunes tienen que ser de un solo club del país. «Milan»,
        # «Paris», «Estudiantes» o «Zurich» las llevan dos, y ahí no se adivina.
        g = ganadores[0]
        comunes = set().union(*(p & q for q in map(palabras, nombres[g]) if q and (p <= q or q <= p)))
        otros = {t: set().union(*map(palabras, ns)) for t, ns in nombres.items() if t != g and ns}
        if not comunes - set().union(*otros.values()):
            return None
        # Si lo que sobra del nombre señala a otro club concreto («Atlas Guadalajara»), tampoco. Una palabra
        # de varios («Stade», «Rotterdam») no señala a nadie.
        if any(sum(w in ws for ws in otros.values()) == 1 for w in p - comunes):
            return None
    return ganadores[0]
