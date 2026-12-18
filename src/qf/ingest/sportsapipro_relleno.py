"""Relleno puntual de xG y tarjetas de partidos terminados desde SportsAPIPro (ids de SofaScore).

Solo rellena parejas en NULL, nunca inventa un valor ausente (SofaScore omite la fila cuando no la tiene, así que
una tarjeta que no aparece queda NULL, no 0) y nunca sobrescribe. El xG se guarda con `xg_source='sofascore'` y
`xg_recorded_at` = recepción real del original.

Por defecto es un ensayo: no pide nada (usa lo archivado) y revierte la transacción.
  --peticiones N   permite hasta N peticiones nuevas a SportsAPIPro (se archivan y sirven para pasadas siguientes)
  --reserva N      para cuando al proveedor le queden N peticiones del día (compartidas con onces, tenis y cuotas)
  --aplicar        escribe en `matches` y `matches_enriquecimiento`

Carpeta propia (`artifact_dir/sportsapipro_relleno`): no consume el tope diario de `sportsapipro_alineaciones`.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..db import conn, query
from . import sportsapipro_alineaciones as sp
from .sofascore_carga import LIGA_DE_TORNEO, PARECIDO_MIN, VENTANA, _nombres, parecido

UTC = timezone.utc
RESERVA = 30
# clave en `statistics` -> (columna local, columna visita, ¿entero?)
CAMPOS = {
    "expectedGoals": ("home_xg", "away_xg", False),
    "yellowCards": ("home_yellow", "away_yellow", True),
    "redCards": ("home_red", "away_red", True),
}


class SinCupo(Exception):
    pass


def http(url, key, timeout=60):
    """(estado, cuerpo, peticiones que quedan hoy o None)."""
    req = urllib.request.Request(url, headers={**sp.HEADERS, "x-api-key": key})
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        r = exc
    with r:
        quedan = r.headers.get("x-ratelimit-remaining")
        return r.status, r.read(), int(quedan) if quedan and quedan.isdigit() else None


class Archivo:
    """Respuestas archivadas; pide solo lo que falta y mientras quede presupuesto."""

    def __init__(self, raiz: Path, key: str, peticiones: int = 0, reserva: int = RESERVA, call=http):
        self.raiz, self.key, self.call = raiz, key, call
        self.db = sp.abrir(raiz)
        self.libres, self.reserva, self.hechas, self.quedan = peticiones, reserva, 0, None

    def leer(self, kind: str, ref: str, ruta: str):
        """(cuerpo JSON, recibido) o None si no está archivado y no se puede pedir."""
        fila = self.db.execute("SELECT received_at, body_path FROM receipts WHERE kind=? AND ref=? AND status=200"
                               " ORDER BY id DESC LIMIT 1", (kind, ref)).fetchone()
        if fila:
            return (json.loads(gzip.decompress((self.raiz / fila["body_path"]).read_bytes())),
                    datetime.fromisoformat(fila["received_at"]))
        if self.libres <= 0 or (self.quedan is not None and self.quedan <= self.reserva):
            return None
        status, body, quedan = self.call(sp.API + ruta, self.key)
        recibido = datetime.now(UTC)
        self.libres -= 1
        self.hechas += 1
        self.quedan = quedan
        if status == 429:
            raise SinCupo()
        sp.archivar(self.raiz, self.db, kind, ref, status, body, recibido)
        return (json.loads(body), recibido) if status == 200 else None


class Carpeta:
    """Misma lectura que `Archivo`, desde una descarga de `sofascore_scraper` (`events/.../<id>/*.json.gz`).

    Solo partidos terminados. La recepción real es la fecha del archivo: hay que copiarlo conservándola.
    """
    hechas, quedan = 0, None

    def __init__(self, raiz: Path):
        self.dias, self.dirs = {}, {}
        for f in Path(raiz).rglob("event.json.gz"):
            e = json.loads(gzip.decompress(f.read_bytes()))
            if (e.get("status") or {}).get("type") != "finished":
                continue
            dia = datetime.fromtimestamp(int(e["startTimestamp"]), UTC).date().isoformat()
            self.dias.setdefault(dia, []).append(e)
            self.dirs[str(e["id"])] = f.parent

    def leer(self, kind: str, ref: str, ruta: str):
        if kind == "calendario":
            return {"events": self.dias.get(ref, [])}, None
        f = self.dirs[ref] / "statistics.json.gz"
        if not f.exists():
            return None
        return json.loads(gzip.decompress(f.read_bytes())), datetime.fromtimestamp(f.stat().st_mtime, UTC)


def extraer(doc: dict) -> dict:
    """Parejas válidas del periodo completo. Fila ausente o inválida: no sale en el resultado."""
    datos = doc.get("data") or doc
    out: dict = {}
    for periodo in datos.get("statistics") or []:
        if periodo.get("period") != "ALL":
            continue
        for grupo in periodo.get("groups") or []:
            for item in grupo.get("statisticsItems") or []:
                campo = CAMPOS.get(item.get("key"))
                if not campo:
                    continue
                local, visita, entero = campo
                a, b = item.get("homeValue"), item.get("awayValue")
                if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0
                           and (not entero or x == int(x)) for x in (a, b)):
                    continue
                out[local], out[visita] = (int(a), int(b)) if entero else (float(a), float(b))
    return out


def marcador_igual(evento: dict, goles_local: int, goles_visita: int) -> bool:
    h, a = evento.get("homeScore") or {}, evento.get("awayScore") or {}
    return any((h.get(k), a.get(k)) == (goles_local, goles_visita) for k in ("current", "normaltime"))


def elegir(partido: dict, eventos: list[dict], nombres: dict) -> dict | None:
    """El único evento de la misma liga, a ±36 h, con ambos nombres parecidos y el mismo marcador."""
    ko = partido["kickoff_utc"]
    mismos = {}
    for e in eventos:
        torneo = ((e.get("tournament") or {}).get("uniqueTournament") or {}).get("id")
        if LIGA_DE_TORNEO.get(torneo) != partido["league_id"] or not e.get("startTimestamp"):
            continue
        if abs(datetime.fromtimestamp(int(e["startTimestamp"]), UTC) - ko) > VENTANA:
            continue
        if (parecido((e.get("homeTeam") or {}).get("name") or "", nombres[partido["home_team_id"]]) >= PARECIDO_MIN
                and parecido((e.get("awayTeam") or {}).get("name") or "",
                             nombres[partido["away_team_id"]]) >= PARECIDO_MIN
                and marcador_igual(e, partido["home_goals"], partido["away_goals"])):
            mismos[e["id"]] = e
    return next(iter(mismos.values())) if len(mismos) == 1 else None


def pendientes(desde: str) -> list[dict]:
    """Terminados con marcador y sin la pareja de xG o de amarillas, los recientes primero."""
    return query("""SELECT match_id, league_id, kickoff_utc, home_team_id, away_team_id, home_goals, away_goals
                    FROM matches
                    WHERE status = 'finished' AND kickoff_utc >= %s AND home_goals IS NOT NULL
                      AND away_goals IS NOT NULL
                      AND (home_xg IS NULL AND away_xg IS NULL OR home_yellow IS NULL AND away_yellow IS NULL)
                    ORDER BY kickoff_utc DESC""", (desde,))


def guardar(c, match_id: str, evento_id: int, datos: dict, recibido: datetime) -> list[str]:
    """Escribe cada pareja solo si las dos columnas siguen en NULL; devuelve las columnas rellenadas."""
    hechas = []
    for local, visita, _ in CAMPOS.values():
        if local not in datos:
            continue
        extra, args = "", [datos[local], datos[visita]]
        if local == "home_xg":
            extra, args = ", xg_source = 'sofascore', xg_recorded_at = %s", args + [recibido]
        n = c.execute(f"UPDATE matches SET {local} = %s, {visita} = %s{extra}"
                      f" WHERE match_id = %s AND status = 'finished' AND {local} IS NULL AND {visita} IS NULL",
                      args + [match_id]).rowcount
        if not n:
            continue
        for campo in (local, visita):
            c.execute("""INSERT INTO matches_enriquecimiento (match_id, campo, provider, source_match_id, captured_at)
                         VALUES (%s,%s,'sofascore',%s,%s) ON CONFLICT DO NOTHING""",
                      (match_id, campo, str(evento_id), recibido))
            hechas.append(campo)
    return hechas


def correr(c, archivo: Archivo, desde: str, rollback: bool = True) -> dict:
    from psycopg import Rollback

    informe = {"pendientes": 0, "emparejados": 0, "con_datos": 0, "sin_calendario": 0, "sin_evento": 0,
               "sin_estadisticas": 0, "sin_pedir": 0, "cortado_por_cupo": False, "rellenados": Counter()}
    partidos = pendientes(desde)
    informe["pendientes"] = len(partidos)
    nombres = _nombres(list({p[k] for p in partidos for k in ("home_team_id", "away_team_id")})) if partidos else {}
    hoy = datetime.now(UTC).date()
    calendarios: dict = {}
    listos = []   # se descarga todo antes de abrir la transacción: no retiene filas mientras se pide
    try:
        for p in partidos:
            dia = p["kickoff_utc"].astimezone(UTC).date()
            eventos = None
            # SportsAPIPro agrupa por día de Nueva York: un saque de madrugada UTC está en el día anterior.
            for d in (dia, dia - timedelta(days=1)):
                if d not in calendarios:
                    if d >= hoy:
                        continue
                    r = archivo.leer("calendario", d.isoformat(), "/schedule/%s" % d.isoformat())
                    calendarios[d] = None if r is None else r[0].get("events") or []
                if calendarios[d] is None:
                    continue
                eventos = (eventos or []) + calendarios[d]
                evento = elegir(p, eventos, nombres)
                if evento:
                    break
            else:
                evento = None
            if eventos is None:
                informe["sin_calendario"] += 1
                continue
            if not evento:
                informe["sin_evento"] += 1
                continue
            informe["emparejados"] += 1
            r = archivo.leer("estadisticas", str(evento["id"]), "/api/match/%d/statistics" % evento["id"])
            if r is None:
                informe["sin_pedir"] += 1
                continue
            datos = extraer(r[0])
            if not datos:
                informe["sin_estadisticas"] += 1
                continue
            informe["con_datos"] += 1
            listos.append((p["match_id"], evento["id"], datos, r[1]))
    except SinCupo:
        informe["cortado_por_cupo"] = True
    with c.transaction():
        for fila in listos:
            informe["rellenados"].update(guardar(c, *fila))
        if rollback:
            raise Rollback()
    informe.update(peticiones=archivo.hechas, quedan_hoy=archivo.quedan, aplicado=not rollback,
                   rellenados=dict(informe["rellenados"]))
    return informe


def main(argv=None):
    import argparse

    from ..config import settings

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--desde", default="2026-12-04")
    p.add_argument("--peticiones", type=int, default=0)
    p.add_argument("--reserva", type=int, default=RESERVA)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--carpeta", help="lee una descarga de sofascore_scraper en vez de pedir a SportsAPIPro")
    a = p.parse_args(argv)
    key = os.environ.get("SPORTSAPIPRO_KEY", "")
    if a.peticiones and not a.carpeta and not key:
        raise SystemExit("sin SPORTSAPIPRO_KEY")
    archivo = (Carpeta(Path(a.carpeta)) if a.carpeta else
               Archivo(Path(settings.artifact_dir) / "sportsapipro_relleno", key, a.peticiones, a.reserva))
    with conn() as c:
        informe = correr(c, archivo, a.desde, rollback=not a.aplicar)
    print(json.dumps(informe, ensure_ascii=False, default=str, indent=2))


if __name__ == "__main__":
    main()
