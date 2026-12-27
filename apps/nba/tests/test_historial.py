"""Historial de 30 días: un pronóstico sellado por familia y partido, con los fallos dentro y sin cuentas a medias."""
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from nba.api import app as api, historial as h

AHORA = datetime(2026, 12, 27, 16, tzinfo=UTC)


def m(id_, market, p, precio=1.3, outcome="win", publicable=False):
    return {"id": id_, "market": market, "probability": p, "price": precio, "outcome": outcome, "publicable": publicable}


def test_elige_uno_por_familia_con_la_regla_de_cada_grupo():
    filas = h.elegidos({"markets": [
        m("w1", "winner", .4, None, "win"), m("w2", "winner", .6, None, "loss"),
        m("h1", "handicap", .99, 1.01), m("h2", "handicap", .85, publicable=True, outcome="loss"),
        m("p1", "player_points", .97), m("p2", "player_points", .9, 1.1), m("p3", "player_points", .7), m("p4", "player_points", .65),
        m("t1", "game_total", .9, publicable=False)]}, 1.20)
    assert {f["market"]: (f["id"], f["publicado"]) for f in filas} == {
        "winner": ("w2", True), "handicap": ("h2", True), "player_points": ("p3", False)}


def test_un_pendiente_o_devuelto_no_se_cambia_por_otro_que_si_acerto():
    filas = h.elegidos({"markets": [m("a", "player_points", .8, outcome="void"), m("b", "player_points", .7, outcome="win")]}, 1.20)
    assert filas == []


@pytest.mark.parametrize("ultimo, esperado", [(date(2026, 12, 27), date(2026, 11, 27)), (date(2026, 11, 5), h.INICIO)])
def test_ventana_de_30_dias_nunca_antes_del_inicio(ultimo, esperado):
    assert h.ventana(AHORA, ultimo) == esperado


def _historial(monkeypatch, partidos):
    consultas = []

    class Db:
        def execute(self, sql, params=()):
            self.r = [(pid, p["fecha"]) for pid, p in partidos.items()] if "GROUP BY" in sql else (params[0],)
            return self

        def fetchall(self):
            return self.r

        fetchone = fetchall

    @contextmanager
    def conexion():
        yield Db()

    def consultar(_db, fila):
        consultas.append(fila[0])
        return {"markets": partidos[fila[0]]["markets"], "destacado": None}

    def resumen(_db, fila):
        p = partidos[fila[0]]
        return {"id": fila[0], "inicio_utc": p["fecha"].isoformat(), "resultado": p.get("resultado", {"local": 1, "visitante": 0}),
                "pronostico": {"sellado_en": (p["fecha"] + timedelta(minutes=p.get("sello", -60))).isoformat()}}
    monkeypatch.setattr(h.mercados_partido, "consultar", consultar)
    monkeypatch.setattr(h.time, "sleep", lambda _s: None)
    return h.Historial(conexion, resumen), consultas


def test_cuenta_fallos_y_deja_fuera_lo_sellado_tarde_lo_pendiente_y_lo_antiguo(monkeypatch):
    gana, falla = [m("a", "winner", .7, None, "win")], [m("b", "winner", .7, None, "loss")]
    hist, consultas = _historial(monkeypatch, {
        1: {"fecha": AHORA - timedelta(hours=5), "markets": gana}, 2: {"fecha": AHORA - timedelta(days=6), "markets": falla},
        3: {"fecha": AHORA - timedelta(days=6), "markets": gana, "sello": 5},
        4: {"fecha": AHORA - timedelta(hours=1), "markets": gana, "resultado": None},
        5: {"fecha": AHORA - timedelta(days=40), "markets": gana}})
    assert hist.foto() is None
    hist.actualizar(AHORA)
    foto = hist.foto()
    assert foto["familias"] == [{"id": "winner", "ganados": 1, "resueltos": 2, "publicado": True}]
    assert [p["id"] for p in foto["partidos"]] == [1, 2] and foto["desde"] == "2026-11-27"
    assert 5 not in consultas
    consultas.clear()
    hist.actualizar(AHORA)
    assert 2 not in consultas and 1 in consultas      # lo cerrado no se recalcula; lo reciente sí


def test_la_api_avisa_mientras_prepara_y_luego_comprime(monkeypatch):
    app = api.crear_app("postgresql://falsa")
    cliente = TestClient(app)
    r = cliente.get("/nba/v1/historial")
    assert r.status_code == 503 and r.headers["retry-after"] == "30"
    app.state.historial._foto = {"dias": 30, "familias": [], "partidos": []}
    r = cliente.get("/nba/v1/historial")
    assert r.json()["dias"] == 30 and r.headers["content-encoding"] == "gzip"
