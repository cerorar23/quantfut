"""Calendario y alineaciones NBA recientes, con las menos peticiones posibles (vive en `scripts/` del scraper del VPS).

SofaScore rechaza las peticiones directas y los proxies de pago tienen poco cupo. `sync --tournament 132` rehace el calendario entero
(más de 400 peticiones) y nunca llegaba a terminar. Aquí se piden solo la página de últimos partidos, la de próximos y, de cada
partido terminado en los últimos `DIAS` días sin alineaciones, `/event` y `/lineups`. Es lo único que lee
`nba.v2.fuentes.sofascore_arbol`.
"""
from datetime import datetime, timedelta, timezone
import json
import os
import subprocess
import sys
from pathlib import Path

UTC = timezone.utc                # el VPS usa Python 3.10, sin datetime.UTC
TORNEO, TEMPORADA = 132, 100772   # 2026-27
DIAS = 4                          # la misma ventana que el cargador
SOLO_ALINEACIONES = {"basketball": {"disable": ["statistics", "team_streaks", "pregame_form", "h2h", "incidents"]}}


def ejecutar(pedir, guardar, bajar, tiene_alineaciones, ahora: datetime) -> dict:
    """pedir("last"|"next") -> respuesta; guardar(tipo, pagina); bajar([ids])."""
    recientes, paginas, fallos = [], 0, []
    for tipo in ("last", "next"):
        try:
            datos = pedir(tipo)
        except Exception as e:          # sin cupo o rechazo: la otra página todavía puede servir
            fallos.append(f"{tipo}: {type(e).__name__}")
            continue
        eventos = (datos or {}).get("events") or []
        if not eventos:
            continue
        guardar(tipo, {"events": eventos, "hasNextPage": bool(datos.get("hasNextPage")), "source": f"{tipo}/0"})
        paginas += 1
        if tipo == "last":
            desde = (ahora - timedelta(days=DIAS)).timestamp()
            recientes = [e["id"] for e in eventos if e["status"]["type"] == "finished" and e["startTimestamp"] >= desde]
    pendientes = [i for i in recientes if not tiene_alineaciones(i)]
    if pendientes:
        bajar(pendientes)
    resumen = {"paginas": paginas, "partidos": len(pendientes)}
    return {**resumen, "fallos": fallos} if fallos else resumen


def main() -> int:
    from sofascore_scraper.client import endpoints
    from sofascore_scraper.client.transport import make_api_request
    from sofascore_scraper.config import loader
    from sofascore_scraper.services.listing import ScheduleLister, schedule_sub
    from sofascore_scraper.store import open_store

    datos = Path(loader.active_settings().storage.data_dir).resolve()
    store = open_store(datos)
    lister = ScheduleLister(store, only_finished=False)
    codigo = [0]

    def pedir(tipo):
        return make_api_request(endpoints.season_events_page(TORNEO, TEMPORADA, tipo, 0), max_retries=1, raise_errors=True)

    def guardar(tipo, pagina):
        lister.save_page(TORNEO, TEMPORADA, schedule_sub(tipo, 0), pagina, meta={"filtered": True}, fetched_at=datetime.now(UTC))

    def tiene(i):
        texto = str(i)
        return (datos / "v3" / "events" / texto[:2] / texto[2:5] / texto / "lineups.json.gz").exists()

    def bajar(ids):
        codigo[0] = subprocess.run([sys.executable, "main.py", "--quiet", "--wait", "600", "fetch", "event", *map(str, ids)],
                                   env={**os.environ, "SOFASCORE_SLICES": json.dumps(SOLO_ALINEACIONES)}, check=False).returncode

    resumen = ejecutar(pedir, guardar, bajar, tiene, datetime.now(UTC))
    print(json.dumps({"nba_reciente": resumen}), flush=True)
    return codigo[0] or (1 if resumen.get("fallos") else 0)


if __name__ == "__main__":
    sys.exit(main())
