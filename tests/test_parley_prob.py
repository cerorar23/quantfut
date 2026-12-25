"""Parley por probabilidad mínima: la estrategia publicada desde la auditoría del 24-dic-2026."""
import math
from datetime import datetime, timezone
from pathlib import Path
import re

from qf.publish import parley_prob as pp
from qf.publish import parley_v2 as v2
from qf.publish.alta_prob import Candidato
from qf.publish.parley_ext import OpcionExterna

T = datetime(2026, 11, 19, 9, 0, tzinfo=timezone.utc)


def op(ev, p, precio, mercado="h2h", sel="home", deporte="futbol", linea=None):
    return OpcionExterna(match_id=f"{deporte}:{ev}", cand=Candidato(mercado, sel, linea, p), price=precio, book="b",
                         odds_source="t", odds_as_of=T, deporte=deporte, evento=(str(ev), deporte, T, "L", "V"))


def test_filtro_de_patas_por_probabilidad_cuota_y_mercado():
    assert pp.elegible(op(1, .80, 1.22))
    assert pp.elegible(op(1, .60, 1.60)) and not pp.elegible(op(1, .59, 1.62))   # P_PATA
    assert not pp.elegible(op(1, .95, 1.05))                            # cuota que no aporta
    assert not pp.elegible(op(1, .80, 1.22, mercado="btts", sel="yes"))  # sobrepromete 10 pp
    assert not pp.elegible(op(1, .80, 1.22, mercado="corners"))
    assert not pp.elegible(op(1, .80, 1.22, mercado="player_assists", deporte="nba"))
    assert not pp.elegible(op(1, .80, 1.22, mercado="player_rebounds", deporte="nba"))   # a las 03:35 no hay alineación
    assert pp.elegible(op(1, .80, 1.22, mercado="totals", sel="over", linea=210.5, deporte="nba"))
    assert not pp.elegible(op(1, .73, 1.30, deporte="tenis"))            # ganador de tenis: solo favoritos claros
    assert pp.elegible(op(1, .78, 1.25, deporte="tenis"))


def test_cuatro_niveles_sin_repetir_eventos_y_maxima_probabilidad():
    ops = [op(i, p, c) for i, (p, c) in enumerate(
        [(.90, 1.20), (.88, 1.22), (.86, 1.25), (.84, 1.28), (.82, 1.30), (.80, 1.33), (.79, 1.35),
         (.78, 1.38), (.77, 1.40), (.76, 1.42), (.75, 1.45), (.74, 1.47), (.73, 1.48), (.72, 1.49)])]
    plan = pp.a_plan(ops)
    assert [t.target for t in plan.tickets] == [n.cuota_min for n in pp.NIVELES]
    usados = [o.match_id for t in plan.tickets for o in t.legs]
    assert len(usados) == len(set(usados))
    for t, n in zip(plan.tickets, pp.NIVELES):
        assert pp.MIN_PATAS <= len(t.legs) <= n.patas_max and t.quote >= n.cuota_min and t.p_prudente >= n.p_min
        assert t.estrategia == pp.ESTRATEGIA and t.version == pp.VERSION and t.estado == "solo_referencia"
    seguro = plan.tickets[0]
    # El más probable necesita cuota ≥ 1,40 con 2 patas: la mejor pareja que llega, no las dos más probables (1,20 × 1,22 < 1,40).
    assert math.prod(o.price for o in seguro.legs) >= 1.40
    mejor = max((a.cand.prob * b.cand.prob, a, b) for a in ops for b in ops
                if a.match_id < b.match_id and a.price * b.price >= 1.40)[0]
    assert abs(seguro.p_prudente - mejor) < 1e-9


def test_se_abstiene_si_no_llega_a_la_probabilidad_minima_o_faltan_eventos():
    plan = pp.a_plan([op(1, .75, 1.20), op(2, .74, 1.20)])
    assert [t.target for t in plan.tickets] == []      # .75 × .74 = .555 < .60, 1,44 < 1,80 y no hay más eventos
    motivos = {a.target: a.motivo for a in plan.abstenciones}
    assert set(motivos) == {1.40, 1.80, 2.40, 3.10} and "p ≥ 0.60" in motivos[1.40]


def test_una_pata_por_evento_aunque_el_evento_tenga_varias():
    ops = [op(1, .90, 1.20), op(1, .85, 1.30, mercado="totals", sel="over", linea=1.5), op(2, .88, 1.25)]
    t = pp.a_plan(ops).tickets[0]
    assert len({o.match_id for o in t.legs}) == 2


def test_resumen_del_ticket_lleva_la_estrategia_y_el_estado_de_quien_sella():
    t = pp.a_plan([op(i, .85, 1.25) for i in range(3)]).tickets[0]
    r = v2.resumen(t)
    assert r["estrategia"] == "parley_probabilidad" and r["version"] == "v3.0" and r["n_patas"] == 2
    assert t.estado == "solo_referencia"
    assert {x.estado for x in pp.a_plan([op(i, .85, 1.25) for i in range(9)], estado="publicado").tickets} == {"publicado"}


def test_con_la_misma_cuota_prefiere_menos_patas_y_no_las_mas_probables_sueltas():
    """Cada pata paga su margen: dos de 1,55 aciertan más que cuatro de 1,25 para llegar a 2,40."""
    ops = [op(i, .625, 1.55) for i in range(2)] + [op(10 + i, .77, 1.245) for i in range(4)]
    boleto = pp._buscar({o.match_id: [o] for o in ops}, pp.NIVELES[2])
    assert len(boleto.legs) == 2 and boleto.p > .77 ** 4


def test_el_nivel_de_cuota_alta_se_llena_el_ultimo_y_no_quita_partidos_a_los_demas():
    # 2 + 3 + 4 patas de 1,26 llenan los tres primeros niveles (9 partidos); el de 3,10 necesita otras 5.
    todos, justos = (pp.a_plan([op(i, .79, 1.26) for i in range(n)]) for n in (14, 13))
    assert [(t.target, len(t.legs)) for t in todos.tickets] == [(1.40, 2), (1.80, 3), (2.40, 4), (3.10, 5)]
    assert todos.tickets[-1].p_prudente >= .25
    assert [(t.target, len(t.legs)) for t in justos.tickets] == [(1.40, 2), (1.80, 3), (2.40, 4)]
    assert [a.target for a in justos.abstenciones] == [3.10]


def test_ningun_boleto_se_sale_del_rango_de_cuota_que_ensena_la_web():
    """25-dic-2026: con solo 3 partidos la única combinación pagaba 3,80, fuera del rango enseñado."""
    plan = pp.a_plan([op(i, .632, 1.56) for i in range(3)])      # dos: 2,43; las tres: 3,80 con p = .252
    assert [t.target for t in plan.tickets] == [2.40]
    assert pp._buscar({str(i): [op(i, .632, 1.56)] for i in range(3)}, pp.NIVELES[3]) is None
    for n in range(2, 12):
        for t, nivel in ((t, next(x for x in pp.NIVELES if x.cuota_min == t.target))
                         for t in pp.a_plan([op(i, .62 + .02 * i, 1.58 - .035 * i) for i in range(n)]).tickets):
            assert nivel.cuota_min <= t.quote <= nivel.cuota_max


def test_podar_deja_la_pata_de_menos_margen_de_cada_tramo():
    a, b = op(1, .82, 1.18), op(1, .80, 1.24, mercado="double_chance", sel="1X")       # mismo tramo: 0,968 y 0,992
    c = op(1, .64, 1.52, mercado="totals", sel="over", linea=2.5)
    assert pp._podar([a, b, c]) == [b, c]


def test_la_probabilidad_es_la_del_consenso_igual_para_todas_las_categorias():
    assert pp.p_pata(op(1, .71, 1.4)) == .71


def test_el_check_de_ambito_admite_todos_los_ambitos_que_sella_el_codigo():
    """El CHECK de db/098 no admitía `nba_dia` y las pruebas (con la base simulada) no lo vieron: 37 fallos en producción."""
    db = Path(__file__).resolve().parents[1] / "db"
    ultimo = None
    for f in sorted(db.glob("*.sql")):
        for m in re.finditer(r"parley_v2_lotes_ambito_check\s+CHECK\s*\(\s*ambito IN \(([^)]*)\)", f.read_text(encoding="utf-8")):
            ultimo = set(re.findall(r"'([a-z_]+)'", m.group(1)))
    ultimo = ultimo or {"diario", "partido"}
    src = Path(pp.__file__).resolve().parent
    usados = set()
    for f in ("parley_v2_datos.py", "parley_nba_revisor.py", "parley_nba_datos.py"):
        usados |= set(re.findall(r'ambito(?::\s*str)?\s*=\s*"([a-z_]+)"', (src / f).read_text(encoding="utf-8")))
        usados |= set(re.findall(r'"(sombra[a-z_]*)"\)', (src / f).read_text(encoding="utf-8")))
    assert {"diario", "partido", "nba_dia", "sombra", "sombra_nba"} <= usados
    assert usados <= ultimo
