"""Salud de la captura: avisa aunque el motor no tenga nada que sellar (ESPN respondió 403 dos semanas sin aviso, 2-16 dic 2026)."""
from datetime import datetime, timedelta, UTC

from nba.v2 import alertas
from ayudas import nuevo_dato

AHORA = datetime(2026, 12, 10, 18, 0, tzinfo=UTC)


def _captura(db, hace_h, ok, fuente="espn", fase="pre", http=None):
    t = AHORA - timedelta(hours=hace_h)
    db.execute("INSERT INTO nba.captura (fuente, objetivo, fase, solicitado_en, recibido_en, http_status, ok) "
               "VALUES (%s,'x',%s,%s,%s,%s,%s)", (fuente, fase, t, t, http or (200 if ok else 403), ok))


def _partido(db, clave, salto, resultado=False, estado=None):
    p = db.execute("INSERT INTO nba.entidad (tipo, fuente, id_en_fuente, nombre, fecha_juego_et, atributos) "
                   "VALUES ('partido','propline',%s,'x',%s,'{\"local\":\"BOS\",\"visitante\":\"LAL\"}') RETURNING entidad_id",
                   (clave, (salto - timedelta(hours=5)).date())).fetchone()[0]
    nuevo_dato(db, p, p, "inicio_programado_utc", salto.timestamp(), fase="pre", fuente="propline", recibido=salto - timedelta(days=1))
    if estado:
        nuevo_dato(db, p, p, "estado_partido", None, etiqueta=estado, fase="pre", fuente="propline", recibido=salto)
    if resultado:
        nuevo_dato(db, p, p, "puntos", 101, fuente="propline", recibido=salto + timedelta(hours=4))
    return p


def claves(db):
    return [c for c, _ in alertas.salud(db, AHORA)]


def test_colector_que_solo_falla_desde_hace_horas_se_avisa(base_migrada):
    _captura(base_migrada, 20, True)
    for h in (8, 4, 0.2):
        _captura(base_migrada, h, False)
    [(clave, texto)] = alertas.salud(base_migrada, AHORA)
    assert clave == "captura:espn:pre"
    assert "espn" in texto and "403" in texto and "20 h" in texto


def test_un_fallo_reciente_o_un_exito_posterior_no_avisan(base_migrada):
    _captura(base_migrada, 9, True)
    _captura(base_migrada, 1, False)                                    # falla hace poco
    for h in (20, 10):
        _captura(base_migrada, h, False, fuente="rotowire")
    _captura(base_migrada, 0.5, True, fuente="rotowire")                # ya se recuperó
    assert claves(base_migrada) == []


def test_el_parte_oficial_aguanta_la_noche_sin_publicar(base_migrada):
    for h in (11, 6, 0.2):
        _captura(base_migrada, h, False, fuente="nba_oficial")
    assert claves(base_migrada) == []
    _captura(base_migrada, 15, False, fuente="nba_oficial")
    assert claves(base_migrada) == ["captura:nba_oficial:pre"]


def test_colector_callado_se_avisa_solo_si_hay_partidos_cerca(base_migrada):
    _captura(base_migrada, 30, True, fuente="rotowire")                 # el cron dejó de correr
    assert claves(base_migrada) == []                                   # parón sin partidos
    _partido(base_migrada, "p1", AHORA + timedelta(hours=8))
    assert claves(base_migrada) == ["captura:rotowire:pre"]


def test_partidos_terminados_hace_mas_de_un_dia_sin_resultado(base_migrada):
    _partido(base_migrada, "viejo", AHORA - timedelta(hours=40))
    _partido(base_migrada, "viejo2", AHORA - timedelta(hours=64))
    _partido(base_migrada, "anoche", AHORA - timedelta(hours=20))       # aún no cumple el día
    _partido(base_migrada, "con_resultado", AHORA - timedelta(hours=88), resultado=True)
    _partido(base_migrada, "aplazado", AHORA - timedelta(hours=112), estado="aplazado")
    _partido(base_migrada, "antiguo", AHORA - timedelta(days=20))       # fuera de la ventana: no se repite para siempre
    [(clave, texto)] = alertas.salud(base_migrada, AHORA)
    assert clave == "sin_resultado"
    assert texto.startswith("NBA: 2 partidos") and "LAL en BOS" in texto


def test_la_salud_sale_por_el_mismo_canal_una_vez_al_dia(tmp_path):
    enviados, estado = [], tmp_path / "estado.json"
    resumen = {"salud": [("sin_resultado", "NBA: 2 partidos sin resultado")]}
    enviar = lambda t, c, m: enviados.append(m)
    alertas.procesar(resumen, estado, "t", "c", enviar=enviar, ahora=AHORA)
    alertas.procesar(resumen, estado, "t", "c", enviar=enviar, ahora=AHORA + timedelta(hours=1))
    assert enviados == ["NBA: 2 partidos sin resultado"]
