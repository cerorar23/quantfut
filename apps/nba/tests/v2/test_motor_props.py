from dataclasses import replace
from datetime import datetime, timedelta, UTC
from pathlib import Path

import numpy as np
import pytest

from nba.v2 import alertas, motor, motor_jugadores, parametros, props, sellado
from nba.v2.carga import DatoNuevo, guardar_datos
from nba.v2.plantilla_pit import JugadorPlantilla, Plantilla
from test_plantilla_pit import con_jugadores


def con_horas(db):
    reloj = datetime.now(UTC)
    fecha_et = reloj.astimezone(motor.ET).date()
    ids, partidos, jugadores = con_jugadores(db, fecha_base=fecha_et - timedelta(days=25))
    inicio = {}
    for pid, fecha, a, _ in partidos:
        t = reloj + timedelta(minutes=30, days=(fecha-fecha_et).days)
        inicio[pid] = t
        guardar_datos(db, [DatoNuevo(partido_id=pid, entidad_id=ids[a], metrica="inicio_programado_utc", fase="pre", fuente="nba_oficial",
                                     recibido_en=datetime(2025, 12, 1, tzinfo=UTC), valor=t.timestamp())])
    db.commit()
    return ids, partidos, jugadores, inicio


def test_sella_equipo_y_props_en_una_cadena_verificable_e_idempotente(base_migrada):
    db = base_migrada
    _, partidos, jugadores, inicio = con_horas(db)
    pid = partidos[25][0]
    ahora = inicio[pid] - timedelta(minutes=30)
    r = motor.ejecutar(db, ahora)
    assert r["errores"] == [] and len(r["sellados"]) == 1 and r["props"][0]["partido"] == pid and r["props"][0]["jugadores"] >= 10
    n = db.execute("SELECT count(*) FROM nba.pronostico").fetchone()[0]
    assert n == 1 + r["props"][0]["pronosticos"] and sellado.verificar_cadena(db) == n
    mercados = {m for (m,) in db.execute("SELECT DISTINCT mercado FROM nba.pronostico WHERE entidad_id IS NOT NULL").fetchall()}
    assert mercados == {"jugador:puntos", "jugador:rebotes", "jugador:asistencias", "jugador:triples"}
    assert db.execute("SELECT count(DISTINCT objetivo_en) FROM nba.pronostico").fetchone()[0] == 1       # un solo corte para todo el partido
    b = motor.ejecutar(db, ahora + timedelta(minutes=10))
    assert b["sellados"] == [] and b["props"] == [] and db.execute("SELECT count(*) FROM nba.pronostico").fetchone()[0] == n


def test_si_fallan_los_props_el_equipo_queda_sellado_y_no_quedan_props_a_medias(base_migrada, monkeypatch):
    db = base_migrada
    _, partidos, _, inicio = con_horas(db)
    pid = partidos[25][0]
    ahora = inicio[pid] - timedelta(minutes=30)
    original = sellado.sellar
    llamadas = {"n": 0}

    def inestable(db_, p):
        llamadas["n"] += 1
        if p.entidad_id is not None and llamadas["n"] == 5:
            raise RuntimeError("fallo a mitad de los props")
        return original(db_, p)

    monkeypatch.setattr(sellado, "sellar", inestable)
    r = motor.ejecutar(db, ahora)
    assert len(r["errores"]) == 1 and len(r["sellados"]) == 1
    assert db.execute("SELECT count(*) FROM nba.pronostico").fetchone()[0] == 1                 # solo el equipo; ningún jugador a medias
    monkeypatch.setattr(sellado, "sellar", original)
    r2 = motor.ejecutar(db, ahora + timedelta(minutes=5))                                       # el siguiente cron completa los props
    assert r2["errores"] == [] and r2["sellados"] == [] and r2["props"][0]["jugadores"] >= 10
    assert sellado.verificar_cadena(db) == 1 + r2["props"][0]["pronosticos"]


def test_alertas_se_mandan_una_vez_al_dia_y_sin_canal_solo_se_devuelven(tmp_path):
    resumen = {"errores": [{"partido": 7, "error": "RuntimeError: x"}], "omitidos": [{"partido": 9, "razon": "historia_atrasada"}], "sin_hora": [1]}
    enviados = []
    estado = tmp_path / "estado.json"
    hoy = datetime(2026, 11, 3, 5, tzinfo=UTC)
    a = alertas.procesar(resumen, estado, "tok", "chat", enviar=lambda t, c, m: enviados.append((t, c, m)), ahora=hoy)
    assert len(a) == 2 and len(enviados) == 2 and enviados[0][:2] == ("tok", "chat") and "partido 7" in enviados[0][2]
    assert alertas.procesar(resumen, estado, "tok", "chat", enviar=lambda *x: enviados.append(x), ahora=hoy + timedelta(hours=2)) == [] and len(enviados) == 2
    assert len(alertas.procesar(resumen, estado, "tok", "chat", enviar=lambda *x: enviados.append(x), ahora=hoy + timedelta(days=1))) == 2    # al día siguiente
    solo = alertas.procesar(resumen, None, None, None, ahora=hoy)
    assert len(solo) == 2 and len(enviados) == 4                                               # sin canal: no envía
    assert alertas.procesar({"errores": [], "omitidos": [], "sin_hora": []}, estado, "t", "c", ahora=hoy) == []


def test_una_baja_sube_los_minutos_y_los_puntos_de_sus_companeros_y_no_los_del_rival():
    par = parametros.cargar_props()
    assert par.reparto is not None

    def lado(base, estado=None):
        return tuple(JugadorPlantilla(base + i, f"j{base + i}", estado if i == 0 else None, (float(m),) * 10, ((m / 2, m / 5, m / 8, m / 15),) * 10, 1.0)
                     for i, m in enumerate((36, 33, 31, 30, 28, 20, 18, 16, 14, 12)))

    def puntos(estado):
        items = motor_jugadores.pronosticar(Plantilla(1, None, {"local": lado(0, estado), "visitante": lado(100)}, "x"), par)
        return {x["jugador"]: x for x in items if x["mercado"] == "jugador:puntos"}

    sano, baja = puntos("Available"), puntos("Out")
    assert 0 in sano and 0 not in baja                                                  # el dado de baja no se sella
    for j in range(1, 10):
        assert baja[j]["distribucion"]["media"] > sano[j]["distribucion"]["media"]
        assert baja[j]["distribucion"]["minutos_esperados"] > sano[j]["distribucion"]["minutos_esperados"]
        assert baja[j]["escenarios"]["minutos_sin_reparto"] == sano[j]["escenarios"]["minutos_sin_reparto"]
    assert all(baja[j] == sano[j] for j in range(100, 110))


def _equipo(estado=None, presencia=1.0):
    """Un anotador (0,9 puntos por minuto) y nueve compañeros de 0,4; `estado` y `presencia` son los del anotador."""
    return tuple(JugadorPlantilla(i, f"j{i}", estado if i == 0 else None, (float(m),) * 30, ((m * (0.9 if i == 0 else 0.4), m / 5, m / 8, m / 15),) * 30,
                                  presencia if i == 0 else 1.0) for i, m in enumerate((36, 33, 31, 30, 28, 20, 18, 16, 14, 12)))


def _factores(equipo, par):
    items = motor_jugadores.pronosticar(Plantilla(1, None, {"local": equipo, "visitante": ()}, "x"), par)
    return {(x["jugador"], x["mercado"].split(":")[1]): x["escenarios"]["factor_ausencias"] for x in items}


def test_si_falta_un_anotador_los_que_quedan_tiran_mas_por_minuto():
    par = parametros.cargar_props()
    assert par.ausencias is not None
    sano, baja, duda = (_factores(_equipo(e), par) for e in ("Available", "Out", "Questionable"))
    for j in range(1, 10):
        assert sano[j, "puntos"] < duda[j, "puntos"] < baja[j, "puntos"]
        assert baja[j, "rebotes"] == pytest.approx(sano[j, "rebotes"], abs=0.002)        # reboteaba como los demás: no deja hueco
    assert 1.02 < baja[5, "puntos"] / sano[5, "puntos"] < 1.2


def test_una_baja_larga_ya_recogida_en_el_historial_pesa_menos_que_una_reciente():
    par = parametros.cargar_props()
    reciente, larga = _factores(_equipo("Out", 1.0), par), _factores(_equipo("Out", 0.0), par)
    assert all(larga[j, "puntos"] < reciente[j, "puntos"] for j in range(1, 10))


def test_sin_artefacto_de_ausencias_la_tasa_no_cambia_y_el_factor_tiene_tope():
    par = parametros.cargar_props()
    assert set(_factores(_equipo("Out"), replace(par, ausencias=None)).values()) == {1.0}
    fuerte = replace(par, ausencias=replace(par.ausencias, coef=((50.0, 50.0),) * 4, tope=0.1))
    assert max(_factores(_equipo("Out"), fuerte).values()) == pytest.approx(np.exp(0.1), abs=1e-4)
    assert motor_jugadores.pronosticar(Plantilla(1, None, {"local": (), "visitante": ()}, "x"), par) == []


def test_las_variables_de_ausencias_no_mezclan_equipos():
    tasa = np.array([[0.9], [0.4], [0.4], [0.5], [0.5]])
    args = [np.array(x, float) for x in ([36, 30, 20, 30, 30], [0, 1, 1, 1, 1], [36, 30, 20, 30, 30], [1, 1, 1, 0, 0])]
    junto = props.variables_ausencias(tasa, *args, (0.47,), np.array([0, 0, 0, 1, 1]))
    for sel in (slice(0, 3), slice(3, 5)):
        assert junto[sel] == pytest.approx(props.variables_ausencias(tasa[sel], *(a[sel] for a in args), (0.47,)))
    assert junto[1, 0] == pytest.approx([np.log(0.47 / 0.4), np.log((36 * 0.9 + 50 * 0.4) / 86 / 0.4)])
    assert (junto[3:, 0, 1] == 0).all()                                                  # sin presencia conocida no hay comparación reciente
