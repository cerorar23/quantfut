"""Cierre de tenis y NBA con el marcador final y el box score que PropLine ya archiva, sin peticiones nuevas.

La calificación por contrato (`/results`) tarda: su cupo diario se agota en la primera pasada y lo que termina después
espera a la medianoche UTC, y a veces llega vacía y no se vuelve a pedir. El marcador (`/scores`) llega cada hora.

Tenis: PropLine da JUEGOS totales, no sets. El ganador solo se deduce cuando no hay duda (se necesitan 12 juegos para
ganar dos sets): 13 o más contra 11 o menos, o 12 contra 8 o menos. Medido el 26-dic-2026 contra los sets de
SportsAPIPro: 2 fallos en unos 1.460 partidos (un supertiebreak y un marcador discrepante). El resto devuelve None.
Retirados, expirados y sin marcador: None, nunca se adivina.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from . import propline_shared as ps

SPORT = {"tenis": "tennis", "nba": "basketball_nba"}
# `/scores` trae 3 días: para un partido viejo se lee el recibo de entonces, no el de ahora.
VISTA = timedelta(hours=60)
MAX_EDAD = 24 * 3600
# Aquí no hay sets a 10 puntos en individuales, así que la suma de juegos es la de las casas.
CIRCUITOS_JUEGOS = ("ATP", "WTA", "Challenger")
PROPS = {"player_points": "points", "player_rebounds": "rebounds", "player_assists": "assists", "player_threes": "threes"}


def leer(root, sport: str, evento_id, inicio: datetime, now: datetime) -> dict | None:
    """Última observación archivada de `/scores` de ese evento."""
    eventos, _ = ps.newest(root, f"/v1/sports/{sport}/scores", min(now, inicio + VISTA), max_age_seconds=MAX_EDAD)
    return next((e for e in eventos or [] if isinstance(e, dict) and str(e.get("id")) == str(evento_id)), None)


def evento(root, deporte: str, evento_id, inicio: datetime, now: datetime) -> dict | None:
    return leer(root, SPORT[deporte], evento_id, inicio, now)


def _marcador(ev: dict | None) -> tuple[int, int] | None:
    if not ev or ev.get("status") != "final":
        return None
    vals = (ev.get("home_score"), ev.get("away_score"))
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in vals):
        return None
    return vals


def _ganador(deporte: str, h: int, a: int) -> str | None:
    if h == a:
        return None
    lado, gana, pierde = ("home", h, a) if h > a else ("away", a, h)
    if deporte == "nba" or (gana >= 13 and pierde <= 11) or (gana == 12 and pierde <= 8):
        return lado
    return None


def _contra_linea(diferencia: float) -> str:
    return "push" if abs(diferencia) < 1e-9 else "win" if diferencia > 0 else "loss"


def calificar(ev: dict | None, deporte: str, mercado: str, seleccion: str, linea=None) -> str | None:
    """win / loss / push de un mercado de partido con el marcador final, o None si no se puede afirmar."""
    m = _marcador(ev)
    if m is None:
        return None
    h, a = m
    if mercado == "h2h":
        lado = _ganador(deporte, h, a)
        return None if lado is None or seleccion not in ("home", "away") else "win" if seleccion == lado else "loss"
    if linea is None or (deporte == "tenis" and (ev.get("tour") or "").strip() not in CIRCUITOS_JUEGOS):
        return None
    if mercado in ("totals", "total_games") and seleccion in ("over", "under"):
        dif = h + a - float(linea)
        return _contra_linea(dif if seleccion == "over" else -dif)
    if mercado in ("spreads", "handicap_games") and seleccion in ("home", "away"):
        return _contra_linea((h - a if seleccion == "home" else a - h) + float(linea))
    return None


def _nombre(texto) -> str:
    """«Trey Murphy (NOP)» y «Trey Murphy III» son el mismo jugador."""
    limpio = re.sub(r"\(.*?\)", " ", str(texto or ""))
    limpio = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", " ", limpio, flags=re.IGNORECASE)
    return ps._fold(limpio)


def calificar_prop(box: dict | None, mercado: str, seleccion: str, linea, jugador_id=None, jugador=None) -> str | None:
    """Puntos, rebotes, asistencias o triples de un jugador de NBA con el box score final.

    El jugador se busca por id y, si el box no lo trae, por nombre único. Si no aparece o no jugó: None.
    """
    clave = PROPS.get(mercado)
    if clave is None or linea is None or seleccion not in ("over", "under") or not box or box.get("status") != "final":
        return None
    filas = [f for f in box.get("stats") or [] if f.get("player_name")]
    suyas = [f for f in filas if jugador_id and f.get("player_id") is not None and str(f["player_id"]) == str(jugador_id)]
    if not suyas:
        buscado = _nombre(jugador)
        suyas = [f for f in filas if buscado and _nombre(f["player_name"]) == buscado]
        if len({(f["player_name"], f.get("team_abbr")) for f in suyas}) != 1:
            return None
    valores = {f["stat_type"]: f.get("stat_value") for f in suyas}
    if not valores.get("minutes") or valores.get(clave) is None:
        return None
    dif = float(valores[clave]) - float(linea)
    return _contra_linea(dif if seleccion == "over" else -dif)
