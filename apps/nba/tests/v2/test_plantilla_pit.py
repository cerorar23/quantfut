from datetime import date, datetime, timedelta, UTC

import numpy as np
import pytest

from nba.v2 import identidad, motor_jugadores, parametros, pit
from nba.v2.carga import DatoNuevo, guardar_datos
from nba.v2.plantilla_pit import plantilla
from test_sellado_pit import EQUIPOS, liga

ADQUIRIDO = datetime(2026, 11, 2, tzinfo=UTC)


def con_jugadores(db, n=30, traspaso=None, fecha_base=date(2026, 1, 1)):
    """Liga de 6 equipos con 9 jugadores cada uno: minutos y estadísticas deterministas, equipo del jugador y caja final.
    `traspaso` = (jugador_idx, partido_desde): ese jugador de BOS pasa a NYK desde esa posición."""
    ids, partidos = liga(db, n, fecha_base)
    jugadores = {t: [identidad.jugador(db, "nba_oficial", f"{1000 + 10 * k + i}", f"{t} jugador {i}") for i in range(9)]
                 for k, t in enumerate(EQUIPOS)}
    minutos = [34, 32, 30, 28, 24, 20, 16, 10, 3]
    filas = []
    for pos, (pid, fecha, a, b) in enumerate(partidos):
        for t in (a, b):
            equipo = t
            plantel = list(enumerate(jugadores[t]))
            if traspaso is not None and pos > traspaso:
                if t == "BOS":
                    plantel = [(i, j) for i, j in plantel if i != 1]                  # el viajero ya no juega con BOS
                elif t == "NYK":
                    plantel.append((1, jugadores["BOS"][1]))                         # …y juega con NYK
            for i, jug in plantel:
                m = minutos[i] + (pos % 3) - 1
                recibido = datetime.combine(fecha + timedelta(days=1), datetime.min.time(), UTC) + timedelta(hours=6)
                base = dict(partido_id=pid, entidad_id=jug, fase="final", fuente="nba_oficial", recibido_en=recibido, pit="reconstruido")
                filas += [DatoNuevo(metrica="minutos", valor=float(m), **base), DatoNuevo(metrica="jugo", valor=1.0, **base),
                          DatoNuevo(metrica="puntos", valor=float(round(0.5 * m + (i + pos) % 4)), **base),
                          DatoNuevo(metrica="rebotes", valor=float(round(0.2 * m + (pos % 3))), **base),
                          DatoNuevo(metrica="asistencias", valor=float(round(0.12 * m + (i % 2))), **base),
                          DatoNuevo(metrica="triples_anotados", valor=float((i + pos) % 3), **base),
                          DatoNuevo(metrica="equipo_del_jugador", valor=float(ids[equipo]), **base)]
    guardar_datos(db, filas)
    db.commit()
    return ids, partidos, jugadores


def parte(db, pid, jug, estado, recibido):
    guardar_datos(db, [DatoNuevo(partido_id=pid, entidad_id=jug, metrica="estado_disponibilidad", etiqueta=estado, fase="pre",
                                 fuente="nba_oficial", recibido_en=recibido)])
    db.commit()


def test_la_plantilla_solo_ve_el_pasado_y_el_parte_visible_en_el_corte(base_migrada):
    db = base_migrada
    ids, partidos, jugadores = con_jugadores(db)
    pid, fecha, a, b = partidos[25]
    corte = datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)
    inst = pit.instantanea(db, pid, corte)
    p0 = plantilla(db, inst)
    lado_a = p0.lados["local"] if inst.local == a else p0.lados["visitante"]
    assert len(lado_a) == 9 and all(len(j.minutos) >= 5 and len(j.minutos) == len(j.stats) <= 30 for j in lado_a)
    assert all(j.estado is None for j in lado_a)
    assert all(j.presencia == 1.0 for j in lado_a)                                       # jugaron los diez últimos de su equipo
    # un parte llegado antes del corte se ve; uno llegado después, no
    jug = jugadores[a][0]
    parte(db, pid, jug, "Out", corte - timedelta(hours=2))
    p1 = plantilla(db, inst)
    assert {j.id: j.estado for l in p1.lados.values() for j in l}[jug] == "Out" and p1.version_datos != p0.version_datos
    parte(db, pid, jug, "Available", corte + timedelta(hours=1))
    assert plantilla(db, inst).version_datos == p1.version_datos
    # el resultado de un partido POSTERIOR no mueve la huella
    futuro = partidos[28][0]
    guardar_datos(db, [DatoNuevo(partido_id=futuro, entidad_id=jugadores[partidos[28][2]][0], metrica="minutos", valor=48.0, fase="final",
                                 fuente="nba_oficial", recibido_en=ADQUIRIDO, pit="reconstruido")])
    db.commit()
    assert plantilla(db, pit.instantanea(db, pid, corte)).version_datos == p1.version_datos


def test_un_jugador_traspasado_cuenta_solo_para_su_equipo_actual(base_migrada):
    db = base_migrada
    ids, partidos, jugadores = con_jugadores(db, traspaso=12)
    viajero = jugadores["BOS"][1]
    objetivo = next(p for p in partidos[22:] if "NYK" in (p[2], p[3]) and "BOS" in (p[2], p[3]))
    inst = pit.instantanea(db, objetivo[0], datetime(objetivo[1].year, objetivo[1].month, objetivo[1].day, 12, tzinfo=UTC))
    p = plantilla(db, inst)
    donde = {j.id: lado for lado, js in p.lados.items() for j in js}
    assert viajero in donde and donde[viajero] == ("local" if inst.local == "NYK" else "visitante")


def test_los_props_son_distribuciones_coherentes_y_deterministas(base_migrada):
    db = base_migrada
    ids, partidos, jugadores = con_jugadores(db)
    pid, fecha, a, b = partidos[25]
    corte = datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)
    parte(db, pid, jugadores[a][0], "Out", corte - timedelta(hours=1))
    par = parametros.cargar_props()
    pl = plantilla(db, pit.instantanea(db, pid, corte))
    r1, r2 = motor_jugadores.pronosticar(pl, par), motor_jugadores.pronosticar(pl, par)
    assert r1 == r2 and len(r1) > 0
    por_jugador = {}
    for x in r1:
        por_jugador.setdefault(x["jugador"], {})[x["mercado"]] = x
        assert sum(x["distribucion"]["pmf"]) == pytest.approx(1.0, abs=1e-4)
        assert x["distribucion"]["p10"] <= x["distribucion"]["p50"] <= x["distribucion"]["p90"]
    assert jugadores[a][0] not in por_jugador                        # el ausente seguro no se pronostica
    assert all(set(m) == set(motor_jugadores.NOMBRES_MERCADO.values()) for m in por_jugador.values())
    titular = por_jugador[jugadores[b][0]] if jugadores[b][0] in por_jugador else por_jugador[jugadores[a][1]]
    suplente_id = jugadores[a][7]
    assert titular["jugador:puntos"]["distribucion"]["media"] > 8                       # ≈ 0,5 pts/min × 30 min
    if suplente_id in por_jugador:
        assert por_jugador[suplente_id]["jugador:puntos"]["distribucion"]["media"] < titular["jugador:puntos"]["distribucion"]["media"]
    assert jugadores[a][8] not in por_jugador and jugadores[b][8] not in por_jugador       # 3 minutos esperados: fuera de rotación


def test_sin_historial_suficiente_no_hay_plantilla(base_migrada):
    db = base_migrada
    ids, partidos, _ = con_jugadores(db, n=8)
    pid, fecha, _, _ = partidos[3]
    pl = plantilla(db, pit.instantanea(db, pid, datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)))
    assert all(len(js) == 0 for js in pl.lados.values())          # nadie ha jugado 5 partidos todavía
    assert np.isfinite(len(motor_jugadores.pronosticar(pl, parametros.cargar_props())))

def parte_por_nombre(db, pid, nombre, estado, recibido):
    """Como escribe `parte_oficial.cargar`: el PDF no trae id, así que la entidad es `nombre:<normalizado>` de la misma fuente que la caja."""
    jug = identidad.jugador(db, "nba_oficial", "nombre:" + identidad.normalizar_nombre(nombre), nombre)
    parte(db, pid, jug, estado, recibido)
    return jug


def test_el_parte_por_nombre_llega_al_jugador_de_la_caja(base_migrada):
    db = base_migrada
    ids, partidos, jugadores = con_jugadores(db)
    pid, fecha, a, b = partidos[25]
    corte = datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)
    inst = pit.instantanea(db, pid, corte)
    antes = plantilla(db, inst)
    out, duda = jugadores[a][0], jugadores[b][1]
    suelta = parte_por_nombre(db, pid, f"{a} jugador 0", "Out", corte - timedelta(hours=2))
    parte_por_nombre(db, pid, f"{b} jugador 1", "Questionable", corte - timedelta(hours=2))
    assert suelta != out                                             # el fallo real: el parte vive en otra identidad
    pl = plantilla(db, inst)
    estados = {j.id: j.estado for js in pl.lados.values() for j in js}
    assert estados[out] == "Out" and estados[duda] == "Questionable" and suelta not in estados
    assert sum(e is not None for e in estados.values()) == 2 and pl.version_datos != antes.version_datos
    par = parametros.cargar_props()
    props = {x["jugador"]: x for x in motor_jugadores.pronosticar(pl, par)}
    assert out not in props and props[duda]["distribucion"]["p_juega"] == pytest.approx(par.p_estado["Questionable"], abs=1e-4)
    # manda el último parte del mismo jugador, y el posterior al corte no se ve
    parte_por_nombre(db, pid, f"{a} jugador 0", "Available", corte - timedelta(hours=1))
    parte_por_nombre(db, pid, f"{b} jugador 1", "Out", corte + timedelta(minutes=5))
    estados = {j.id: j.estado for js in plantilla(db, inst).lados.values() for j in js}
    assert estados[out] == "Available" and estados[duda] == "Questionable"


def test_un_homonimo_de_otro_equipo_no_recibe_el_parte_y_en_los_dos_lados_es_ambiguo(base_migrada):
    db = base_migrada
    ids, partidos, jugadores = con_jugadores(db)
    pid, fecha, a, b = partidos[25]
    corte = datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)
    inst = pit.instantanea(db, pid, corte)
    ajeno = next(t for t in EQUIPOS if t not in (a, b))
    parte_por_nombre(db, pid, f"{ajeno} jugador 0", "Out", corte - timedelta(hours=1))      # homónimo que no juega este partido
    assert all(j.estado is None for js in plantilla(db, inst).lados.values() for j in js)
    # el mismo nombre en los dos equipos: no se adivina a cuál se refiere
    from nba.v2 import plantilla_pit
    assert plantilla_pit.cruzar_parte([(9, "Out", corte)], {9: {1, 2}}, {1: "local", 2: "visitante"}) == {}
    assert plantilla_pit.cruzar_parte([(1, "Out", corte)], {1: {1, 2}}, {1: "local", 2: "visitante"}) == {1: "Out"}
    assert plantilla_pit.cruzar_parte([(9, "Out", corte)], {9: {1, 2}}, {1: "local", 2: "local"}) == {1: "Out", 2: "Out"}


def segunda_identidad(db, ids, partidos, equipo, original, posiciones, desfase=0.0, fuente="sofascore", nombre=None):
    """La misma caja de `original` escrita por otra fuente bajo otra identidad canónica, como pasó con Gillespie (SofaScore y NBA oficial)."""
    nombre = nombre or db.execute("SELECT nombre FROM nba.entidad WHERE entidad_id = %s", (original,)).fetchone()[0]
    norma = identidad.normalizar_nombre(nombre)
    otra = db.execute("INSERT INTO nba.entidad (tipo, fuente, id_en_fuente, nombre, atributos) VALUES ('jugador', %s, %s, %s, "
                      "jsonb_build_object('nombre_norm', %s::text, 'ambiguo', true)) RETURNING entidad_id",
                      (fuente, f"doble-{original}", nombre, norma)).fetchone()[0]
    filas = []
    for pos in posiciones:
        pid, fecha, a, b = partidos[pos]
        if equipo not in (a, b):
            continue
        recibido = datetime.combine(fecha + timedelta(days=1), datetime.min.time(), UTC) + timedelta(hours=8)
        for metrica, valor in db.execute(
                "SELECT m.nombre, d.valor FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE d.partido_id = %s AND d.entidad_id = %s "
                "AND d.fase = 'final'", (pid, original)).fetchall():
            filas.append(DatoNuevo(partido_id=pid, entidad_id=otra, metrica=metrica, fase="final", fuente=fuente, recibido_en=recibido,
                                   pit="reconstruido", valor=float(valor) + (desfase if metrica == "minutos" else 0.0)))
    guardar_datos(db, filas)
    db.commit()
    return otra


def _escena(db):
    ids, partidos, jugadores = con_jugadores(db)
    pid, fecha, a, b = partidos[25]
    corte = datetime(fecha.year, fecha.month, fecha.day, 12, tzinfo=UTC)
    return ids, partidos, jugadores, pid, a, b, corte, pit.instantanea(db, pid, corte)


def _de(pl):
    return {j.id: j for js in pl.lados.values() for j in js}


def test_una_persona_con_dos_identidades_sale_una_sola_vez(base_migrada):
    db = base_migrada
    ids, partidos, jugadores, pid, a, b, corte, inst = _escena(db)
    antes = plantilla(db, inst)
    real = jugadores[a][2]
    doble = segunda_identidad(db, ids, partidos, a, real, range(25))
    pl = plantilla(db, inst)
    assert doble not in _de(pl) and _de(pl)[real] == _de(antes)[real]            # manda la fuente de más prioridad y nada se cuenta dos veces
    assert pl.version_datos == antes.version_datos
    par = parametros.cargar_props()
    assert motor_jugadores.pronosticar(pl, par) == motor_jugadores.pronosticar(antes, par)


def test_la_union_junta_los_partidos_que_solo_vio_una_fuente(base_migrada):
    db = base_migrada
    ids, partidos, jugadores, pid, a, b, corte, inst = _escena(db)
    suyos = [i for i in range(25) if a in partidos[i][2:4]]
    modelo = _de(plantilla(db, inst))[jugadores[a][3]]
    # NBA oficial solo trae 4 partidos de este jugador (menos del mínimo); SofaScore los trae todos bajo otra identidad
    oficial = segunda_identidad(db, ids, partidos, a, jugadores[a][3], suyos[-4:], fuente="nba_oficial", nombre="Novato Nuevo")
    sofa = segunda_identidad(db, ids, partidos, a, jugadores[a][3], suyos, fuente="sofascore", nombre="Novato Nuevo")
    parte_por_nombre(db, pid, "Novato Nuevo", "Questionable", corte - timedelta(hours=1))
    unido = _de(plantilla(db, inst))
    assert sofa not in unido and unido[oficial].estado == "Questionable"
    assert (unido[oficial].minutos, unido[oficial].stats, unido[oficial].presencia) == (modelo.minutos, modelo.stats, modelo.presencia)


def test_no_se_unen_homonimos_sin_prueba_de_ser_la_misma_persona(base_migrada):
    db = base_migrada
    ids, partidos, jugadores, pid, a, b, corte, inst = _escena(db)
    distinto = segunda_identidad(db, ids, partidos, a, jugadores[a][1], range(25), desfase=5.0)      # mismos partidos, otros minutos
    gemelo = segunda_identidad(db, ids, partidos, a, jugadores[a][4], range(25), fuente="nba_oficial")   # una fuente con dos ids: dos personas
    otro_nombre = segunda_identidad(db, ids, partidos, a, jugadores[a][5], range(25), nombre="Otro Nombre")
    pl = _de(plantilla(db, inst))
    assert {distinto, gemelo, otro_nombre, jugadores[a][1], jugadores[a][4], jugadores[a][5]} <= set(pl)


def test_sin_partidos_en_comun_no_se_adivina():
    from nba.v2.plantilla_pit import unir_identidades
    cajas = {1: {10: (30.0, {"nba_oficial"})}, 2: {11: (30.0, {"sofascore"})}}
    assert unir_identidades({1: "ana", 2: "ana"}, {1: "local", 2: "local"}, cajas, {1: 1, 2: 2}) == {}
    cajas[2][10] = (30.0, {"sofascore"})
    assert unir_identidades({1: "ana", 2: "ana"}, {1: "local", 2: "local"}, cajas, {1: 1, 2: 2}) == {2: 1}
    assert unir_identidades({1: "ana", 2: "ana"}, {1: "local", 2: "local"}, cajas, {1: 2, 2: 1}) == {1: 2}       # manda la mejor fuente
    assert unir_identidades({1: "ana", 2: "ana"}, {1: "local", 2: "visitante"}, cajas, {1: 1, 2: 2}) == {}
