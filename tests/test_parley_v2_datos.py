from datetime import date, datetime, timedelta, timezone

import pytest

from qf.eval import parley_calibracion as pc
from qf.publish import hashchain
from qf.publish import parley_v2 as v2
from qf.publish import parley_v2_datos as pd_
from qf.publish.alta_prob import Candidato
from qf.publish.parley_ext import OpcionExterna

DIA = date(2026, 11, 6)


def hora(h, m=0):
    return datetime(2026, 11, 6, h, m, tzinfo=timezone.utc)


def recibo(f, ok=True, fin=None):
    return pd_.Recibo(f, "complete" if ok else "partial", fin or hora(9, 20), "job-1", "v1")


RECIBOS = {"futbol": recibo("futbol"), "tenis": recibo("tenis"), "nba": recibo("nba")}
APROBADO = {"aprobado": True, "categorias": {}, "nombre": "x"}


def ops(n=14):
    precios = [1.40, 1.50, 1.70, 1.80, 1.70, 1.70, 1.70, 1.70] + [1.65] * 7
    return [OpcionExterna(match_id=f"{'tenis' if i % 2 else 'futbol'}:{i}", cand=Candidato("h2h", "home", None, .7),
                          price=p, book="b", odds_source="t", odds_as_of=hora(9, 0), deporte="tenis" if i % 2 else "futbol",
                          evento=(str(i), "tennis", hora(14), "L", "V")) for i, p in enumerate(precios[:n])]


@pytest.fixture
def entorno(monkeypatch):
    guardados = []
    monkeypatch.setenv("PARLEY_V2_ENABLED", "1")
    monkeypatch.delenv("PARLEY_ESTRATEGIA", raising=False)
    monkeypatch.delenv("PARLEY_V2_TARDIO", raising=False)
    monkeypatch.setattr(pd_, "_lote_diario", lambda dia: "d" * 64)
    monkeypatch.setattr(pd_, "_existe", lambda clave: False)
    monkeypatch.setattr(pd_, "_prev", lambda: hashchain.GENESIS)
    monkeypatch.setattr(pd_, "_guardar", lambda lote: guardados.append(lote) or True)
    return guardados


@pytest.fixture
def v21(monkeypatch, entorno):
    """La estrategia anterior, a la que se vuelve con una variable de entorno."""
    monkeypatch.setenv("PARLEY_ESTRATEGIA", "parley_objetivo")
    return entorno


def ops_prob(n=9, deportes=("futbol", "tenis", "nba")):
    """Patas elegibles en el parley por probabilidad."""
    return [OpcionExterna(match_id=f"{d}:{i}", cand=Candidato("totals", "over", 2.5, .80), price=1.25, book="b",
                          odds_source="t", odds_as_of=hora(9, 0), deporte=d, evento=(str(i), d, hora(14), "L", "V"))
            for i in range(n) for d in [deportes[i % len(deportes)]]]


def test_ventana_y_reintentos_cada_5_minutos_hasta_las_0400_de_mexico():
    assert pd_.ventana(DIA) == (hora(9, 35), hora(10, 0))
    assert pd_.siguiente_intento(hora(9, 0)) == hora(9, 35)
    assert pd_.siguiente_intento(hora(9, 35)) == hora(9, 40)
    assert pd_.siguiente_intento(hora(9, 41)) == hora(9, 45)
    assert pd_.siguiente_intento(hora(9, 56)) == hora(10, 0)
    assert pd_.siguiente_intento(hora(10, 0)) is None


def test_barrera_exige_lote_diario_recibos_y_artefacto_aprobado():
    ok = pd_.barrera(hora(9, 36), RECIBOS, "h", APROBADO)
    assert ok.ok and ok.completa and ok.deportes == ("futbol", "tenis")
    sin_artefacto = pd_.barrera(hora(9, 36), RECIBOS, "h", None)
    assert not sin_artefacto.ok and "artefacto de calibración no aprobado" in sin_artefacto.razones
    assert pd_.barrera(hora(9, 36), RECIBOS, "h", None, modo_referencia=True).ok
    sin_tenis = pd_.barrera(hora(9, 36), {**RECIBOS, "tenis": recibo("tenis", ok=False)}, "h", APROBADO)
    assert sin_tenis.ok and not sin_tenis.completa and sin_tenis.deportes == ("futbol",)
    futuro = pd_.barrera(hora(9, 36), {**RECIBOS, "futbol": recibo("futbol", fin=hora(9, 50))}, "h", APROBADO)
    assert futuro.deportes == ("tenis",)                      # un recibo posterior a la decisión no vale
    assert not pd_.barrera(hora(9, 36), RECIBOS, None, APROBADO).deportes.count("futbol")
    ninguna = {d: recibo(d, ok=False) for d in RECIBOS}
    assert not pd_.barrera(hora(9, 36), ninguna, "h", APROBADO).ok
    assert pd_.barrera(hora(9, 36), RECIBOS, "h", APROBADO, esperados=("futbol", "tenis", "nba")).deportes == ("futbol", "tenis", "nba")


def test_desactivado_y_antes_de_hora(monkeypatch):
    monkeypatch.delenv("PARLEY_V2_ENABLED", raising=False)
    assert pd_.ejecutar(hora(9, 36), lambda n, d: [], RECIBOS)["estado"] == "desactivado"
    monkeypatch.setenv("PARLEY_V2_ENABLED", "1")
    assert pd_.ejecutar(hora(9, 0), lambda n, d: [], RECIBOS, modo_referencia=True)["estado"] == "antes_de_hora"


def test_espera_si_falta_una_fuente_y_publica_lo_factible_en_el_limite(v21):
    entorno = v21
    sin_tenis = {**RECIBOS, "tenis": recibo("tenis", ok=False)}
    espera = pd_.ejecutar(hora(9, 36), lambda n, d: ops(), sin_tenis, modo_referencia=True)
    assert espera["estado"] == "esperando" and espera["siguiente_intento"] == hora(9, 40).isoformat() and not entorno
    visto = []
    limite = pd_.ejecutar(hora(10, 0), lambda n, d: visto.append(d) or [o for o in ops() if o.deporte in d],
                          sin_tenis, modo_referencia=True)
    assert limite["estado"] == "elegido" and limite["deportes"] == ["futbol"] and visto == [("futbol",)] and entorno


def test_sin_fuentes_en_el_limite_se_abstiene_sin_sellar(entorno):
    r = pd_.ejecutar(hora(10, 5), lambda n, d: ops(), {"futbol": recibo("futbol", ok=False)}, modo_referencia=True)
    assert r["estado"] == "abstencion" and not entorno


def test_v21_sella_un_lote_con_cadena_hash_y_estado_solo_referencia_en_sombra(v21):
    entorno = v21
    r = pd_.ejecutar(hora(9, 36), lambda n, d: ops(), RECIBOS, modo_referencia=True)
    assert r["estado"] == "elegido" and len(r["tickets"]) == 4 and all(t["estado"] == "solo_referencia" for t in r["tickets"])
    lote = entorno[0]
    p = lote["payload"]
    assert p["estrategia"] == "parley_objetivo" and p["lote_diario_sha256"] == "d" * 64
    assert lote["chain_sha256"] == hashchain.sha256_hex(hashchain.GENESIS + lote["payload_sha256"])
    assert lote["payload_sha256"] == hashchain.sha256_hex(hashchain.canonical_json(p))
    pata = p["tickets"][0]["patas"][0]
    assert {"deporte", "evento_id", "mercado", "cuota", "casa", "cuota_en", "inicio_utc"} <= set(pata)
    assert all(pt["cuota_en"] <= p["decidido_at"] for t in p["tickets"] for pt in t["patas"])
    assert lote["clave"] == "parley_objetivo|v2.1|diario|2026-11-06"
    # Después, en su propio lote, la sombra del parley por probabilidad con las mismas patas.
    assert len(entorno) == 2 and entorno[1]["clave"] == "parley_probabilidad|v3.0|sombra|2026-11-06"
    assert entorno[1]["payload"]["estrategia"] == "parley_probabilidad" and r["sombra"]["estado"] == "elegido"


def test_un_fallo_de_la_sombra_no_toca_el_parley_sellado(monkeypatch, v21):
    entorno = v21
    from qf.publish import parley_prob
    monkeypatch.setattr(parley_prob, "a_plan", lambda *a, **k: 1 / 0)
    r = pd_.ejecutar(hora(9, 36), lambda n, d: ops(), RECIBOS, modo_referencia=True)
    assert r["estado"] == "elegido" and r["sombra"] == {"estado": "error"} and len(entorno) == 1


def test_es_idempotente_y_no_recalcula_un_lote_sellado(monkeypatch, v21):
    monkeypatch.setattr(pd_, "_existe", lambda clave: True)
    r = pd_.ejecutar(hora(9, 36), lambda n, d: pytest.fail("no se vuelve a calcular"), RECIBOS, modo_referencia=True)
    assert r["estado"] == "ya_elegido"
    monkeypatch.setattr(pd_, "_existe", lambda clave: False)
    monkeypatch.setattr(pd_, "_guardar", lambda lote: False)        # otro proceso lo selló entre medias
    assert pd_.ejecutar(hora(9, 36), lambda n, d: ops(), RECIBOS, modo_referencia=True)["estado"] == "ya_elegido"


def test_v21_con_artefacto_aprobado_se_abstiene_por_categoria_sin_calibracion(v21):
    entorno = v21
    # Aprobado pero sin categorías calibradas: ninguna pata pasa el filtro → abstención sellada sin tickets.
    r = pd_.ejecutar(hora(9, 36), lambda n, d: ops(), RECIBOS, artefacto=APROBADO)
    assert r["estado"] == "esperando" and not entorno          # queda ventana: no se sella un lote vacío
    r = pd_.ejecutar(hora(10, 0), lambda n, d: ops(), RECIBOS, artefacto=APROBADO)
    assert r["estado"] == "abstencion" and r["tickets"] == [] and entorno[0]["payload"]["tickets"] == []


def test_por_defecto_publica_el_parley_por_probabilidad_con_nba_y_sin_sombra(entorno):
    visto = []
    r = pd_.ejecutar(hora(9, 36), lambda n, d: visto.append(d) or ops_prob(), RECIBOS, artefacto=APROBADO)
    assert visto == [("futbol", "tenis", "nba")] and r["estrategia"] == "parley_probabilidad" and "sombra" not in r
    assert len(entorno) == 1 and entorno[0]["clave"] == "parley_probabilidad|v3.0|diario|2026-11-06"
    tickets = entorno[0]["payload"]["tickets"]
    assert [t["target"] for t in tickets] == [1.40, 1.80, 2.40] and {t["estado"] for t in tickets} == {"publicado"}
    eventos = [p["match_id"] for t in tickets for p in t["patas"]]
    assert len(eventos) == len(set(eventos))


def test_sin_artefacto_aprobado_nada_se_publica(entorno):
    assert pd_.ejecutar(hora(10, 0), lambda n, d: ops_prob(), RECIBOS, artefacto=None, modo_referencia=False)["estado"] == "abstencion"
    r = pd_.ejecutar(hora(10, 0), lambda n, d: ops_prob(), RECIBOS, artefacto=None, modo_referencia=True)
    assert {t["estado"] for t in r["tickets"]} == {"solo_referencia"}


def test_sin_tenis_hay_parley_de_futbol_y_nba_en_el_limite(entorno):
    """Hasta el 24-dic-2026 el recibo de cuotas era el de tenis: un día sin tenis se quedaba sin parley."""
    sin_tenis = {**RECIBOS, "tenis": recibo("tenis", ok=False)}
    r = pd_.ejecutar(hora(10, 0), lambda n, d: ops_prob(deportes=d), sin_tenis, artefacto=APROBADO)
    assert r["estado"] == "elegido" and r["deportes"] == ["futbol", "nba"]


def test_un_solo_lote_diario_aunque_se_cambie_de_estrategia_a_media_manana(monkeypatch, entorno):
    monkeypatch.setattr(pd_, "_existe", lambda clave: clave == "parley_objetivo|v2.1|diario|2026-11-06")
    r = pd_.ejecutar(hora(9, 40), lambda n, d: pytest.fail("ya hay lote"), RECIBOS, artefacto=APROBADO)
    assert r["estado"] == "ya_elegido" and not entorno


def test_fuera_de_hora_no_sella_salvo_rescate_manual(monkeypatch, entorno):
    """El cron del servidor corre a dos horas (Berlín cambia de hora, México no): la pasada sobrante no hace nada."""
    r = pd_.ejecutar(hora(10, 35), lambda n, d: pytest.fail("tarde"), RECIBOS, artefacto=APROBADO)
    assert r["estado"] == "fuera_de_hora" and not entorno
    monkeypatch.setenv("PARLEY_V2_TARDIO", "1")
    assert pd_.ejecutar(hora(10, 35), lambda n, d: ops_prob(), RECIBOS, artefacto=APROBADO)["estado"] == "elegido"


@pytest.mark.parametrize("dias, ahora, espera", [
    ([DIA], hora(12), "elegido"),
    ([date(2026, 11, 5)], hora(3), "elegido"),              # tarde de México: sigue vigente el de ayer
    ([date(2026, 11, 5)], hora(12), "sin_parley"),
    ([date(2026, 11, 3)], hora(3), "pendiente"),
    ([], hora(12), "sin_parley"),
])
def test_estado_de_hoy_no_da_por_actual_un_parley_viejo(dias, ahora, espera):
    assert pd_._estado_hoy([{"ambito": "diario", "dia": d} for d in dias], ahora) == espera


def test_dry_run_no_guarda_ni_exige_habilitar(monkeypatch, entorno):
    monkeypatch.delenv("PARLEY_V2_ENABLED", raising=False)
    r = pd_.ejecutar(hora(9, 36), lambda n, d: ops_prob(), RECIBOS, modo_referencia=True, dry_run=True)
    assert r["estado"] == "elegido" and not entorno


def test_informe_publico_v2_forma_acceso_y_textos(monkeypatch):
    from qf.api.parley_acceso import aplicar_acceso
    lote = dict(lote_id="l", dia=DIA, estrategia="parley_objetivo", ambito="diario", lote_evento=None, chain_sha256="c" * 64, lote_diario_sha256="d" * 64,
                decidido_at=hora(9, 35))
    t = lambda tid, target, outcome=None: dict(lote, ticket_id=tid, target=target, tipo="multievento", estado="publicado",
        n_patas=2, cuota_total=target, prob_conjunta=.4, prob_prudente=.35, p_bajo=.3, p_alto=.5, motivos=["x"],
        outcome=outcome, factor_pago=None)
    pata = lambda tid, **kw: dict(dict(ticket_id=tid, deporte="tenis", evento_id="7", mercado="total_games", seleccion="over",
        linea=22.5, jugador=None, prob=.612, price=1.9, book="bet365", inicio_utc=hora(14), evento=["7", "t", "x", "Ana", "Eva"],
        outcome=None, valor=None, local_f=None, visita_f=None), **kw)

    def falso(sql, params=()):
        if "FROM parley_v2_patas" in sql:
            return [pata("a"), pata("a", evento_id="8", mercado="player_points", jugador="A. Jugador", seleccion="under", linea=24.5),
                    pata("b", deporte="futbol", evento_id="es.laliga:2425:a-b:20250225", mercado="h2h", seleccion="home",
                         linea=None, local_f="Cádiz", visita_f="Celta")]
        nuevo = lambda tid, target: dict(t(tid, target), dia=date(2026, 11, 7), estrategia="parley_probabilidad")
        return [nuevo("d", 1.4), nuevo("e", 1.8), t("a", 2.1), t("b", 3.1), t("c", 8.2, "ganado")]
    vistos = []
    monkeypatch.setattr(pd_, "query", lambda sql, params=(): vistos.append(params) or falso(sql, params))
    inf = pd_.informe_publico_v2()
    # Lo publicado de las dos estrategias, sin same-game ni sombra.
    assert all(p[1] == ["diario", "nba_dia"] for p in vistos)
    assert inf["estrategia"] == "parley_probabilidad" and [e["nivel"] for e in inf["reglas"]["escalones"]] == ["probable", "medio", "arriesgado", "alto"]
    nuevo = aplicar_acceso(inf, plus=False)["dias"][0]["tickets"]
    assert nuevo[0]["gratis"] and nuevo[0]["nivel"] == "probable"
    assert nuevo[1] == {"escalon": 2, "locked": True, "cuota_min": 1.8, "cuota_max": 1.95, "nivel": "medio"}
    d = inf["dias"][1]
    assert d["chain_sha256"] == "c" * 64 and [x["escalon"] for x in d["tickets"]] == [1, 2, 3]
    pa = d["tickets"][0]["patas"]
    assert pa[0]["texto"] == "total_games: Más de 22.5" and pa[1]["texto"].startswith("A. Jugador") and pa[0]["local"] == "Ana"
    assert d["tickets"][1]["patas"][0]["local"] == "Cádiz"
    libre = aplicar_acceso(inf, plus=False)["dias"][1]["tickets"]
    assert libre[0]["locked"] is False and libre[1]["locked"] is True and libre[2]["locked"] is False
    assert "patas" not in libre[1] and "cuota_total" not in libre[1]
    assert (libre[1]["cuota_min"], libre[1]["cuota_max"]) == (3.038, 3.162)      # su rango, no el de la regla nueva


def test_resumen_publico_v2_solo_cuenta_parlays_publicados_y_liquidados():
    from qf.publish.parley_v2_datos import resumen_publico_v2
    info = {"dias": [
        {"tickets": [
            {"escalon": 1, "estado": "publicado", "outcome": "ganado", "factor_pago": 2.06, "prob_total": 0.48},
            {"escalon": 3, "estado": "publicado", "outcome": "perdido", "factor_pago": 0.0, "prob_total": 0.12},
            {"escalon": 2, "locked": True},
            {"escalon": 4, "estado": "publicado", "outcome": None},
            {"escalon": 0, "estado": "solo_referencia", "outcome": "ganado", "factor_pago": 1.73, "prob_total": None},
            {"escalon": 1, "estado": "abstencion", "outcome": "perdido", "factor_pago": 0.0},
        ]}]}
    r = resumen_publico_v2(info)
    assert r["total"] == {"n": 2, "aciertos": 1, "prob_media": 30.0, "acierto_real": 50.0,
                          "unidades": 0.06, "roi": 3.0}
    assert set(r["por_escalon"]) == {"1", "3"} and r["por_escalon"]["3"]["roi"] == -100.0
    assert resumen_publico_v2({"dias": []})["total"]["n"] == 0


def test_cambiar_de_regla_no_borra_las_perdidas_del_total():
    viejo = {"escalon": 4, "estrategia": "parley_objetivo", "estado": "publicado", "outcome": "perdido", "factor_pago": 0.0}
    nuevo = {"escalon": 1, "estrategia": "parley_probabilidad", "estado": "publicado", "outcome": "ganado", "factor_pago": 1.4}
    r = pd_.resumen_publico_v2({"estrategia": "parley_probabilidad", "dias": [{"tickets": [viejo, viejo, nuevo]}]})
    assert (r["total"]["n"], r["vigente"]["n"], r["anterior"]["n"]) == (3, 1, 2)
    assert r["total"]["aciertos"] == 1 and set(r["por_escalon"]) == {"1"}
