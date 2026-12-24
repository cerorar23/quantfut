"""Tareas del worker que comparten candado: la que corre cada pocos minutos no puede dejar sin turno a las demás."""
from collections import defaultdict
from pathlib import Path
import re

CRONTAB = Path(__file__).parents[1] / "scripts" / "crontab"
LINEA = re.compile(r"^(\S+ \S+ \S+ \S+ \S+) .*flock -(n|w \d+) (\S+) (.*?)>>")


def test_en_un_candado_compartido_solo_una_tarea_se_salta_el_turno():
    por_candado = defaultdict(list)
    for linea in CRONTAB.read_text(encoding="utf-8").splitlines():
        if m := LINEA.match(linea):
            por_candado[m[3]].append((m[1], m[2], m[4].strip()))
    compartidos = {k: v for k, v in por_candado.items() if len(v) > 1}
    assert "/tmp/fotmob_captura.lock" in compartidos
    for candado, tareas in compartidos.items():
        sin_espera = [t for t in tareas if t[1] == "n"]
        assert len(sin_espera) <= 1, f"{candado}: {sin_espera}"
        assert all(t[0].startswith("*/") for t in sin_espera), sin_espera
