"""Nada queda abierto: aplazados, sin cierre de mercado y patas sin resultado (auditoría del 26-dic-2026)."""
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from qf.ingest import propline_shared as ps
from qf.ingest import tenis_resultados as tr
from qf.model import shadow
from qf.publish import alta_prob_datos as ad
from qf.publish import alta_prob_ext as ae
from qf.publish import escalera_ext as ext
from qf.publish import parley_v2_liquidacion as liq
from qf.publish import shadow_sharp as ss

NOW = datetime(2026, 12, 26, 20, 0, tzinfo=timezone.utc)
APLAZADO = dict(match_id="m", market="corners", selection="over", line=8.5, status="postponed", home_goals=None,
                away_goals=None, home_corners=None, away_corners=None, kickoff_utc=NOW - timedelta(days=5), price=1.5,
                observed_price=2.0)


@pytest.mark.parametrize("modulo,clave,esperado", [
    (ad, "alta_id", ("x", "void", None, None, None)), (ae, "ext_id", ("x", "void", None, None, None)),
    (shadow, "shadow_pick_id", ("x",)), (ss, "offer_id", ("x",))])
def test_aplazado_se_liquida_como_nulo(monkeypatch, modulo, clave, esperado):
    consultas, hechos = [], []
    monkeypatch.setattr(modulo, "query", lambda q, p=(): consultas.append(q) or [dict(APLAZADO, **{clave: "x"})])
    monkeypatch.setattr(modulo, "execute", lambda q, p=(): hechos.append((q, p)) or 1)
    assert modulo.settle_pending()["settled"] == 1
    assert "'postponed'" in consultas[0] and [p for _, p in hechos] == [esperado]
    if modulo in (shadow, ss):
        assert "'void'" in hechos[0][0]


def test_sombra_sin_cierre_completo_guarda_el_resultado_sin_clv(monkeypatch):
    hechos = []
    fila = dict(APLAZADO, shadow_pick_id="x", selection="home", status="finished", home_goals=2, away_goals=0)
    monkeypatch.setattr(shadow, "query", lambda q, p=(): [fila])
    monkeypatch.setattr(shadow, "_closing", lambda m: {"home": 1.9})
    monkeypatch.setattr(shadow, "execute", lambda q, p=(): hechos.append(p) or 1)
    assert shadow.settle_pending() == {"settled": 1, "n_with_clv": 0, "avg_clv": None}
    assert hechos == [("x", None, None, None, None, None, "win")]


def _parley(monkeypatch, tmp_path, patas, tickets, **kw):
    guardadas, cerrados, avisos = [], [], []
    from qf.publish import telegram as tg
    monkeypatch.setattr(tr, "settings", replace(tr.settings, sportsapipro_key="", artifact_dir=str(tmp_path)))
    monkeypatch.setattr(tg, "alert", avisos.append)
    monkeypatch.setattr(liq, "_pendientes", lambda now: patas)
    monkeypatch.setattr(liq, "_guardar_pata", lambda i, o, v, f: guardadas.append((i, o, f)) or 1)
    monkeypatch.setattr(liq, "_tickets_pendientes", lambda: tickets)
    monkeypatch.setattr(liq, "_guardar_ticket", lambda i, o, f: cerrados.append((i, o, f)) or 1)
    liq.liquidar_pendientes(NOW, leer_filas=lambda *a: [], **kw)
    return guardadas, cerrados, avisos


def _pata(dias, **kw):
    inicio = NOW - timedelta(days=dias)
    return dict(dict(pata_id="p", deporte="tenis", evento_id="7", mercado="h2h", seleccion="home", linea=None, jugador_id=None,
                     casa="b", inicio_utc=inicio, evento=["7", "tennis", inicio.isoformat(), "A", "B"]), **kw)


def test_parley_cierra_a_los_cinco_dias_y_nunca_como_ganado(monkeypatch, tmp_path):
    fila = lambda t, o, f="propline": dict(ticket_id=t, price=1.5, outcome=o, fuente=f)
    tickets = [fila("t1", "win"), fila("t1", "void", "sin_resultado"), fila("t2", "loss"), fila("t2", "void", "sin_resultado"),
               fila("t3", "win"), fila("t3", "void")]
    guardadas, cerrados, avisos = _parley(monkeypatch, tmp_path, [_pata(6)], tickets, marcador=lambda p, n: (None, None))
    assert guardadas == [("p", "void", "sin_resultado")]
    assert cerrados == [("t1", "nulo", 1.0), ("t2", "perdido", 0.0), ("t3", "ganado", 1.5)]
    assert len(avisos) == 1 and "cerradas sin resultado" in avisos[0]


def test_parley_no_cierra_el_boleto_sin_resultado_mientras_otra_pata_siga_abierta():
    assert liq.liquidar_ticket([("void", 1.5), (None, 1.5)], sin_resultado=True) is None


def test_parley_usa_marcador_y_box(monkeypatch, tmp_path):
    ten = dict(status="final", home_score=12, away_score=4, tour="ATP")
    guardadas, _, _ = _parley(monkeypatch, tmp_path, [_pata(0.2)], [], marcador=lambda p, n: (ten, None))
    assert guardadas == [("p", "win", "propline_marcador")]
    box = dict(status="final", stats=[dict(player_name="Mikal Bridges", stat_type=s, stat_value=x)
                                      for s, x in (("minutes", 30), ("rebounds", 7))])
    prop = _pata(0.2, deporte="nba", mercado="player_rebounds", seleccion="over", linea=1.5, jugador="Mikal Bridges (NYK)")
    guardadas, _, _ = _parley(monkeypatch, tmp_path, [prop], [], marcador=lambda p, n: (None, box))
    assert guardadas == [("p", "win", "propline_box")]


def test_marcador_y_casas_en_desacuerdo_esperan_a_los_sets():
    ten = dict(status="final", home_score=12, away_score=4, tour="ATP")
    perdio = [dict(market="h2h", name="A", resolution="lost", bookmaker="b", point=None, period=None, team=None, player_id=None)]
    assert liq.resultado_pata(_pata(0.2), NOW, perdio, marcador=ten) is None


def test_escalera_cierra_con_el_marcador_sin_gastar_respaldo(tmp_path):
    inicio = NOW - timedelta(hours=3)
    ps.Collector(tmp_path, "CLAVE", clock=lambda: NOW, get=lambda *a: (200, {"X-Daily-Remaining": "4900"}, json.dumps(
        [dict(id="7", status="final", home_score=5, away_score=12, tour="ITF")]).encode())).capture("/v1/sports/tennis/scores")
    paso = dict(deporte="tenis", evento_id="7", evento_inicio=inicio, evento_local="A", evento_visitante="B",
                selection="away", book="b", market="h2h", line=None)
    def respaldo(*_a):
        raise AssertionError("no hace falta el respaldo")
    assert ext.resultado(paso, NOW, tmp_path, respaldo) == ("win", None, None, None)


@pytest.mark.parametrize("horas,ultimo_h,peticiones", [
    (3, None, 1), (3, 0.5, 0), (3, 1, 1),        # reciente: cada 45 min
    (20, 1, 0), (20, 7, 1),                      # pasadas 12 h: cada 6 h
    (24 * 5, None, 0)])                          # pasados 4 días: solo el archivo
def test_el_respaldo_de_tenis_no_gasta_el_cupo_en_patas_atascadas(monkeypatch, tmp_path, horas, ultimo_h, peticiones):
    pedidas = []
    r = tr.RespaldoTenis("k", raiz=tmp_path, eq_raiz=tmp_path / "no", clock=lambda: NOW,
                         call=lambda url, key: pedidas.append(url) or (200, b'{"events": []}'))
    monkeypatch.setattr(tr, "_fechas_objetivo", lambda *a: ["2026-12-26"])
    monkeypatch.setattr(r, "_cargar_archivo", lambda desde: None)
    monkeypatch.setattr(r, "usadas_hoy", lambda ahora: 0)
    if ultimo_h is not None:
        r._ultimas_fechas["2026-12-26"] = NOW - timedelta(hours=ultimo_h)
    assert r.resolver("A", "B", NOW - timedelta(hours=horas), "h2h", "home", now=NOW) is None
    assert len(pedidas) == peticiones
    r.close()
