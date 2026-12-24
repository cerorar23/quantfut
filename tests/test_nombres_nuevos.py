"""Nombres nuevos de PropLine: se aprende lo inequívoco y lo demás se avisa con su partido."""
from datetime import datetime, timedelta, timezone

import pytest

from qf.ingest import propline_partidos as pp
from qf.ingest.nombres_nuevos import reconocer

NOW = datetime(2026, 12, 24, 5, 15, tzinfo=timezone.utc)
LIGA = dict(league_id="x.liga", sport="soccer_x", season_style="european", cross_league=False)
N = {1: {"Parma"}, 2: {"Lazio"}, 3: {"Milan", "AC Milan"}, 4: {"Inter", "Inter Milan"}, 5: {"Tromso", "Tromso IL"},
     6: {"Atlas"}, 7: {"Guadalajara Chivas", "Guadalajara"}, 8: {"Real Sociedad"}, 9: {"Rennes", "Stade Rennais"},
     10: {"Brest", "Stade Brestois"}, 11: {"Reims", "Stade de Reims"}, 12: {"Pachuca"}, 13: {"Queens Park Rangers", "QPR"},
     14: {"Angers"}, 15: {"Estudiantes", "Estudiantes LP"}, 16: {"Estudiantes Rio Cuarto"}, 17: {"Real Sociedad B"}}


@pytest.mark.parametrize("nombre,esperado", [
    ("Parma Calcio 1913", 1), ("Lazio Rome", 2), ("Tromsø", 5), ("Tromsoe IL", 5), ("Stade Rennes", 9), ("C.F. Pachuca", 12),
    ("QPR", 13), ("Real Sociedad B", 17), ("Real Sociedad San Sebastian", None),
    ("Atlas Guadalajara", None), ("Milan Futuro", None), ("Rangers de Talca", None), ("Parma U19", None), ("Real Sociedad II", None),
    ("Estudiantes de Caseros", None), ("Desconocido", None), ("", None), ("FC", None)])
def test_reconoce_solo_lo_inequivoco(nombre, esperado):
    assert reconocer(nombre, set(N), N) == esperado


def test_un_club_del_pais_que_no_juega_la_liga_no_vale():
    assert reconocer("Parma Calcio 1913", set(N) - {1}, N) is None


def ev(eid, home, away, dias=2):
    ko = NOW + timedelta(days=dias)
    return dict(id=eid, status="upcoming", home_team=home, away_team=away,
                commence_time=ko.isoformat().replace("+00:00", "Z"))


@pytest.fixture
def mundo(monkeypatch):
    alias = {n: t for t, ns in N.items() for n in ns}
    avisos, sql = [], []
    monkeypatch.setattr(pp, "_ligas", lambda: [dict(LIGA)])
    monkeypatch.setattr(pp, "exacto", lambda liga, n: alias.get(n))
    monkeypatch.setattr(pp, "equipo", lambda liga, n, registrar=True: alias.get(n))
    monkeypatch.setattr(pp, "_plantel", lambda liga, ko: (set(N), {t: set(ns) for t, ns in N.items()}))
    monkeypatch.setattr(pp, "register_alias", lambda n, s, t: alias.__setitem__(n, t))
    monkeypatch.setattr(pp, "query_one", lambda *a: None)
    monkeypatch.setattr(pp, "query", lambda q, p=(): [dict(team_id=t, canonical_name=min(N[t])) for t in N])
    monkeypatch.setattr(pp, "_partido", lambda *a: None)
    monkeypatch.setattr(pp, "_partido_por_pareja", lambda *a: None)
    monkeypatch.setattr(pp, "execute", lambda q, p=(): sql.append((" ".join(q.split()), p)) or 1)
    monkeypatch.setattr(pp, "record_health", lambda *a, **k: None)
    import qf.publish.telegram as tg
    monkeypatch.setattr(tg, "alert", avisos.append)

    def correr(eventos):
        monkeypatch.setattr(pp, "_scores", lambda s, now: (eventos, {"received_at": "x"}))
        return pp.calendario(NOW)
    return correr, alias, avisos


def test_el_partido_entra_y_se_avisa_de_lo_aprendido(mundo):
    correr, alias, avisos = mundo
    out = correr([ev("1", "Parma Calcio 1913", "Lazio Rome")])
    assert out["insertados"] == 1 and out["perdidos_por_nombre"] == []
    assert alias["Parma Calcio 1913"] == 1 and alias["Lazio Rome"] == 2
    assert len(avisos) == 1 and "«Parma Calcio 1913» = Parma" in avisos[0]


def test_con_duda_no_entra_y_el_aviso_dice_que_partido(mundo):
    correr, alias, avisos = mundo
    out = correr([ev("1", "Atlas Guadalajara", "Pachuca")])
    assert out["insertados"] == 0 and "Atlas Guadalajara" not in alias
    assert "12-26 05:15 UTC x.liga: Atlas Guadalajara - Pachuca (sin reconocer: Atlas Guadalajara)" in avisos[0]


def test_no_aprende_si_el_rival_es_desconocido(mundo):
    correr, alias, _ = mundo
    correr([ev("1", "Parma Calcio 1913", "Desconocido")])
    assert "Parma Calcio 1913" not in alias


def test_no_aprende_si_el_club_ya_juega_otro_partido_ese_dia(mundo):
    correr, alias, avisos = mundo
    out = correr([ev("1", "Parma", "Pachuca"), ev("2", "Parma Calcio 1913", "Lazio")])
    assert out["insertados"] == 1 and "Parma Calcio 1913" not in alias and "Parma Calcio 1913 - Lazio" in avisos[0]


def test_sin_novedades_no_avisa_y_lo_lejano_espera(mundo):
    correr, _, avisos = mundo
    correr([ev("1", "Parma", "Lazio"), ev("2", "Atlas Guadalajara", "Pachuca", dias=20)])
    assert avisos == []


def test_en_copas_no_se_aprende(mundo):
    _, alias, _ = mundo
    copa = dict(LIGA, cross_league=True)
    e = ev("1", "Parma Calcio 1913", "Lazio")
    assert pp.aprender_nombres(copa, e, [e], NOW, {}) == [] and "Parma Calcio 1913" not in alias
