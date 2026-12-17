"""Paso NBA del scraper de SofaScore: pide lo mínimo (dos páginas de calendario y las alineaciones que faltan)."""
from datetime import datetime, timedelta, UTC
import importlib.util
from pathlib import Path

RUTA = Path(__file__).resolve().parents[2] / "ops" / "sofascore_scraper" / "sofascore_nba_reciente.py"
_spec = importlib.util.spec_from_file_location("sofascore_nba_reciente", RUTA)
paso = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(paso)

AHORA = datetime(2026, 12, 17, 6, tzinfo=UTC)


def evento(i, dias_atras, estado="finished"):
    return {"id": i, "status": {"type": estado}, "startTimestamp": (AHORA - timedelta(days=dias_atras)).timestamp()}


def test_pide_dos_paginas_y_solo_las_alineaciones_recientes_que_faltan():
    paginas = {"last": {"events": [evento(1, 10), evento(2, 2), evento(3, 1), evento(4, 0.1, "inprogress")], "hasNextPage": True},
               "next": {"events": [evento(5, -1, "notstarted")], "hasNextPage": True}}
    guardadas, bajadas = [], []

    resumen = paso.ejecutar(paginas.__getitem__, lambda tipo, pagina: guardadas.append((tipo, pagina)), bajadas.extend,
                            lambda i: i == 2, AHORA)

    assert [t for t, _ in guardadas] == ["last", "next"]
    assert guardadas[0][1]["source"] == "last/0" and len(guardadas[0][1]["events"]) == 4
    assert bajadas == [3]                       # 1 es viejo, 2 ya está y 4 no ha terminado
    assert resumen == {"paginas": 2, "partidos": 1}


def test_sin_nada_pendiente_no_llama_a_bajar():
    llamadas = []
    paso.ejecutar(lambda tipo: {"events": []}, lambda *a: None, llamadas.append, lambda i: False, AHORA)
    assert llamadas == []


def test_el_cron_reparte_como_mucho_el_tope_al_paso_nba(monkeypatch):
    spec = importlib.util.spec_from_file_location("sofascore_proxy_cron", RUTA.with_name("sofascore_proxy_cron.py"))
    cron = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(__import__("sys").modules, spec.name, cron)
    spec.loader.exec_module(cron)
    monkeypatch.setattr(cron, "accounted", lambda *a: 0)
    cupo = {n: (AHORA, AHORA + timedelta(days=10), techo, 5, True) for n, techo in (("scrapedo", 11), ("zenrows", 44), ("scrapfly", 25))}

    _, informe = cron.phase_environment(Path("."), cupo, tennis=False, limit=30)
    assert (informe["scrapedo"]["available"], informe["zenrows"]["available"], informe["scrapfly"]["available"]) == (11, 19, 0)

    _, sin_tope = cron.phase_environment(Path("."), cupo, tennis=False)
    assert sin_tope["zenrows"]["available"] == 44


def test_una_pagina_que_falla_no_impide_bajar_lo_de_la_otra():
    def pedir(tipo):
        if tipo == "next":
            raise RuntimeError("sin cupo")
        return {"events": [evento(3, 1)]}

    bajadas = []
    resumen = paso.ejecutar(pedir, lambda *a: None, bajadas.extend, lambda i: False, AHORA)

    assert bajadas == [3]
    assert resumen == {"paginas": 1, "partidos": 1, "fallos": ["next: RuntimeError"]}
