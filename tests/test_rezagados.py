"""Partidos que la pasada de resultados ya no mira (ingest/rezagados.py)."""
from datetime import datetime, timedelta, timezone

import pytest

from qf.ingest import rezagados as rz
from qf.normalize import slugify

NOW = datetime(2026, 12, 26, 20, 0, tzinfo=timezone.utc)
KO = NOW - timedelta(days=8)
P = dict(match_id="m1", league_id="ar.primera", kickoff_utc=KO, home_team_id=1, away_team_id=2, propline_id="10")
EQUIPOS = {i: {slugify(n)} for i, n in enumerate(("River Plate", "Belgrano", "Boca Juniors", "Lanus", "Cordoba"), 1)}
TORNEOS = {155: "ar.primera"}


def evento(local="River Plate", visita="Belgrano", tipo="finished", desc="Ended", hg=2, ag=1, torneo=155, ko=KO, **extra):
    return dict(id=hash((local, visita, tipo)), startTimestamp=int(ko.timestamp()), status=dict(type=tipo, description=desc),
                tournament=dict(uniqueTournament=dict(id=torneo)), homeTeam=dict(name=local), awayTeam=dict(name=visita),
                homeScore=dict(current=hg, **extra), awayScore=dict(current=ag, **extra))


def v(calendario, estado=None, p=P):
    return rz.veredicto(p, calendario, estado, EQUIPOS, TORNEOS)


def test_jugado_se_cierra_con_los_goles_de_los_90_minutos():
    assert v([evento()]) == ("finished", (2, 1))
    assert v([evento(hg=5, ag=4, normaltime=1)]) == ("finished", (1, 1))


def test_no_esta_en_el_calendario_mundial_es_no_jugado():
    otro = evento("Boca Juniors", "Lanus")
    assert v([otro]) == ("postponed", None)
    assert v([evento(torneo=999)]) == ("postponed", None)          # mismo cruce en otra competición
    assert v([otro], "final") is None                                # PropLine dice que se jugó: contradicción


def test_un_nombre_que_no_se_reconoce_impide_afirmar_que_no_se_jugo():
    assert v([evento(visita="Kobenhavn")]) is None and v([evento("Sporting X", "Kobenhavn")]) is None
    assert v([evento(visita="Lanus"), evento("Boca Juniors", "Belgrano")]) == ("postponed", None)   # jugaron con otros
    assert v([evento("Belgrano", "River Plate")]) is None                                            # cruce al revés


def test_el_equipo_es_el_mas_parecido_de_la_liga_no_cualquiera_que_se_parezca():
    """26-dic: Kasimpasa–Alanyaspor (2-1) se tomaba por el cruce inexistente Kasimpasa–Antalyaspor."""
    equipos = {i: {slugify(n)} for i, n in enumerate(("Kasimpasa", "Antalyaspor", "Alanyaspor", "Konyaspor"), 1)}
    cal = [evento("Kasimpasa", "Alanyaspor")]
    p = lambda visita: dict(P, away_team_id=visita)
    assert rz.veredicto(p(2), cal, "expired", equipos, TORNEOS) == ("postponed", None)
    assert rz.veredicto(p(3), cal, "expired", equipos, TORNEOS) == ("finished", (2, 1))


def test_aplazado_abandonado_y_sin_terminar():
    assert v([evento(tipo="postponed", desc="Postponed")]) == ("postponed", None)
    assert v([evento(desc="Abandoned")]) == ("postponed", None)
    assert v([evento(tipo="inprogress", desc="2nd half")]) is None


def test_sin_calendario_no_se_cierra_aunque_propline_lo_de_por_expirado():
    assert v(None, "expired") is None and v(None) is None


def test_exige_el_calendario_del_dia_de_nueva_york_y_lo_pide_con_tope(monkeypatch):
    monkeypatch.setattr(rz.pp, "_ligas", lambda: [dict(league_id="ar.primera", sport="soccer_argentina_primera")])
    monkeypatch.setattr(rz, "query", lambda q, p=(): [dict(P)])
    monkeypatch.setattr(rz, "plantel", lambda liga, now: EQUIPOS)
    monkeypatch.setattr(rz.pm, "leer", lambda *a: {"status": "upcoming"})
    monkeypatch.setattr(rz, "cerrar", lambda p, veredicto: 1)
    archivado, pedidos = {KO.date() + timedelta(days=1): []}, []
    monkeypatch.setattr(rz, "leer_calendario", lambda dia, tras: archivado.get(dia))
    monkeypatch.setattr(rz, "pedir_calendario", lambda dia: pedidos.append(dia) or archivado.update(
        {dia: [evento("Boca Juniors", "Lanus")]}) or 80)
    assert rz.cerrar_no_jugados(NOW) == {"jugados": 0, "no_jugados": 0, "sin_pruebas": 1} and pedidos == []
    assert rz.cerrar_no_jugados(NOW, pedir=2) == {"jugados": 0, "no_jugados": 1, "sin_pruebas": 0}
    assert pedidos == [KO.date()]


def test_solo_pide_calendarios_una_vez_al_dia(monkeypatch):
    from dataclasses import replace
    topes = []
    monkeypatch.setattr(rz, "settings", replace(rz.settings, sportsapipro_key="k"))
    monkeypatch.setattr(rz, "completar_corners", lambda now: 0)
    monkeypatch.setattr(rz, "cerrar_no_jugados", lambda now, pedir: topes.append(pedir) or dict(jugados=0, no_jugados=0))
    for h, m in ((3, 44), (4, 14), (4, 44)):
        rz.correr(NOW.replace(hour=h, minute=m))
    assert topes == [0, 2, 0]


@pytest.mark.parametrize("invertido,esperado", [(False, (7, 3, "m1")), (True, (3, 7, "m1"))])
def test_corners_tardios_van_con_su_equipo(monkeypatch, invertido, esperado):
    hechos = []
    monkeypatch.setattr(rz.pp, "_ligas", lambda: [dict(league_id="ar.primera", sport="s")])
    monkeypatch.setattr(rz, "query", lambda q, p=(): [dict(P)])
    monkeypatch.setattr(rz.pp, "_corners", lambda *a: (7, 3))
    monkeypatch.setattr(rz.pp, "read_stats", lambda *a: ({}, {}))
    monkeypatch.setattr(rz.pp, "al_reves", lambda *a: invertido)
    monkeypatch.setattr(rz, "execute", lambda q, p: hechos.append(p) or 1)
    assert rz.completar_corners(NOW) == 1 and hechos == [esperado]
