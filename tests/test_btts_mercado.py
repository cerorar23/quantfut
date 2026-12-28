import pandas as pd

from qf.eval import btts_mercado as bm


def _raw(filas):
    return pd.DataFrame([dict(match_id=m, league_id="es.laliga", kickoff_utc="2026-11-01T20:00Z",
                              sel="2026-11-01T09:00Z", home_goals=hg, away_goals=ag,
                              bookmaker=b, selection=s, price=p, captured_at="2026-11-01T08:00Z")
                         for m, hg, ag, b, s, p in filas])


def test_usa_pinnacle_y_liquida_ambos_marcan():
    raw = _raw([("a", 1, 1, "pinnacle", "yes", 1.45), ("a", 1, 1, "pinnacle", "no", 2.80),
                ("b", 2, 0, "pinnacle", "yes", 1.50), ("b", 2, 0, "pinnacle", "no", 2.60)])
    f = bm.candidatos(raw)
    assert set(f["mercado"]) == {"btts yes"}
    assert f.set_index("match_id")["won"].to_dict() == {"a": True, "b": False}
    assert (f["prob"] > 0.62).all() and (f["prob"] < 0.7).all()


def test_sin_los_dos_lados_no_hay_candidato():
    raw = _raw([("a", 1, 1, "pinnacle", "yes", 1.45)])
    assert bm.candidatos(raw).empty


def test_anclaje_reproduce_el_mercado_con_las_dos_formas():
    import numpy as np
    from qf.eval import btts_estructura as be
    obj = np.array([[0.45, 0.27, 0.28, 0.52], [0.70, 0.18, 0.12, 0.60]])
    for modelo, t in (("dc", (-0.06,)), ("wb", (1.08, 0.4))):
        lam, mu, err = be.anclar(modelo, t, obj)
        assert (err < 0.02).all() and (lam > mu).all()
