"""La API no abre más conexiones a la vez de las que la base aguanta (nba-db murió 27 veces por memoria)."""
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from nba.api import app as api


def test_las_peticiones_simultaneas_no_abren_mas_conexiones_que_el_cupo(monkeypatch):
    abiertas, maximo, cerrojo = [0], [0], threading.Lock()

    class Base:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            with cerrojo:
                abiertas[0] -= 1

        def execute(self, *_):
            time.sleep(0.05)
            return self

        def fetchall(self):
            return []

    def conectar(*_, **__):
        with cerrojo:
            abiertas[0] += 1
            maximo[0] = max(maximo[0], abiertas[0])
        return Base()

    monkeypatch.setattr(api.psycopg, "connect", conectar)
    with TestClient(api.crear_app("postgresql://falsa")) as cliente, ThreadPoolExecutor(30) as hilos:
        estados = list(hilos.map(lambda _: cliente.get("/nba/v1/cartelera?fecha=2026-12-16").status_code, range(30)))
    assert estados == [200] * 30
    assert maximo[0] <= api.MAX_CONEXIONES
    assert abiertas[0] == 0
