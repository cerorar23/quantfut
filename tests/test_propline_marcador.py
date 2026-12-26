"""Cierre de tenis y NBA con el marcador y el box score archivados (ingest/propline_marcador.py)."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from qf.ingest import propline_marcador as pm
from qf.ingest import propline_shared as ps

INICIO = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)


def ev(h, a, status="final", tour="ATP"):
    return dict(id="7", status=status, home_score=h, away_score=a, tour=tour)


@pytest.mark.parametrize("h,a,esperado", [
    (12, 4, "win"), (4, 12, "loss"), (13, 11, "win"), (19, 11, "win"), (12, 8, "win"),
    (12, 9, None), (8, 12, "loss"),        # 12-9 no puede salir de dos sets normales
    (14, 12, None), (12, 14, None),        # tres sets: el que gana menos juegos puede ganar el partido
    (10, 3, None), (13, 13, None)])
def test_ganador_de_tenis_solo_si_no_hay_duda(h, a, esperado):
    assert pm.calificar(ev(h, a), "tenis", "h2h", "home") == esperado


@pytest.mark.parametrize("estado", ["retired", "expired", "upcoming", "in_progress", None])
def test_sin_final_no_se_adivina(estado):
    assert pm.calificar(ev(13, 5, estado), "tenis", "h2h", "home") is None
    assert pm.calificar(None, "tenis", "h2h", "home") is None
    assert pm.calificar(ev(None, 5), "nba", "h2h", "home") is None


def test_juegos_de_tenis_solo_en_circuitos_sin_supertiebreak():
    assert pm.calificar(ev(12, 9), "tenis", "total_games", "over", 20.5) == "win"
    assert pm.calificar(ev(12, 9), "tenis", "handicap_games", "away", 2.5) == "loss"
    assert pm.calificar(ev(12, 9), "tenis", "handicap_games", "away", 3) == "push"
    assert pm.calificar(ev(12, 9, tour="ITF"), "tenis", "total_games", "over", 20.5) is None


def test_partido_de_nba():
    m = ev(112, 109, tour=None)
    assert pm.calificar(m, "nba", "h2h", "home") == "win"
    assert pm.calificar(m, "nba", "spreads", "home", -3.5) == "loss"
    assert pm.calificar(m, "nba", "spreads", "away", 3) == "push"
    assert pm.calificar(m, "nba", "totals", "under", 221.5) == "win"
    assert pm.calificar(m, "nba", "totals", "under", None) is None


def _box(*filas, status="final"):
    return dict(status=status, stats=[dict(player_name=n, player_id=i, team_abbr=t, stat_type=s, stat_value=v)
                                      for n, i, t, s, v in filas])


def test_props_de_nba_por_id_o_nombre_unico():
    box = _box(("Trey Murphy III", 5, "NOP", "points", 30), ("Trey Murphy III", 5, "NOP", "minutes", 36),
               ("Mikal Bridges", None, "NYK", "rebounds", 7), ("Mikal Bridges", None, "NYK", "minutes", 40))
    assert pm.calificar_prop(box, "player_points", "over", 14.5, "5", None) == "win"
    assert pm.calificar_prop(box, "player_points", "under", 14.5, None, "Trey Murphy (NOP)") == "loss"
    assert pm.calificar_prop(box, "player_rebounds", "over", 1.5, "99", "Mikal Bridges (NYK)") == "win"
    assert pm.calificar_prop(box, "player_rebounds", "over", 7, "99", "Mikal Bridges") == "push"
    assert pm.calificar_prop(box, "player_points", "over", 1.5, None, "Otro Jugador") is None
    assert pm.calificar_prop(dict(box, status="in_progress"), "player_points", "over", 14.5, "5") is None


def test_quien_no_jugo_o_es_ambiguo_no_se_califica():
    box = _box(("Jalen Williams", 1, "OKC", "points", 0), ("Jalen Williams", 1, "OKC", "minutes", 0),
               ("Jalen Smith", 2, "CHI", "points", 9), ("Jalen Smith", 2, "CHI", "minutes", 20),
               ("Jalen Smith", 3, "OKC", "points", 1), ("Jalen Smith", 3, "OKC", "minutes", 2))
    assert pm.calificar_prop(box, "player_points", "under", 9.5, "1") is None
    assert pm.calificar_prop(box, "player_points", "under", 9.5, None, "Jalen Smith") is None


def test_un_partido_viejo_lee_el_recibo_de_entonces(tmp_path):
    def captura(cuando, eventos):
        ps.Collector(tmp_path, "CLAVE", get=lambda *a: (200, {"X-Daily-Remaining": "4900"}, json.dumps(eventos).encode()),
                     clock=lambda: cuando).capture("/v1/sports/tennis/scores")
    captura(INICIO + timedelta(hours=50), [ev(12, 4)])
    captura(INICIO + timedelta(days=9), [])
    assert pm.evento(tmp_path, "tenis", "7", INICIO, INICIO + timedelta(days=9))["home_score"] == 12
    assert pm.evento(tmp_path, "tenis", "8", INICIO, INICIO + timedelta(days=9)) is None
