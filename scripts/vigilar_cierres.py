"""Aviso por Telegram si los pronósticos propios de NBA o tenis se quedan sin resultado (canal operativo TG_ALERT_CHAT).

`health.check_open_settlements` vigila lo que vive en la base de fútbol (alta probabilidad, sombra, tarjetas, parley y
escalera). NBA y tenis tienen base y red propias que el worker no ve, así que esto corre en el host por cron, una vez al
día, y solo lee: `docker exec … psql` con la sesión en solo lectura.

- NBA: partido sellado hace más de 36 h sin marcador final, o con jugadores sellados y sin su caja.
- Tenis: el resultado llega con la carga semanal de TML, como otro partido (mismo cruce que `apps/tenis/ops/extraer_sellos.sql`).
  TML no trae la mayoría de las rondas previas: del 22-nov al 13-dic-2026 faltaban 33 de 181 (18 %; 33 % la peor semana) y
  no van a llegar. Por eso no se avisa partido a partido, sino cuando falta más de la mitad: la carga se paró o no casa.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vigilar_disco import ENV, enviar, leer_env  # noqa: E402

NBA_HORAS = 36
CAJA_MIN = 12         # dos equipos y al menos diez jugadores con puntos
TENIS_DIAS = (16, 30)  # un partido del lunes llega como tarde el lunes 14 días después (carga a las 12:00 UTC)
TENIS_MINIMO = 10
TENIS_FALTAN_MAX = 0.5

# Con tope de 30 días: un partido aplazado tras el sello no debe avisar para siempre.
SQL_NBA = f"""
WITH s AS (
  SELECT partido_id, max(objetivo_en) AS inicio, bool_or(mercado LIKE 'jugador:%') AS props
  FROM nba.pronostico GROUP BY 1
  HAVING max(objetivo_en) BETWEEN now() - interval '30 days' AND now() - interval '{NBA_HORAS} hours'),
c AS (
  SELECT s.*, (SELECT count(DISTINCT d.entidad_id) FROM nba.dato d JOIN nba.metrica m USING (metrica_id)
               WHERE d.partido_id = s.partido_id AND m.nombre = 'puntos' AND d.periodo = 0 AND d.fase = 'final') AS n
  FROM s)
SELECT json_build_object('sellados', count(*), 'sin_marcador', count(*) FILTER (WHERE n < 2),
  'sin_caja', count(*) FILTER (WHERE props AND n BETWEEN 2 AND {CAJA_MIN - 1}),
  'ejemplos', (array_agg(partido_id ORDER BY inicio) FILTER (WHERE n < 2 OR (props AND n < {CAJA_MIN})))[1:5]) FROM c"""

SQL_TENIS = f"""
WITH s AS (
  SELECT p.partido_id, p.jugador_1, p.jugador_2, tenis.inicio_efectivo(p.partido_id) AS inicio
  FROM tenis.partido p WHERE EXISTS (SELECT 1 FROM tenis.pronostico x WHERE x.partido_id = p.partido_id)),
c AS (
  SELECT s.*, EXISTS (SELECT 1 FROM tenis.resultado r WHERE r.partido_id = s.partido_id) OR EXISTS (
    SELECT 1 FROM tenis.partido t JOIN tenis.edicion e USING (edicion_id) JOIN tenis.resultado r ON r.partido_id = t.partido_id
    WHERE t.fuente = 'tml' AND t.jugador_1 = s.jugador_1 AND t.jugador_2 = s.jugador_2
      AND abs(e.lunes_semana - s.inicio::date) <= 14) AS con
  FROM s WHERE s.inicio BETWEEN now() - interval '{TENIS_DIAS[1]} days' AND now() - interval '{TENIS_DIAS[0]} days')
SELECT json_build_object('sellados', count(*), 'sin_resultado', count(*) FILTER (WHERE NOT con),
  'ultima_carga', (SELECT max(recibido_en) FROM tenis.partido WHERE fuente = 'tml')) FROM c"""


def consultar(contenedor: str, sql: str) -> dict:
    orden = ("PGOPTIONS='-c default_transaction_read_only=on -c statement_timeout=60000' "
             'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -At')
    r = subprocess.run(["docker", "exec", "-i", contenedor, "sh", "-c", orden], input=sql, capture_output=True,
                       text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(f"{contenedor}: psql terminó con {r.returncode}")
    return json.loads(r.stdout)


def fallo_nba(d: dict) -> str | None:
    partes = [f"{d[k]} {t}" for k, t in (("sin_marcador", "sin marcador final"), ("sin_caja", "sin la caja de jugadores")) if d[k]]
    if not partes:
        return None
    return (f"NBA: de {d['sellados']} partidos con pronóstico, {' y '.join(partes)} más de {NBA_HORAS} h después "
            f"(partidos {', '.join(map(str, d['ejemplos']))})")


def fallo_tenis(d: dict) -> str | None:
    n, sin = d["sellados"], d["sin_resultado"]
    if n < TENIS_MINIMO or sin / n <= TENIS_FALTAN_MAX:
        return None
    return (f"tenis: {sin} de {n} partidos con pronóstico de hace {TENIS_DIAS[0]}-{TENIS_DIAS[1]} días siguen sin resultado; "
            f"última carga de TML con partidos nuevos: {(d['ultima_carga'] or 'ninguna')[:10]}")


REVISIONES = (("nba", "nba-db", SQL_NBA, fallo_nba), ("tenis", "tenis-db", SQL_TENIS, fallo_tenis))


def revisar(leer=consultar) -> tuple[dict, list[str]]:
    datos, fallos = {}, []
    for nombre, contenedor, sql, juzgar in REVISIONES:
        try:
            datos[nombre] = leer(contenedor, sql)
            fallo = juzgar(datos[nombre])
        except Exception as exc:  # noqa: BLE001 — no poder comprobarlo también se avisa
            datos[nombre], fallo = {"error": type(exc).__name__}, f"{nombre}: no se pudo comprobar ({type(exc).__name__})"
        if fallo:
            fallos.append(fallo)
    return datos, fallos


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--simulacro", action="store_true", help="solo muestra la situación: no envía nada")
    a = p.parse_args()
    datos, fallos = revisar()
    informe = {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"), **datos, "fallos": fallos}
    if fallos and not a.simulacro:
        try:
            enviar("🔴 QUANTFUT · Pronósticos sin cerrar:\n" + "\n".join(f"• {f}" for f in fallos), leer_env(ENV))
        except Exception as exc:  # noqa: BLE001 — solo el tipo: la URL de Telegram lleva el token
            informe["error_envio"] = type(exc).__name__
    print(json.dumps(informe, ensure_ascii=False))
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
