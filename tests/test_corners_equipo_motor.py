"""Córners por equipo con cuota real desde 1,20: elección pura, lectura del archivo y guardado."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from qf.comercial import acceso_reglas
from qf.model import estadisticas_mercado as em
from qf.publish import alta_prob_ext as ae
from qf.publish import corners_equipo as ce

AHORA = datetime(2026, 12, 28, 9, tzinfo=timezone.utc)
LAM = (5.0, 4.2)


def _dos(linea, over, under, mercado="corners_home", casa="betmgm"):
    return {(mercado, "over", linea): {casa: over}, (mercado, "under", linea): {casa: under}}


def test_publica_la_menor_probabilidad_entre_modelo_y_mercado_con_su_cuota():
    p = _dos(6.5, 3.2, 1.30)
    e = ce.elegir(LAM, 0.0, p)
    modelo, mercado = em.prob("corners_home", LAM, "under", 6.5, 0.0), ce.prob_mercado(p, "corners_home", "under", 6.5)[0]
    assert (e.cand.market, e.cand.selection, e.cand.line, e.cuota, e.casa) == ("corners_home", "under", 6.5, 1.30, "betmgm")
    assert e.cand.prob == min(modelo, mercado) and e.fit["modelo"] == round(modelo, 6) and e.fit["mercado"] == round(mercado, 6)


def test_cuota_menor_de_1_20_un_solo_lado_o_sin_contexto_no_salen():
    assert ce.elegir(LAM, 0.0, _dos(6.5, 4.2, 1.19)) is None
    assert ce.elegir(LAM, 0.0, {("corners_home", "under", 6.5): {"betmgm": 1.30}}) is None
    assert ce.elegir(LAM, None, _dos(6.5, 3.2, 1.30)) is None          # línea validada solo con supremacía
    assert ce.elegir(LAM, 0.0, _dos(6.5, 3.2, 1.30), {"corners_home"}) is None
    assert ce.elegir(None, 0.0, _dos(6.5, 3.2, 1.30)) is None
    assert ce.elegir(LAM, 0.0, _dos(7.5, 3.2, 1.30)) is None           # línea que no pasó la prueba


def test_la_cuota_es_la_mediana_que_ofrece_una_casa_real():
    p = {("corners_home", "over", 6.5): {"a": 3.0, "b": 3.2, "c": 3.4, "d": 3.0},
         ("corners_home", "under", 6.5): {"a": 1.25, "b": 1.30, "c": 1.33, "d": 1.60}}
    e = ce.elegir(LAM, 0.0, p)
    assert (e.cuota, e.casa) == (1.30, "b")


def test_un_pronostico_por_partido_el_mas_probable():
    p = {**_dos(6.5, 3.2, 1.30), **_dos(5.5, 2.6, 1.42, "corners_away")}
    e = ce.elegir(LAM, 0.0, p)
    otros = [ce.elegir(LAM, 0.0, x) for x in (_dos(6.5, 3.2, 1.30), _dos(5.5, 2.6, 1.42, "corners_away"))]
    assert e.cand.prob == max(o.cand.prob for o in otros if o)


def test_el_minimo_que_se_muestra_es_el_del_motor():
    assert acceso_reglas.CORNERS_EQUIPO_MIN == ce.PROB_MIN
    assert acceso_reglas.RANGO_WHERE.count("%s") == 2


def _archivo(monkeypatch, inicio, evento_inicio=None, recibido=AHORA - timedelta(minutes=50)):
    from qf.ingest import odds_worker, propline_ingest
    lado = lambda o, u: [dict(name="Over", price=o, point=6.5), dict(name="Under", price=u, point=6.5)]
    evento = dict(id="7", sport_key="soccer_epl", home_team="Arsenal", away_team="Chelsea",
                  commence_time=(evento_inicio or inicio).isoformat(), bookmakers=[
                      dict(key="betmgm", markets=[dict(key="team_corners", period=None, team=None,
                           description="Total Corners - Arsenal", outcomes=lado(220, -333))])])
    monkeypatch.setattr(ce, "settings", type("S", (), dict(odds_provider="propline", propline_archive="x",
                                                          devig_method=ce.settings.devig_method))())
    monkeypatch.setattr(ce, "query", lambda *a, **k: [dict(league_id="gb.premier_league", odds_api_key="soccer_epl")])
    monkeypatch.setattr(propline_ingest, "newest", lambda *a, **k: ([evento], dict(received_at=recibido.isoformat())))
    monkeypatch.setattr(propline_ingest, "football_feed", lambda ev, r: ev)
    monkeypatch.setattr(odds_worker, "match_meta", lambda ids: {"m": dict(kickoff_utc=inicio, league_id="gb.premier_league")})
    monkeypatch.setattr(odds_worker, "match_events", lambda feed, meta, otras_fuentes=(): [(feed[0], "m")])
    return [dict(match_id="m", league_id="gb.premier_league", home_team_id=1, away_team_id=2)]


def test_lee_todas_las_casas_del_archivo_con_su_hora_de_recepcion(monkeypatch):
    partidos = _archivo(monkeypatch, AHORA + timedelta(hours=5))
    precios, recibido = ce.precios_archivo(partidos, AHORA)["m"]
    assert recibido == AHORA - timedelta(minutes=50)
    assert precios[("corners_home", "under", 6.5)]["betmgm"] == pytest.approx(1.30, abs=0.01)


def test_no_usa_cuotas_de_otro_horario_ni_recibidas_con_el_partido_empezado(monkeypatch):
    assert ce.precios_archivo(_archivo(monkeypatch, AHORA + timedelta(hours=5), AHORA + timedelta(hours=6)), AHORA) == {}
    assert ce.precios_archivo(_archivo(monkeypatch, AHORA - timedelta(hours=1)), AHORA) == {}


def test_se_guarda_en_la_ampliada_con_la_cuota_y_su_recepcion(monkeypatch):
    guardadas = []
    e = ce.elegir(LAM, 0.0, _dos(6.5, 3.2, 1.30))
    monkeypatch.setattr(ae.corners_equipo, "pronosticos", lambda *a: [(dict(match_id="m"), e, AHORA)])
    monkeypatch.setattr(ae, "_insertar", lambda fila: guardadas.append(fila) or 1)
    out = dict(elegidos=3, motivos=[], decisiones=[])
    ae._corners_equipo([], AHORA, None, set(), out, False)
    assert out["elegidos"] == 4 and out["corners_equipo"] == 1
    fila = guardadas[0]
    assert fila[:4] == ("m", "corners_home", "under", 6.5) and fila[6:10] == (1.30, "betmgm", "propline", AHORA)
    assert json.loads(fila[10])["motor"] == "corners_equipo"


def test_un_fallo_no_quita_los_demas_pronosticos(monkeypatch):
    def roto(*a):
        raise RuntimeError("archivo ilegible")
    monkeypatch.setattr(ae.corners_equipo, "pronosticos", roto)
    out = dict(elegidos=3, motivos=[], decisiones=[])
    ae._corners_equipo([], AHORA, None, set(), out, False)
    assert out["elegidos"] == 3 and "archivo ilegible" in out["motivos"][0]
