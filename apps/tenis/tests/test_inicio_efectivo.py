"""Horario efectivo del sellado (0008): un aplazamiento solo cuenta si se anunció antes de que llegara el horario vigente."""
from datetime import datetime, timedelta, timezone

import pytest

psycopg = pytest.importorskip("psycopg")

from db_util import cargar_minimo, insertar, sellar, ts  # noqa: E402
from tenis import motor  # noqa: E402
from tenis.sellado import SelloTardioError  # noqa: E402

UTC = timezone.utc
AHORA = lambda: datetime.now(UTC)          # noqa: E731


def partido(db, m, ronda):
    r = db.execute("SELECT recibo_id FROM recibo LIMIT 1").fetchone()[0]
    return insertar(db, "INSERT INTO partido (edicion_id, ronda, jugador_1, jugador_2, mejor_de, fuente, recibo_id, recibido_en) "
                        "VALUES (%s, %s, %s, %s, 3, 'sofascore', %s, %s) RETURNING partido_id",
                    (m["edicion"], ronda, m["jugadores"][0], m["jugadores"][1], r, ts("2026-01-05")))


def horario(db, pid, inicio_en_horas, recibido_en_horas):
    """Horario con inicio y recepción relativos a ahora (en horas; recepción negativa = en el pasado)."""
    r = db.execute("SELECT recibo_id FROM recibo LIMIT 1").fetchone()[0]
    ahora = AHORA()
    db.execute("INSERT INTO programa (partido_id, inicio_programado_utc, tipo_hora, estado, fuente, recibo_id, recibido_en) "
               "VALUES (%s, %s, 'fija', 'programado', 'sofascore', %s, %s)",
               (pid, ahora + timedelta(hours=inicio_en_horas), r, ahora + timedelta(hours=recibido_en_horas)))


def efectivo(db, pid, esperado_en_horas):
    inicio = db.execute("SELECT inicio_efectivo(%s)", (pid,)).fetchone()[0]
    assert abs((inicio - (AHORA() + timedelta(hours=esperado_en_horas))).total_seconds()) < 60, (inicio, esperado_en_horas)


def intentar_sellar(db, pid):
    return sellar(db, pid, "vx", ts("2026-01-05"))


def test_un_solo_horario_o_solo_mas_tempranos_dan_el_minimo_de_siempre(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p1 = partido(db, m, "R1"); horario(db, p1, 3, -5)
        efectivo(db, p1, 3)
        p2 = partido(db, m, "R2"); horario(db, p2, 5, -6); horario(db, p2, 2, -1)                 # se adelanta: manda el más temprano
        efectivo(db, p2, 2)
        p3 = partido(db, m, "R3"); horario(db, p3, 2, -6); horario(db, p3, 2, -1)                 # mismo horario repetido
        efectivo(db, p3, 2)
        assert db.execute("SELECT inicio_efectivo(%s)", (999999,)).fetchone()[0] is None           # sin horarios


def test_aplazamiento_anunciado_con_antelacion_cuenta_y_permite_sellar(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p = partido(db, m, "R1")
        horario(db, p, 2, -5)          # horario provisional: dentro de 2 h
        horario(db, p, 6, -1)          # se recibió hace 1 h, ANTES de que llegara el provisional: aplazamiento legítimo
        efectivo(db, p, 6)
        assert len(intentar_sellar(db, p)) == 64


def test_horario_recibido_despues_de_la_hora_provisional_no_cuenta(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p = partido(db, m, "R1")
        horario(db, p, -1, -6)         # el provisional pasó hace 1 h
        horario(db, p, 3, -0.5)        # se recibió hace 30 min, DESPUÉS: el partido pudo empezar hace 1 h
        efectivo(db, p, -1)
        with pytest.raises(psycopg.Error, match="sellado tardio"):
            intentar_sellar(db, p)


def test_cadena_de_aplazamientos(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p = partido(db, m, "R1")
        horario(db, p, -3, -10)        # provisional, ya pasó
        horario(db, p, -1, -4)         # anunciado hace 4 h (antes de que pasara el provisional): vale
        horario(db, p, 4, -0.5)        # recibido hace 30 min, DESPUÉS de que pasara el vigente (-1 h): no vale
        efectivo(db, p, -1)
        q = partido(db, m, "R2")
        horario(db, q, 1, -10)
        horario(db, q, 3, -5)          # anunciado antes: vale
        horario(db, q, 8, -2)          # anunciado antes de que llegue el vigente (3 h): vale
        efectivo(db, q, 8)
        assert len(intentar_sellar(db, q)) == 64


def test_sin_horario_fijo_sigue_sin_sellarse(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p = partido(db, m, "R1")
        horario(db, p, 3, -2)
        r = db.execute("SELECT recibo_id FROM recibo LIMIT 1").fetchone()[0]
        db.execute("INSERT INTO programa (partido_id, inicio_programado_utc, tipo_hora, estado, fuente, recibo_id, recibido_en) "
                   "VALUES (%s, NULL, 'a_continuacion', 'programado', 'sofascore', %s, %s)", (p, r, AHORA() - timedelta(hours=1)))
        with pytest.raises(psycopg.Error, match="sin inicio programado"):
            intentar_sellar(db, p)


# ------------------------------------------------------------------------------------------------------- motor
def test_pendientes_usan_el_horario_efectivo(esquema):
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        bueno, retro, viejo = partido(db, m, "R1"), partido(db, m, "R2"), partido(db, m, "R3")
        horario(db, bueno, 2, -5); horario(db, bueno, 6, -1)         # aplazamiento legítimo: entra, con el horario nuevo
        horario(db, retro, -1, -6); horario(db, retro, 3, -0.5)      # llegó tarde: no sellable, no se reintenta
        horario(db, viejo, -2, -6)                                   # empezó hace 2 h: fuera de la ventana de 45 min
        pend = {x["partido_id"]: x for x in motor.buscar_partidos_pendientes(db, "vx")}
        assert bueno in pend and retro not in pend and viejo not in pend
        assert abs((pend[bueno]["inicio_programado_utc"] - (AHORA() + timedelta(hours=6))).total_seconds()) < 60


def test_un_error_de_sellado_no_tumba_la_pasada(esquema, monkeypatch):
    avisos = []
    monkeypatch.setattr(motor, "enviar_alerta", lambda tipo, msg, **k: avisos.append((tipo, k.get("partido_id"))) or {})
    inferencia = {"ok": True, "pi_lado1": 0.6, "var_rho": 0.01, "s_hat": 1.2, "fmt": 0, "prior_ranking": False,
                  "historia_corta": False, "fatiga_desconocida": False}
    params = {"circuitos": {"atp": {"psi_r": {"sigma_eps": 0.18, "rho_eps": -0.7, "c_inf": 0.02}}}}
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        p = partido(db, m, "R1"); horario(db, p, 2, -1)
        pend = next(x for x in motor.buscar_partidos_pendientes(db, "vx") if x["partido_id"] == p)

        def tarde(**k):
            raise SelloTardioError("sellado tardio del partido: el inicio programado ya llego")
        monkeypatch.setattr(motor, "sellar_pronostico", tarde)
        r = motor.simular_y_sellar_partido(db=db, partido=pend, version_modelo="vx", version_datos="d", parametros=params,
                                           forzar_corte=AHORA() - timedelta(hours=1), inferencia=inferencia)
        assert r == {"estado": "error_sellado", "partido_id": p, "motivo": "SelloTardioError"}
        assert avisos == [("sello_tardio", p)]


def test_ejecutar_pasada_sigue_tras_un_fallo_inesperado(esquema, monkeypatch):
    avisos = []
    monkeypatch.setattr(motor, "enviar_alerta", lambda tipo, msg, **k: avisos.append(tipo) or {})
    monkeypatch.setattr(motor, "cargar_artefacto_activo", lambda *_: {"version_modelo": "vx", "sha256": "0" * 64, "parametros": {}})
    monkeypatch.setattr(motor, "inferir", lambda *a: {})
    with esquema.conectar() as db:
        m = cargar_minimo(db)
        a, b = partido(db, m, "R1"), partido(db, m, "R2")
        horario(db, a, 2, -1); horario(db, b, 3, -1)

        def falso(db, partido, **k):
            if partido["partido_id"] == a:
                raise RuntimeError("fallo inesperado")
            return {"estado": "sellado", "partido_id": partido["partido_id"], "hash": "h"}
        monkeypatch.setattr(motor, "simular_y_sellar_partido", falso)
        r = motor.ejecutar_pasada_motor(db, forzar_corte=AHORA() - timedelta(hours=1))
        por_id = {x["partido_id"]: x for x in r["resultados"]}
        assert por_id[a]["estado"] == "error" and por_id[b]["estado"] == "sellado" and avisos == ["motor_fallido"]
