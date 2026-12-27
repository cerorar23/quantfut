"""Qué avisos salen, a qué hora local y para quién (`comercial/avisos_push.py`), sin base de datos."""
from datetime import date, datetime, timedelta, timezone

import pytest

from qf.api import mobile, rewards
from qf.api.mensajes import IDIOMAS
from qf.comercial import avisos_push as av
from qf.comercial import firebase_notificaciones as fn
from qf.publish import parley_v2_datos

UTC = timezone.utc
AHORA = datetime(2026, 12, 28, 9, 10, tzinfo=UTC)          # 03:10 en México, recién sellado
HOY = AHORA.date()
GRATIS = {"account_id": 1, "timezone": "America/Mexico_City", "promo": False, "vip": False}
VIP = {**GRATIS, "account_id": 2, "vip": True}


def _fila(i, inicio, prob=.9, outcome=None, dia=HOY):
    return {"match_id": f"en.1:2627:a-b:{i}", "pick_key": str(i), "kickoff_utc": inicio, "local": "Arsenal",
            "visitante": "Leeds", "market": "totals", "selection": "over", "line": 1.5, "prob": prob, "ref_price": 1.2,
            "batch_date": dia, "chain_sha256": "x", "outcome": outcome}


@pytest.fixture
def lote(monkeypatch):
    filas = []
    monkeypatch.setattr(mobile, "features", lambda: {"alta_probabilidad": {"enabled": True}})
    monkeypatch.setattr(mobile, "high_rows", lambda: filas)
    monkeypatch.setattr(mobile, "allocations", lambda f, s: {"1", "2"})
    monkeypatch.setattr(mobile, "cap_free", lambda f, libres, ahora: libres)
    monkeypatch.setattr(av, "query", lambda sql, params=(): [{"created_at": AHORA}])
    return filas


@pytest.mark.parametrize("mercado,seleccion,linea,es,en", [
    ("h2h", "home", None, "Gana Lille", "Lille to win"), ("double_chance", "X2", None, "Lens o empate", "Lens or draw"),
    ("totals", "under", 4.5, "Menos de 4,5 goles", "Under 4.5 goals"),
    ("team_totals_away", "over", .5, "Marca Lens", "Lens to score"),
    ("corners_home", "over", 3.5, "Más de 3,5 córners de Lille", "Lille: over 3.5 corners"),
    ("spreads", "away", 1.5, "Lens +1,5 (hándicap)", "Lens +1.5 (handicap)"),
    ("spreads", "home", 0, "Gana Lille (empate devuelve)", "Lille to win (draw refunds)"),
])
def test_pronostico_en_los_seis_idiomas(mercado, seleccion, linea, es, en):
    t = av.texto_pick({"market": mercado, "selection": seleccion, "line": linea, "local": "Lille", "visitante": "Lens"})
    assert (t["es"], t["en"]) == (es, en) and set(t) == set(IDIOMAS) and all(t.values())
    assert av.texto_pick({"market": "tarjetas", "selection": "over", "line": 3.5, "local": "A", "visitante": "B"}) is None


def test_pick_gratis_a_las_ocho_locales_y_solo_si_no_ha_empezado(lote):
    lote += [_fila(1, AHORA + timedelta(hours=3), .94), _fila(2, AHORA + timedelta(hours=9), .9),
             _fila(3, AHORA + timedelta(hours=9), .95)]
    pick, vip = av.pick_y_vip(AHORA, [GRATIS, VIP])
    # El 1 es el mejor gratis, pero a las 08:00 de México (14:00 UTC) ya habrá empezado; el 3 es VIP.
    assert (pick["kind"], pick["match_id"], pick["enviar_en"]) == ("pick_gratis", "en.1:2627:a-b:2",
                                                                  datetime(2026, 12, 28, 14, tzinfo=UTC))
    fn._validar(pick["kind"], pick["params"], pick["sport"])
    assert fn._MATCH.fullmatch(pick["match_id"]) and "1,2" not in str(pick["params"].values())
    assert (vip["kind"], vip["params"], vip["match_id"]) == ("vip_listos", {"n": 2}, None)


def test_hora_del_lote_en_cualquier_zona():
    def h(ahora, zona, kind="resumen_resultados", **k):
        return av.hora_de_envio(ahora, zona, kind, HOY, **k)
    assert h(AHORA, "Pacific/Honolulu") == datetime(2026, 12, 29, 6, 30, tzinfo=UTC)      # allí aún es el 27
    tarde = datetime(2026, 12, 29, 7, tzinfo=UTC)                                      # México ya pasó las 20:30 del 28
    assert h(tarde, "America/Mexico_City") == tarde
    assert h(AHORA, None, limite=AHORA + timedelta(hours=1)) == AHORA + timedelta(hours=1)


def test_parley_solo_da_cifras_del_gratis_y_llega_antes_del_partido(monkeypatch):
    def t(escalon, horas):
        return {"escalon": escalon, "outcome": None, "prob_total": .6695,
                "patas": [{"kickoff_utc": AHORA + timedelta(hours=horas)}, {"kickoff_utc": AHORA + timedelta(hours=20)}]}
    informe = {"activo": True, "reglas": {}, "dias": [{"dia": HOY, "ambito": "diario", "tickets": [t(1, 7), t(2, 9)]}]}
    monkeypatch.setattr(parley_v2_datos, "informe_publico_v2", lambda dias=30: informe)
    aviso, = av.parley(AHORA, [GRATIS])
    # 12:00 de México son las 18:00 UTC; el primer partido es a las 16:10, así que sale a las 15:10.
    assert aviso["enviar_en"] == AHORA + timedelta(hours=6) and aviso["params"] == {"patas": 2, "prob": 67}
    informe["dias"][0]["tickets"] = [t(1, 7)]                                         # uno solo es VIP
    assert av.parley(AHORA, [GRATIS]) == []


def test_escalera_escalon_y_resultado(monkeypatch):
    paso = {"paso": 3, "outcome": None, "batch_date": HOY, "kickoff_utc": AHORA + timedelta(hours=12)}
    monkeypatch.setattr(mobile, "ladder", lambda: {"actuales": [{"reto_id": 9, "pasos": [paso]}]})
    monkeypatch.setattr(av, "query", lambda sql, params=(): [
        {"pick_key": "9:2", "outcome": "loss", "settled_at": AHORA - timedelta(hours=1)}])
    nuevo, resultado = av.escalera(AHORA, [GRATIS])
    assert nuevo["params"] == {"escalon": 3} and nuevo["enviar_en"] == datetime(2026, 12, 28, 16, 30, tzinfo=UTC)
    assert resultado["params"] == {"anterior": 2, "resultado": "fallo"} and nuevo["event_key"] != resultado["event_key"]


def test_resultados_solo_con_el_lote_resuelto_y_tambien_si_fue_mal_dia(lote):
    noche = datetime(2026, 12, 28, 23, tzinfo=UTC)
    lote += [_fila(1, AHORA, outcome="loss"), _fila(2, AHORA, outcome="loss"), _fila(3, AHORA)]
    assert av.resultados(noche, [GRATIS]) == []
    lote[2]["outcome"] = "void"
    aviso, = av.resultados(noche, [GRATIS])
    assert aviso["params"] == {"aciertos": 0, "total": 2}
    assert aviso["enviar_en"] == datetime(2026, 12, 29, 2, 30, tzinfo=UTC) < aviso["expires_at"]


def test_lo_resuelto_de_madrugada_no_se_junta_con_el_pick():
    for hora in (datetime(2026, 12, 29, 5, tzinfo=UTC), datetime(2026, 12, 29, 12, tzinfo=UTC)):   # 23:00 y 06:00
        assert av.sin_despertar(hora, "America/Mexico_City") == datetime(2026, 12, 29, 15, 30, tzinfo=UTC)
    tarde = datetime(2026, 12, 29, 2, 30, tzinfo=UTC)
    assert av.sin_despertar(tarde, "America/Mexico_City") == tarde


def test_inicio_solo_a_quien_lo_desbloqueo(lote, monkeypatch):
    lote += [_fila(1, AHORA + timedelta(minutes=30)), _fila(2, AHORA + timedelta(hours=2))]
    pedidos = []
    monkeypatch.setattr(av, "query", lambda sql, params=(): pedidos.append(params) or [{"account_id": 1, "pick_key": "1"}])
    aviso, = av.inicio_partido(AHORA, [GRATIS, VIP])
    assert pedidos == [([1, 2], ["1"])] and aviso["account_id"] == 1 and aviso["params"]["minutos"] == 30


def test_monedas_exige_consentimiento_y_no_marcada(monkeypatch):
    siete = datetime(2026, 12, 29, 1, 5, tzinfo=UTC)                                   # 19:05 en México
    monkeypatch.setattr(rewards, "settings", lambda: {"enabled": True, "attendance_enabled": True, "attendance_coins": [5, 7, 9]})
    monkeypatch.setattr(av, "query", lambda sql, params=(): [{"last_attendance": date(2026, 12, 28), "streak": 1}])
    assert av.monedas(siete, [GRATIS]) == []
    aviso, = av.monedas(siete, [{**GRATIS, "promo": True}])
    assert aviso["params"] == {"monedas": 7}
    assert av.monedas(siete - timedelta(hours=2), [{**GRATIS, "promo": True}]) == []
    monkeypatch.setattr(av, "query", lambda sql, params=(): [{"last_attendance": date(2026, 12, 29), "streak": 2}])
    assert av.monedas(siete, [{**GRATIS, "promo": True}]) == []


def test_un_dia_completo_no_pasa_del_tope():
    tipos = {"pick_gratis": 1, "escalera": 2, "parley": 1, "resumen_resultados": 1, "recordatorio_monedas": 1}
    assert sum(tipos.values()) < fn.TOPE_DIARIO                                      # queda sitio para partidos


def test_un_tipo_roto_no_quita_los_demas(monkeypatch):
    def roto(ahora, cuentas):
        raise RuntimeError("x")
    monkeypatch.setattr(av, "PRODUCTORES", (roto, lambda ahora, cuentas: [
        av._aviso(c, "vip_listos", "d", AHORA, AHORA, {"n": 3}) for c in cuentas]))
    out = av.producir(AHORA, simular=True, cuentas=[VIP])
    assert out["avisos"] == {"vip_listos": 1} and out["fallos"] == ["roto: RuntimeError"]
