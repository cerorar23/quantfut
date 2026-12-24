"""Capas de la 2.3: precio de PropLine al corte y corrección de partidos largos."""
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

from tenis import artefactos as art
from tenis import motor
from tenis.modelo import capa_juegos as cj
from tenis.modelo import capa_mercado as cm
from tenis.modelo import hiperparametros as hp
from tenis.simulador.formato import Formato
from tenis.simulador.mezcla import Incertidumbre, distribucion_mezclada
from tenis.simulador.salida import a_contrato

UTC = timezone.utc
DIR = Path(__file__).resolve().parents[1] / "artefactos"
A23, INFORME = DIR / "tenis-2.3-capas.json", DIR / "informes" / "tenis-2.3-capas.json"
MERCADO, JUEGOS = cm.CapaMercado(1.1, 3, 5000, 2019, 2024), cj.CapaJuegos(0.18, 5000, 2019, 2024)
INC = Incertidumbre(0.05, 0.3, ((0.02, -0.02), (-0.02, 0.02)))


# ------------------------------------------------------------------------------------------------------------ mercado
def test_consenso_mediana_sin_margen_y_sin_bolsas():
    justa = {f"casa{i}": (1 / (p * 1.05), 1 / ((1 - p) * 1.05)) for i, p in enumerate((0.60, 0.62, 0.70))}
    p, n = cm.consenso(justa | {"kalshi": (10.0, 1.05), "betfair_ex": (10.0, 1.05),
                                "absurda": (1.10, 1.10), "arbitraje": (2.2, 2.2)})      # margen de 82 % y margen negativo
    assert n == 3 and p == pytest.approx(0.62)
    assert cm.consenso({"kalshi": (1.9, 1.9)}) is None and cm.consenso({}) is None


def test_mercado_simetrico_y_pendiente():
    for p in (0.03, 0.4, 0.5, 0.88):
        assert cm.aplicar(p, MERCADO) + cm.aplicar(1 - p, MERCADO) == pytest.approx(1.0)
    assert cm.aplicar(0.8, MERCADO) > 0.8 and cm.aplicar(0.5, MERCADO) == pytest.approx(0.5)
    for malo in (0.0, 1.0, float("nan")):
        with pytest.raises(ValueError):
            cm.aplicar(malo, MERCADO)
    with pytest.raises(ValueError):
        cm.CapaMercado(3.0, 3, 1, 2019, 2024)


def test_respaldo_a_pi_propio_con_motivo():
    cfg = {"capa_mercado": MERCADO.como_dict()}
    assert motor.aplicar_capa_mercado(0.6, {"p": 0.7, "casas": 9}, {}) == (0.6, {})
    assert motor.aplicar_capa_mercado(0.6, None, cfg) == (0.6, {"mercado_usado": False, "mercado_motivo": "sin_precio"})
    assert motor.aplicar_capa_mercado(0.6, {"p": 0.7, "casas": 2}, cfg)[1]["mercado_motivo"] == "pocas_casas"
    pi, traza = motor.aplicar_capa_mercado(0.6, {"p": 0.7, "casas": 3}, cfg)
    assert pi == pytest.approx(cm.aplicar(0.7, MERCADO)) and traza["mercado_usado"] is True


# ------------------------------------------------------------------------------------------------------ partidos largos
@pytest.mark.parametrize("pa,pb", [(0.64, 0.62), (0.70, 0.58), (0.55, 0.66)])
def test_inclinar_sube_juegos_y_sets_sin_mover_al_ganador(pa, pb):
    d = distribucion_mezclada(pa, pb, Formato(3, "tiebreak_7"), INC)
    e = cj.inclinar(d, JUEGOS)
    assert e.gana_a == pytest.approx(d.gana_a, abs=1e-12) and e.masa_total == pytest.approx(d.masa_total, abs=1e-12)
    assert e.media_juegos > d.media_juegos and e.sets_mas_de(2.5) > d.sets_mas_de(2.5) and (e.prob >= 0).all()
    a_contrato(e, (2.5,), (20.5, 21.5, 22.5), (-1.5, 1.5))              # el contrato recalcula cada mercado desde la conjunta
    np.testing.assert_allclose(cj.inclinar(d, cj.CapaJuegos(0.0, 1, 2019, 2024)).prob, d.prob, atol=1e-15)


def test_inclinar_es_simetrica_al_cambiar_los_lados():
    f = Formato(3, "tiebreak_7")
    a = cj.inclinar(distribucion_mezclada(0.67, 0.61, f, INC), JUEGOS)
    b = cj.inclinar(distribucion_mezclada(0.61, 0.67, f, INC), JUEGOS)
    assert a.gana_a == pytest.approx(1 - b.gana_a, abs=1e-9) and a.juegos_mas_de(21.5) == pytest.approx(b.juegos_mas_de(21.5), abs=1e-9)
    assert a.handicap_sets(-1.5) == pytest.approx(1 - b.handicap_sets(1.5), abs=1e-9)


def test_otros_formatos_no_se_tocan():
    d = distribucion_mezclada(0.64, 0.62, Formato(3, "tiebreak_10"), INC)
    assert cj.inclinar(d, JUEGOS) is d and not cj.aplicable(Formato(5, "tiebreak_7"))
    with pytest.raises(ValueError):
        cj.CapaJuegos(math.inf, 1, 2019, 2024)


# ---------------------------------------------------------------------------------------------------------- artefacto
def _informe_wf(tmp_path, contenido):
    g = {"G_linea_base": {"pasa": True}, "G_cordura": {"pasa": True}, "G_calibracion": {"pasa": True}, "G_capa_edad": {"capa_activa": True}}
    circ = {"compuertas": g, "n_evaluados": 100, "no_fuga": {"violaciones": 0}, "calibracion": {"pi_lado1": {"pendiente": 0.9}}}
    ruta = tmp_path / "wf.json"
    ruta.write_text(json.dumps({"sha256_hiperparametros": hp.huella(art._base_sin_capa(contenido)), "eval_rango": [2019, 2024],
                                "sha256_predicciones_total": "0" * 64, "circuitos": {c: circ for c in contenido["circuitos"]}}), encoding="utf-8")
    return ruta


def test_artefacto_2_3_parte_del_2_2_y_exige_su_informe(tmp_path):
    c23, c22 = hp.leer(A23), hp.leer(DIR / "tenis-2.2-capa-edad.json")
    assert art._sin_capas_23(c23) == c22                                  # solo se añaden las dos capas
    wf = _informe_wf(tmp_path, c23)
    plan = art.validar(A23, wf, 3, INFORME)
    assert plan["version_modelo"] == f"tenis-2.3+{plan['sha256'][:12]}"
    assert all(set(plan["capas_2_3"][c]) == {"capa_mercado", "capa_juegos"} for c in ("atp", "wta"))
    assert plan["informe_compuertas"]["capas_2_3"]["wta"]["capa_juegos"]["compuerta"]["hi"] < 0
    with pytest.raises(ValueError, match="informe-capas"):
        art.validar(A23, wf, 3)
    malo = json.loads(INFORME.read_text(encoding="utf-8"))
    malo["circuitos"]["wta"]["G_capa_juegos"] |= {"hi": 0.001, "pasa": True}      # la marca «pasa» no basta
    (tmp_path / "malo.json").write_text(json.dumps(malo), encoding="utf-8")
    with pytest.raises(ValueError, match="G_capa_juegos"):
        art.validar(A23, wf, 3, tmp_path / "malo.json")
    (tmp_path / "ajeno.json").write_text(json.dumps(malo | {"sha256_base": "0" * 64}), encoding="utf-8")
    with pytest.raises(ValueError, match="no corresponde"):
        art.validar(A23, wf, 3, tmp_path / "ajeno.json")


# --------------------------------------------------------------------------------------------------------- base de datos
psycopg = pytest.importorskip("psycopg")
from db_util import cargar_minimo, insertar, nuevo_recibo, ts  # noqa: E402
from inferencia_util import params_prueba, partido_futuro, ranking  # noqa: E402


def _precio(db, partido, casas, recibido, evento="77", p=0.8):
    r = nuevo_recibo(db, "propline", recibido)
    for casa in casas:
        for lado, q in (("1", p), ("2", 1 - p)):
            db.execute("INSERT INTO precio_mercado (recibo_id, evento_fuente, partido_id, casa, mercado, periodo, lado, cuota_decimal, "
                       "clase_cierre, fuente, recibido_en) VALUES (%s, %s, %s, %s, 'ganador', 'completo', %s, %s, 'c', 'propline', %s)",
                       (r, evento, partido, casa, lado, round(1 / (q * 1.05), 3), ts(recibido)))


def test_precio_al_corte_es_punto_en_el_tiempo(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        a, b, _, _ = m["jugadores"]
        p = partido_futuro(db, m, a, b, "SF")
        corte = datetime(2026, 11, 18, 12, tzinfo=UTC)
        assert cm.precio_al_corte(db, p, corte) is None
        _precio(db, p, "abc", "2026-11-18T08:07:00Z", p=0.3)              # más de 3 h antes del corte: caducado
        assert cm.precio_al_corte(db, p, corte) is None
        _precio(db, p, "abc", "2026-11-18T10:07:00Z", p=0.6)
        _precio(db, p, "abcd", "2026-11-18T11:07:00Z", p=0.7)
        _precio(db, p, "abcde", "2026-11-18T12:07:00Z", p=0.9)            # recibido DESPUÉS del corte: no existe
        x = cm.precio_al_corte(db, p, corte)
        assert x["p"] == pytest.approx(0.7, abs=1e-3) and x["casas"] == 4 and x["recibido_en"] == ts("2026-11-18T11:07:00Z")
        _precio(db, p, "abc", "2026-11-18T11:30:00Z", evento="78")
        _precio(db, p, "abc", "2026-11-18T11:30:00Z", evento="79")        # pareja repetida en la misma captura: sin mercado
        assert cm.precio_al_corte(db, p, corte) is None


def test_motor_usa_el_precio_conserva_pi_propio_y_sella(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        a, b, _, _ = m["jugadores"]
        ranking(db, b, 80)
        r = m["recibo"]                                                   # torneo normal: el del mundo mínimo es un Grand Slam (tie-break a 10)
        t = insertar(db, "INSERT INTO torneo (circuito, clave, nombre, categoria, fuente, recibo_id, recibido_en) VALUES "
                         "('atp', 'x250', 'Ciudad Prueba', '250', 'sofascore', %s, %s) RETURNING torneo_id", (r, ts("2026-01-05")))
        m["edicion"] = insertar(db, "INSERT INTO edicion (torneo_id, temporada, lunes_semana, superficie, indoor, fuente, recibo_id, "
                                    "recibido_en) VALUES (%s, 2026, '2026-03-02', 'clay', false, 'sofascore', %s, %s) RETURNING edicion_id",
                                (t, r, ts("2026-01-05")))
        pid = partido_futuro(db, m, a, b, "SF")
        partido = next(x for x in motor.buscar_partidos_pendientes(db, "vx") if x["partido_id"] == pid)
        corte = datetime.now(UTC) - timedelta(hours=1)
        kw = dict(db=db, partido=partido, version_modelo="vx", version_datos="d", forzar_corte=corte)
        capas = params_prueba()
        capas["circuitos"]["atp"] |= {"capa_mercado": MERCADO.como_dict(), "capa_juegos": JUEGOS.como_dict()}
        base = motor.simular_y_sellar_partido(parametros=params_prueba(), dry_run=True, **kw)
        solo = motor.simular_y_sellar_partido(parametros=capas, dry_run=True, **kw)       # sin precio: mismo ganador, más juegos
        mb, ms = base["distribucion"]["mercados"], solo["distribucion"]["mercados"]
        assert solo["entradas"]["mercado_motivo"] == "sin_precio" and solo["entradas"]["fuente_pi"] == "filtro_psi_congelado"
        assert solo["entradas"]["formato"] == "mejor_de_3_tiebreak_7" and solo["entradas"]["capa_juegos"] is True
        assert ms["gana_a"] == pytest.approx(mb["gana_a"], abs=2e-3) and ms["juegos_mas_de"]["21.5"] > mb["juegos_mas_de"]["21.5"]
        _precio(db, pid, "abc", (corte - timedelta(minutes=30)).isoformat())
        con = motor.simular_y_sellar_partido(parametros=capas, dry_run=True, **kw)
        assert con["entradas"]["fuente_pi"] == "mercado_propline" and con["entradas"]["pi_modelo"] == base["entradas"]["pi_modelo"]
        assert con["distribucion"]["mercados"]["gana_a"] == pytest.approx(cm.aplicar(0.8, MERCADO), abs=3e-3)
        assert con["referencia_mercado"]["ganador"]["casas"] == 3
        # Artefacto sin las capas (vuelta atrás a la 2.2): el precio queda como referencia y no cambia nada
        assert motor.simular_y_sellar_partido(parametros=params_prueba(), dry_run=True, **kw)["distribucion"] == base["distribucion"]
        assert motor.simular_y_sellar_partido(parametros=capas, **kw)["estado"] == "sellado"
        ref, ent = db.execute("SELECT referencia_mercado, entradas FROM pronostico WHERE partido_id = %s", (pid,)).fetchone()
        assert ref["ganador"]["evento"] == "77" and ent["mercado_usado"] is True and ent["capa_juegos"] is True
