import gzip
import importlib.util
import io
import json
import tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

RUTA = Path(__file__).parents[1] / "scripts" / "sofascore_desde_pc.py"
spec = importlib.util.spec_from_file_location("sofascore_desde_pc", RUTA)
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

AHORA = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
VIEJO = (AHORA - timedelta(days=5)).timestamp()
NUEVO = (AHORA - timedelta(hours=10)).timestamp()


def estado(inicio, horas):
    return [(datetime.fromtimestamp(inicio, timezone.utc) + timedelta(hours=horas)).isoformat(), inicio]


@pytest.mark.parametrize("local,remoto,inicio,deporte,esperado", [
    (None, None, VIEJO, "football", "bajar"),
    (None, None, NUEVO, "football", "nada"),                        # aún provisional: su cargador lo descartaría
    (None, None, NUEVO, "basketball", "bajar"),                     # la NBA lee los últimos 4 días
    (None, None, None, "tennis", "bajar"),
    (estado(VIEJO, 80), None, VIEJO, "football", "subir"),
    (None, estado(VIEJO, 80), VIEJO, "football", "nada"),
    (estado(VIEJO, 3), estado(VIEJO, 3), VIEJO, "basketball", "bajar"),   # provisional ya cumplido: se relee
    (estado(NUEVO, 3), estado(NUEVO, 3), NUEVO, "basketball", "nada"),
    (estado(NUEVO, 3), None, NUEVO, "basketball", "subir"),
    (None, estado(VIEJO, 3), None, "tennis", "bajar"),              # la hora sale del partido guardado
])
def test_decidir(local, remoto, inicio, deporte, esperado):
    assert pc.decidir(local, remoto, inicio, deporte, AHORA) == esperado


def test_calendario_retrocede_hasta_cubrir_la_fecha():
    dia = 86400
    def pedir(torneo, temporada, tipo, n):
        inicio = AHORA.timestamp() - (n + 1) * 10 * dia
        return {"events": [{"id": n, "startTimestamp": inicio, "status": {"type": "finished"}}], "hasNextPage": True}
    paginas = pc.leer_calendario(pedir, 17, 1, AHORA - timedelta(days=25), con_proximos=False)
    assert [s for s, _ in paginas] == ["last_0", "last_1", "last_2"]
    assert set(pc.terminados([p for _, p in paginas], AHORA - timedelta(days=25))) == {0, 1}
    assert [s for s, _ in pc.leer_calendario(pedir, 132, 1, AHORA, con_proximos=True)] == ["last_0", "next_0"]


def crear(raiz, i, estado_bloque="ok"):
    carpeta = raiz / "events" / str(i)[:2] / str(i)[2:5] / str(i)
    carpeta.mkdir(parents=True)
    (carpeta / "event.json.gz").write_bytes(gzip.compress(json.dumps({"startTimestamp": 1}).encode()))
    (carpeta / "statistics.json.gz").write_bytes(b"x")
    (carpeta / "manifest.json").write_text(json.dumps(
        {"observation": {"observed_at_utc": "2026-12-01T00:00:00+00:00"}, "slices": {"statistics": {"state": estado_bloque}}}))


def test_estado_y_paquete(tmp_path):
    crear(tmp_path, 14023948)
    crear(tmp_path, 14023949, "error")
    assert pc.leer_estado(tmp_path, 14023948) == ["2026-12-01T00:00:00+00:00", 1]
    assert pc.leer_estado(tmp_path, 14023949) is None and pc.leer_estado(tmp_path, 1) is None
    with tarfile.open(fileobj=io.BytesIO(pc.empaquetar(tmp_path, [14023948]))) as tar:
        nombres = tar.getnames()
    assert nombres[-1] == "events/14/023/14023948/manifest.json" and len(nombres) == 3
