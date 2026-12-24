"""Descarga en el PC los partidos recientes de SofaScore que le faltan al VPS y se los sube.

SofaScore rechaza la IP del VPS (403 «challenge») y acepta la del PC. El VPS sigue mandando: de él salen los torneos seguidos,
los partidos ATP/WTA terminados y lo que ya tiene; aquí solo se baja lo que falta. No cambia código en el VPS ni usa los
respaldos de pago. Se puede cortar en cualquier momento: la pasada siguiente retoma lo que falte.

Usa la librería del scraper, así que se ejecuta con su entorno:
    C:/Users/huye/Documents/SOFASCORE/.venv/Scripts/python.exe scripts/sofascore_desde_pc.py [--desde 2026-11-01] [--aplicar]
Sin `--aplicar` consulta los calendarios y dice cuánto falta, sin guardar ni subir nada.
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import logging
import os
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

UTC = timezone.utc
VENTANA = timedelta(hours=72)     # antes de inicio + 72 h el registro es provisional (regla del scraper y del cargador)
MAX_PAGINAS = 12                  # 30 partidos por página
LOTE = 60                         # partidos que se bajan antes de subirlos: un corte pierde como mucho un lote
CONEXIONES = 6
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=30"]
REMOTO = "cd ~/sofascore-scraper && "

# Se envían por la entrada estándar: en el VPS no queda ningún archivo nuevo de código.
SEGUIDOS = r'''
import json, sqlite3, sys
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, "scripts")
from sofascore_tennis_sync import select_events
desde, hasta = map(date.fromisoformat, ARGS)
db = sqlite3.connect(Path("data/.meta/state.db").resolve().as_uri() + "?mode=ro", uri=True)
torneos = db.execute("select entity_id, name, sport from follows where enabled = 1 and kind = 'tournament'").fetchall()
tenis, dia = set(), desde
while dia <= hasta:
    tenis.update(select_events(Path.home() / "tenis-equivalencias" / "data", dia)[0])
    dia += timedelta(days=3)      # cada consulta cubre el día anterior, el propio y el siguiente
tenis.update(select_events(Path.home() / "tenis-equivalencias" / "data", hasta)[0])
print(json.dumps({"torneos": torneos, "tenis": sorted(tenis)}))
'''
ESTADO = r'''
import gzip, json
from pathlib import Path
''' + "{leer}" + r'''
print(json.dumps({str(i): leer_estado(Path("data/v3"), i) for i in ARGS}))
'''
CALENDARIOS = r'''
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, ".")
from sofascore_scraper.config import loader
from sofascore_scraper.services.listing import ScheduleLister
from sofascore_scraper.store import open_store
lister = ScheduleLister(open_store(Path(loader.active_settings().storage.data_dir).resolve()), only_finished=False)
for torneo, temporada, sub, pagina, recibido in ARGS:
    lister.save_page(torneo, temporada, sub, pagina, meta={"filtered": True}, fetched_at=datetime.fromisoformat(recibido))
print(len(ARGS))
'''
LEER_ESTADO = r'''
def leer_estado(raiz, i):
    """[observado, inicio] de un partido completo; None si no está o si algún bloque quedó en error."""
    t = str(i)
    carpeta = raiz / "events" / t[:2] / t[2:5] / t
    try:
        m = json.loads((carpeta / "manifest.json").read_text(encoding="utf-8"))
        inicio = json.loads(gzip.decompress((carpeta / "event.json.gz").read_bytes())).get("startTimestamp")
    except (OSError, ValueError, EOFError):
        return None
    if any(s.get("state") == "error" for s in (m.get("slices") or {}).values()):
        return None
    return [(m.get("observation") or {}).get("observed_at_utc"), inicio]
'''
exec(LEER_ESTADO)  # noqa: S102 - una sola definición para el PC y para el VPS


def asentado(estado) -> bool:
    if not estado or not estado[0] or not estado[1]:
        return False
    return datetime.fromisoformat(estado[0]) >= datetime.fromtimestamp(estado[1], UTC) + VENTANA


def decidir(local, remoto, inicio, deporte, ahora) -> str:
    """"bajar", "subir" o "nada" para un partido terminado. `inicio` es None cuando solo se conoce el id (tenis)."""
    if asentado(remoto):
        return "nada"
    if asentado(local):
        return "subir"
    inicio = inicio or (local or remoto or [None, None])[1]
    maduro = inicio is not None and ahora >= datetime.fromtimestamp(inicio, UTC) + VENTANA
    if maduro:
        return "bajar"
    if deporte == "football":     # su cargador descarta lo provisional: se baja una sola vez, ya asentado
        return "nada"
    if local is None and remoto is None:
        return "bajar"
    return "subir" if remoto is None else "nada"


def terminados(paginas, desde) -> dict:
    limite = desde.timestamp()
    return {e["id"]: e["startTimestamp"] for p in paginas for e in p.get("events") or []
            if (e.get("status") or {}).get("type") == "finished" and (e.get("startTimestamp") or 0) >= limite}


def leer_calendario(pedir, torneo, temporada, desde, con_proximos):
    """Páginas `last_N` hasta cubrir `desde`; la NBA lleva además `next_0`, que lee su cargador."""
    paginas = []
    for n in range(MAX_PAGINAS):
        datos = pedir(torneo, temporada, "last", n)
        eventos = (datos or {}).get("events") or []
        if not eventos:
            break
        paginas.append((f"last_{n}", {"events": eventos, "hasNextPage": bool(datos.get("hasNextPage")), "source": f"last/{n}"}))
        if not datos.get("hasNextPage") or min(e["startTimestamp"] for e in eventos) < desde.timestamp():
            break
    if con_proximos:
        datos = pedir(torneo, temporada, "next", 0)
        if (datos or {}).get("events"):
            paginas.append(("next_0", {"events": datos["events"], "hasNextPage": bool(datos.get("hasNextPage")), "source": "next/0"}))
    return paginas


def remoto(host, codigo, argumentos):
    """Ejecuta `codigo` con el Python del scraper del VPS; los argumentos viajan dentro del guion."""
    guion = "import json\nARGS = json.loads(%r)\n%s" % (json.dumps(argumentos), codigo)
    r = subprocess.run([*SSH, host, REMOTO + ".venv/bin/python -"], input=guion.encode(), capture_output=True)
    if r.returncode:
        raise RuntimeError("VPS: " + r.stderr.decode("utf-8", "replace")[-600:])
    return json.loads(r.stdout.decode().splitlines()[-1])


def empaquetar(raiz, ids) -> bytes:
    """tar de las carpetas; el manifest va al final para que un corte no deje un partido que parezca completo."""
    salida = io.BytesIO()
    with tarfile.open(fileobj=salida, mode="w") as tar:
        for i in ids:
            t = str(i)
            carpeta = raiz / "events" / t[:2] / t[2:5] / t
            for f in sorted(carpeta.iterdir(), key=lambda p: (p.name == "manifest.json", p.name)):
                tar.add(f, arcname=f.relative_to(raiz).as_posix(), recursive=False)
    return salida.getvalue()


def subir(host, raiz, ids):
    grupos = [g for g in (ids[k::CONEXIONES] for k in range(CONEXIONES)) if g]

    def enviar(grupo):
        r = subprocess.run([*SSH, host, REMOTO + "tar -xf - --no-same-owner --no-same-permissions -C data/v3"],
                           input=empaquetar(raiz, grupo), capture_output=True)
        if r.returncode:
            raise RuntimeError("subida: " + r.stderr.decode("utf-8", "replace")[-400:])

    with ThreadPoolExecutor(CONEXIONES) as grupo:
        list(grupo.map(enviar, grupos))


def reindexar(host):
    """El índice del scraper del VPS no ve solo los archivos copiados. Revisa todo el árbol, así que un fallo se
    corrige en la pasada siguiente; los cargadores leen los archivos y no dependen de él."""
    r = subprocess.run([*SSH, host, REMOTO + ".venv/bin/ssc --quiet --wait 600 catalog reconcile"], capture_output=True)
    if r.returncode:
        print("aviso: el VPS no reindexó (" + r.stderr.decode("utf-8", "replace")[-300:] + ")")


def en_bloques(lista, n):
    return [lista[k:k + n] for k in range(0, len(lista), n)]


def un_solo_proceso(ruta):
    import msvcrt
    archivo = open(ruta, "a+")
    try:
        archivo.seek(0)
        msvcrt.locking(archivo.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        return None
    return archivo


def main() -> int:
    analizador = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analizador.add_argument("--desde", type=date.fromisoformat, help="primer día (UTC); por defecto, hace 21 días")
    analizador.add_argument("--host", default="quantfut")
    analizador.add_argument("--scraper", type=Path, default=Path(r"C:\Users\huye\Documents\SOFASCORE"))
    analizador.add_argument("--registro", type=Path, help="archivo donde añadir la salida")
    analizador.add_argument("--aplicar", action="store_true")
    args = analizador.parse_args()

    if args.registro:             # tarea programada oculta: todo va al archivo
        sys.stdout = sys.stderr = open(args.registro, "a", encoding="utf-8", errors="replace", buffering=1)
        print(f"{datetime.now(UTC).isoformat(timespec='seconds')} inicio")
    else:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    logging.disable(logging.INFO)
    os.chdir(args.scraper)
    sys.path.insert(0, str(args.scraper))
    for proveedor in ("SCRAPFLY", "ZENROWS", "SCRAPEDO"):   # solo peticiones directas: nunca gasta créditos
        os.environ[f"SOFASCORE_{proveedor}__ENABLED"] = "false"
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(args.scraper / ".runtime" / "browsers"))
    os.environ["PYTHONUTF8"] = "1"
    cerrojo = un_solo_proceso(args.scraper / ".runtime" / "desde_pc.lock")
    if cerrojo is None:
        print("ya hay otra pasada en marcha")
        return 0

    from sofascore_scraper.client import endpoints
    from sofascore_scraper.client.transport import make_api_request
    from sofascore_scraper.config import loader
    from sofascore_scraper.exceptions import ResourceNotFoundError
    from sofascore_scraper.services.listing import ScheduleLister
    from sofascore_scraper.store import open_store

    ahora = datetime.now(UTC)
    dia = args.desde or (ahora - timedelta(days=21)).date()
    desde = datetime(dia.year, dia.month, dia.day, tzinfo=UTC)
    raiz = Path(loader.active_settings().storage.data_dir).resolve() / "v3"

    def api(ruta):
        try:
            return make_api_request(ruta, max_retries=2, raise_errors=True)
        except ResourceNotFoundError:
            return None

    vps = remoto(args.host, SEGUIDOS, [dia.isoformat(), ahora.date().isoformat()])
    partidos, calendarios = {i: (None, "tennis") for i in vps["tenis"]}, []
    for torneo, nombre, deporte in vps["torneos"]:
        temporadas = (api(endpoints.seasons(torneo)) or {}).get("seasons") or []
        if not temporadas:
            print(f"{nombre}: sin lista de temporadas")
            continue
        propios = {}
        for temporada in temporadas[:2]:      # la primera puede ser la del año que viene, aún sin partidos jugados
            paginas = leer_calendario(lambda *q: api(endpoints.season_events_page(*q)), torneo, temporada["id"], desde,
                                      con_proximos=torneo == 132)
            recibido = datetime.now(UTC).isoformat()
            calendarios += [[torneo, temporada["id"], sub, pagina, recibido] for sub, pagina in paginas]
            propios.update(terminados([p for _, p in paginas], desde))
            if any(sub.startswith("last") for sub, _ in paginas):
                break
        partidos.update({i: (inicio, deporte) for i, inicio in propios.items()})
        print(f"{nombre}: {len(propios)} terminados desde {dia}", flush=True)

    en_vps = remoto(args.host, ESTADO.replace("{leer}", LEER_ESTADO), sorted(partidos))
    plan = {"bajar": [], "subir": [], "nada": []}
    for i, (inicio, deporte) in sorted(partidos.items(), key=lambda x: -(x[1][0] or 0)):   # primero lo más reciente
        plan[decidir(leer_estado(raiz, i), en_vps[str(i)], inicio, deporte, ahora)].append(i)
    print({k: len(v) for k, v in plan.items()}, flush=True)
    if not args.aplicar:
        print("simulacro: no se guardó ni se subió nada")
        return 0

    lister = ScheduleLister(open_store(raiz.parent), only_finished=False)
    for torneo, temporada, sub, pagina, recibido in calendarios:
        lister.save_page(torneo, temporada, sub, pagina, meta={"filtered": True}, fetched_at=datetime.fromisoformat(recibido))
    for bloque in en_bloques(calendarios, 5):
        remoto(args.host, CALENDARIOS, bloque)

    subidos, fallidos = 0, []
    for bloque in en_bloques(plan["subir"], LOTE) + en_bloques(plan["bajar"], LOTE):
        bajada = 0
        if bloque[0] in set(plan["bajar"]):
            bajada = subprocess.run([sys.executable, "-m", "sofascore_scraper.cli.main", "--quiet", "--wait", "600",
                                     "fetch", "event", *map(str, bloque)],
                                    stdout=sys.stdout, stderr=sys.stderr).returncode
        listos = [i for i in bloque if leer_estado(raiz, i)]
        fallidos += [i for i in bloque if i not in listos]
        if listos:
            subir(args.host, raiz, listos)
            llegaron = remoto(args.host, ESTADO.replace("{leer}", LEER_ESTADO), listos)
            distintos = [i for i in listos if llegaron[str(i)] != leer_estado(raiz, i)]
            fallidos += distintos
            subidos += len(listos) - len(distintos)
        print(f"{datetime.now(UTC):%H:%M} subidos {subidos}, con fallo {len(fallidos)}", flush=True)
        if bajada == 4:           # el propio scraper se detuvo: SofaScore no responde
            print("SofaScore dejó de responder; sigue la próxima pasada")
            break
    reindexar(args.host)
    print(json.dumps({"fin": datetime.now(UTC).isoformat(timespec="seconds"), "subidos": subidos, "fallidos": fallidos}))
    return 1 if fallidos else 0


if __name__ == "__main__":
    try:
        codigo = main()
    except Exception as e:        # sin internet o sin VPS: la próxima pasada lo reintenta
        print(f"error: {type(e).__name__}: {str(e)[:600]}")
        codigo = 1
    sys.exit(codigo)
