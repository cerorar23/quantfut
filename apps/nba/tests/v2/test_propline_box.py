"""Box score desde PropLine `/events/{id}/stats`: respaldo (prioridad 6) para partidos sin caja oficial."""
from datetime import UTC, datetime, timedelta
import json

import pytest

from nba.v2 import carga, identidad
from nba.v2.carga import DatoNuevo
from nba.v2.fuentes import propline_box as pb

AHORA = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)
EVENTO = {"id": "880001", "status": "final", "commence_time": "2026-11-05T00:00:00Z",
          "home_team": "Boston Celtics", "away_team": "Washington Wizards", "home_score": 9, "away_score": 7}


def stat(tipo, valor, equipo="", pid=None, nombre=""):
    return {"player_name": nombre, "player_id": pid, "team_abbr": equipo, "stat_type": tipo, "stat_value": valor}


def box(puntos_local=9, **cambios):
    s = [stat(f"period_q{q}_home", v) for q, v in enumerate((3, 2, 2, 2), 1)]
    s += [stat(f"period_q{q}_away", v) for q, v in enumerate((1, 2, 2, 2), 1)]
    s.append(stat("overtime_periods", 0))
    for pid, eq, pts in (("1", "BOS", puntos_local), ("2", "WAS", 7)):
        for tipo, valor in (("points", pts), ("rebounds", 4), ("assists", 2), ("minutes", 32.5), ("threes", 1),
                            ("speed_mph", 3.9)):
            s.append(stat(tipo, valor, eq, f"nba:{pid}", f"Jugador {pid}"))
    return dict(EVENTO, stats=s, **cambios)


def servidor(cajas, eventos=(EVENTO,)):
    visitas = []

    def obtener(ruta):
        visitas.append(ruta)
        if "/scores" in ruta:
            return 200, json.dumps(list(eventos)).encode()
        clave = ruta.rsplit("/", 2)[1]
        return (200, json.dumps(cajas[clave]).encode()) if clave in cajas else (404, b"{}")

    return obtener, visitas


def datos(db, metrica, periodo=0):
    return sorted(r[0] for r in db.execute(
        "SELECT d.valor FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE m.nombre = %s AND d.periodo = %s "
        "AND d.fuente = 'propline' AND d.fase = 'final'", (metrica, periodo)).fetchall())


def test_carga_marcador_cuartos_y_jugadores_con_la_hora_real_de_recepcion(base_migrada, tmp_path):
    db = base_migrada
    obtener, visitas = servidor({"880001": box()})
    r = pb.capturar(db, obtener, tmp_path, AHORA, dias=10)
    assert r["ok"] and r["cargados"] == 1 and len(visitas) == 2
    assert datos(db, "puntos") == [7, 7, 9, 9]                       # dos equipos y dos jugadores
    assert datos(db, "puntos", periodo=1) == [1, 3]
    assert datos(db, "minutos") == [32.5, 32.5] and datos(db, "prorrogas") == [0]
    assert len(datos(db, "equipo_del_jugador")) == 2 and datos(db, "jugo") == [1, 1]
    assert db.execute("SELECT DISTINCT recibido_en FROM nba.dato").fetchall() == [(AHORA,)]
    assert db.execute("SELECT count(*) FROM nba.entidad WHERE tipo='jugador' AND fuente='nba_oficial' "
                      "AND id_en_fuente IN ('1','2')").fetchone()[0] == 2


def test_partido_que_ya_tiene_resultado_no_se_pide(base_migrada, tmp_path):
    db = base_migrada
    obtener, _ = servidor({"880001": box()})
    pb.capturar(db, obtener, tmp_path, AHORA, dias=10)
    obtener2, visitas2 = servidor({"880001": box()})
    r = pb.capturar(db, obtener2, tmp_path, AHORA + timedelta(hours=1), dias=10)
    assert r["cargados"] == 0 and r["ya_tenian"] == 1 and len(visitas2) == 1


@pytest.mark.parametrize("mala", [box(puntos_local=8), box(status="in_progress"), box(home_score=10)])
def test_box_que_no_cuadra_no_escribe_datos(base_migrada, tmp_path, mala):
    db = base_migrada
    obtener, _ = servidor({"880001": mala})
    r = pb.capturar(db, obtener, tmp_path, AHORA, dias=10)
    assert not r["ok"] and r["fallidos"] == 1
    assert db.execute("SELECT count(*) FROM nba.dato").fetchone()[0] == 0
    assert db.execute("SELECT count(*) FROM nba.captura WHERE NOT ok").fetchone()[0] == 1


def test_un_respuesta_de_error_queda_registrada(base_migrada, tmp_path):
    obtener, _ = servidor({})
    r = pb.capturar(base_migrada, obtener, tmp_path, AHORA, dias=10)
    assert not r["ok"] and r["fallidos"] == 1


def test_partido_no_final_no_se_pide(base_migrada, tmp_path):
    obtener, visitas = servidor({}, eventos=[dict(EVENTO, status="scheduled", home_score=None, away_score=None)])
    r = pb.capturar(base_migrada, obtener, tmp_path, AHORA, dias=10)
    assert r["ok"] and r["cargados"] == 0 and len(visitas) == 1


def test_un_marcador_sin_jugadores_no_impide_pedir_la_caja(base_migrada, tmp_path):
    """23 a 28-nov-2026: ESPN dio el marcador, la oficial respondió 403 y el respaldo se saltaba el partido."""
    db = base_migrada
    local, visitante = identidad.equipo(db, "BOS"), identidad.equipo(db, "WAS")
    fecha = datetime(2026, 11, 4).date()
    partido = identidad.partido(db, "espn", "401", fecha, local, visitante, identidad.temporada(fecha))
    carga.guardar_datos(db, [DatoNuevo(partido_id=partido, entidad_id=e, metrica="puntos", valor=v, fase="final", fuente="espn", recibido_en=AHORA)
                             for e, v in ((local, 9.0), (visitante, 7.0))])
    db.commit()
    obtener, visitas = servidor({"880001": box()})
    r = pb.capturar(db, obtener, tmp_path, AHORA, dias=10)
    assert r["ok"] and r["cargados"] == 1 and len(visitas) == 2
    assert datos(db, "minutos") == [32.5, 32.5]
    assert db.execute("SELECT count(*) FROM nba.entidad WHERE tipo = 'partido' AND canonica_id = entidad_id").fetchone()[0] == 1


def test_un_tramo_antiguo_se_pide_por_fechas_y_se_guarda_con_la_recepcion_real(base_migrada, tmp_path):
    db = base_migrada
    obtener, visitas = servidor({"880001": box()})
    tarde = AHORA + timedelta(days=40)
    r = pb.capturar(db, obtener, tmp_path, tarde, desde=datetime(2026, 11, 4).date(), hasta=datetime(2026, 11, 5).date())
    assert visitas[0].endswith("date_from=2026-11-04&date_to=2026-11-05") and r["cargados"] == 1
    assert db.execute("SELECT DISTINCT recibido_en FROM nba.dato").fetchall() == [(tarde,)]
    with pytest.raises(ValueError):
        pb.capturar(db, obtener, tmp_path, tarde, desde=datetime(2026, 11, 6).date(), hasta=datetime(2026, 11, 5).date())
