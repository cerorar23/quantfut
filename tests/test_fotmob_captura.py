import gzip
import io
import json
import urllib.error
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest

from qf.ingest import fotmob_captura as fc

KICKOFF = datetime(2026, 10, 19, 19, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def no_network_for_mas_discovery(monkeypatch):
    monkeypatch.setattr(fc.Cliente, "_descubrir_mas", lambda self, forzar=False: None)


def _previo():
    def equipo(coach, base, bajas):
        return {"formation": "4-2-3-1", "totalStarterMarketValue": 200_000_000, "coach": {"id": 1, "name": coach},
                "starters": [{"id": base + i, "name": f"J{i}", "positionId": 11, "marketValue": 1_000_000}
                             for i in range(11)],
                "unavailable": [{"id": base + 90 + i, "name": f"B{i}", "marketValue": 5_000_000,
                                 "unavailability": {"injuryId": 7, "type": "injury", "expectedReturn": "Doubtful"}}
                                for i in range(bajas)]}
    return {"general": {"matchId": "5795484", "started": False, "finished": False},
            "content": {"lineup": {"lineupType": "predicted", "homeTeam": equipo("De Zerbi", 100, 2),
                                   "awayTeam": equipo("Lampard", 200, 1)},
                        "weather": {"temperature": 12, "windSpeed": 2, "relativeHumidity": 81, "precipChance": 7,
                                    "precipitation": 0, "cloudCover": 88, "apiUsed": "forecast",
                                    "lastUpdated": "2026-10-18T13:00:04Z"}}}


def test_ventanas_de_captura():
    assert fc.ventana_de(1440) == "dia" and fc.ventana_de(1000) == "dia"
    assert fc.ventana_de(200) == "horas"
    assert fc.ventana_de(70) == "final" and fc.ventana_de(50) == "final"
    assert fc.ventana_de(40) == "cierre" and fc.ventana_de(25) == "cierre"
    for fuera in (10, 24.9, 46, 49.9, 76, 149, 301, 899, 1561):
        assert fc.ventana_de(fuera) is None


def test_ventana_tarde_se_solapa_con_cierre_y_se_toma_la_primera_pendiente():
    assert fc.ventanas_de(30) == ["cierre", "tarde"] and fc.ventanas_de(40) == ["cierre"]
    assert fc.ventanas_de(33) == ["cierre", "tarde"] and fc.ventanas_de(24) == []
    assert fc.ventana_de(30) == "cierre"


class _Filas:
    def __init__(self, filas):
        self.filas = filas

    def fetchall(self):
        return self.filas

    def fetchone(self):
        return self.filas[0] if self.filas else None


def test_candidatos_toma_cierre_y_despues_tarde():
    from datetime import datetime, timedelta, timezone
    ahora = datetime(2026, 10, 20, 12, 0, tzinfo=timezone.utc)
    partido = {"match_id": "m1", "kickoff_utc": ahora + timedelta(minutes=30), "fotmob_match_id": "1", "mins": 30.0}
    hechas = set()

    class C:
        def execute(self, sql, params=None):
            if "FROM matches" in sql:
                return _Filas([partido])
            return _Filas([(1,)] if (params[0], params[1]) in hechas else [])

    assert [x["ventana"] for x in fc.candidatos_previos(C(), ahora)] == ["cierre"]
    hechas.add(("m1", "cierre"))
    assert [x["ventana"] for x in fc.candidatos_previos(C(), ahora)] == ["tarde"]
    hechas.add(("m1", "tarde"))
    assert fc.candidatos_previos(C(), ahora) == []


def test_datos_previo_conserva_pronostico_alineacion_y_bajas():
    d = fc.datos_previo(_previo(), KICKOFF)
    assert d["tipo_alineacion"] == "predicted" and d["clima_api"] == "forecast"
    assert d["clima_prob_precipitacion"] == 7.0 and d["clima_precipitacion"] == 0.0   # 0 es un dato real
    assert d["entrenador_local"] == "De Zerbi" and d["valor_xi_visita"] == 200_000_000
    assert len([j for j in d["jugadores"] if j["titular"]]) == 22
    assert sorted((b["side"], b["jugador_id"]) for b in d["bajas"]) == [("away", 290), ("home", 190), ("home", 191)]
    assert d["clima_actualizado"].isoformat().startswith("2026-10-18T13:00:04")


def test_datos_previo_sin_clima_ni_alineacion_deja_none():
    d = fc.datos_previo({"general": {"matchId": "1"}, "content": {}}, KICKOFF)
    assert d["clima_temperatura_c"] is None and d["clima_prob_precipitacion"] is None
    assert d["tipo_alineacion"] is None and d["jugadores"] == [] and d["bajas"] == []


def test_validar_exige_el_mismo_id():
    assert fc._validar({"general": {"matchId": "5795484"}}, "5795484")
    assert not fc._validar({"general": {"matchId": "999"}}, "5795484")
    assert not fc._validar({}, "5795484")


def _http_error(codigo, cuerpo=b"", headers=None):
    return urllib.error.HTTPError("https://x", codigo, "err", headers or {}, io.BytesIO(cuerpo))


@pytest.mark.parametrize("codigo", [401, 403, 429])
def test_un_bloqueo_detiene_la_captura_sin_reintentar(codigo):
    cli = fc.Cliente(espera_s=0)
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=_http_error(codigo)) as op:
        with pytest.raises(fc.AccesoDenegado):
            cli.get("matchDetails", {"matchId": 1})
    assert op.call_count == 1          # nada de insistir contra un bloqueo


def test_un_404_no_es_un_bloqueo():
    cli = fc.Cliente(espera_s=0)
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=_http_error(404)) as op:
        with pytest.raises(urllib.error.HTTPError):
            cli.get("matchDetails", {"matchId": 1})
    assert op.call_count == 1


class _Resp:
    headers = {"Content-Encoding": "gzip"}

    def __init__(self, cuerpo):
        self.cuerpo = gzip.compress(json.dumps(cuerpo).encode())

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.cuerpo


def test_respuesta_valida_incluye_el_original_para_guardarlo():
    cli = fc.Cliente(espera_s=0)
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", return_value=_Resp({"general": {"matchId": "5"}})):
        d = cli.get("matchDetails", {"matchId": 5})
    assert json.loads(d["__raw__"])["general"]["matchId"] == "5"


def test_firma_mas_usa_md5_del_json_mas_secreto(monkeypatch):
    import base64
    import hashlib
    cli = fc.Cliente(espera_s=0)
    monkeypatch.setattr(cli, "_descubrir_mas", lambda forzar=False: ("production:abc1234", "1700000000000", "s" * 64))
    header = cli._cabecera_mas("https://www.fotmob.com/api/data/matchDetails?matchId=4")
    firmado = json.loads(base64.b64decode(header))
    cuerpo = firmado["body"]
    serializado = json.dumps(cuerpo, separators=(",", ":"), ensure_ascii=False)
    assert cuerpo["url"] == "/api/data/matchDetails?matchId=4"
    assert firmado["signature"] == hashlib.md5((serializado + "s" * 64).encode()).hexdigest().upper()


def test_x_mas_rechazado_recarga_constantes_y_reintenta_una_vez(monkeypatch):
    monkeypatch.delenv("ZENROWS_API_KEY", raising=False)
    cli = fc.Cliente(espera_s=0)
    constantes = iter([("production:old1234", "1700000000000", "a" * 64),
                       ("production:new1234", "1800000000000", "b" * 64),
                       ("production:new1234", "1800000000000", "b" * 64)])
    monkeypatch.setattr(cli, "_descubrir_mas", lambda forzar=False: next(constantes))
    error = _http_error(401, b"", {"x-mas-rejected": "bad-signature"})
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen",
               side_effect=[error, _Resp({"general": {"matchId": "5"}})]) as op:
        cli.get("matchDetails", {"matchId": 5})
    primera, segunda = [llamada.args[0].get_header("X-mas") for llamada in op.call_args_list]
    assert primera != segunda and cli.mas_rejections == 1 and cli.mas_signed == 2


class _PasePrueba:
    def __init__(self, valor="3.1797347940.s.abcdefghijklmnop.abcdef", vence=None):
        from datetime import timedelta
        self.valor = valor
        self.vence = vence or datetime.now(timezone.utc) + timedelta(days=7)

    @property
    def cookie(self):
        return f"turnstile_verified={self.valor}"


class _ProveedorPase:
    def __init__(self, actual=None, nuevo=None, error=None):
        self.actual, self.nuevo, self.ultimo_error = actual, nuevo, error
        self.refrescos = []

    def vigente(self):
        return self.actual

    def refrescar(self, rechazado=None):
        self.refrescos.append(rechazado)
        self.ultimo_error = (self.ultimo_error or "no disponible") if self.nuevo is None else None
        return self.nuevo


def test_pase_vigente_se_envia_en_cookie_sin_respaldo():
    pase = _PasePrueba()
    cli = fc.Cliente(espera_s=0, pase=_ProveedorPase(actual=pase))
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen") as op:
        op.return_value = _Resp({"general": {"matchId": "5"}})
        cli.get("matchDetails", {"matchId": 5})
    req = op.call_args.args[0]
    assert req.get_header("Cookie") == pase.cookie
    assert op.call_count == 1 and cli.pase_fallos == 0


def test_turnstile_refresca_una_vez_reintenta_y_no_usa_zenrows(monkeypatch, tmp_path):
    monkeypatch.delenv("ZENROWS_API_KEY", raising=False)
    viejo, nuevo = _PasePrueba(), _PasePrueba("3.1797347940.s.zyxwvutsrqponmlk.abcdef")
    proveedor = _ProveedorPase(actual=viejo, nuevo=nuevo)
    cli = fc.Cliente(espera_s=0, pase=proveedor)
    respuestas = [_http_error(403, b'{"code":"TURNSTILE_SILENT"}'), _Resp({"general": {"matchId": "5"}})]
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=respuestas) as op:
        cli.get("matchDetails", {"matchId": 5})
    assert op.call_count == 2 and len(proveedor.refrescos) == 1
    assert op.call_args_list[0].args[0].get_header("Cookie") == viejo.cookie
    assert op.call_args_list[1].args[0].get_header("Cookie") == nuevo.cookie
    assert cli.pase_rechazos == 1 and cli.pase_refrescos == 1 and cli.pase_fallos == 0


def test_refresco_imposible_usa_zenrows_una_vez_y_lo_registra(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    cli._pase = _ProveedorPase(error="camoufox_no_instalado")
    respuesta = _ZResp({"general": {"matchId": "5"}})
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen",
               side_effect=[_http_error(403, b'{"code":"TURNSTILE_SILENT"}'), respuesta]) as op:
        datos = cli.get("matchDetails", {"matchId": 5})
    assert datos["__via__"] == "zenrows" and op.call_count == 2
    assert cli.pase_rechazos == 1 and cli.pase_refrescos == 0 and cli.pase_fallos == 1
    assert cli.pase_ultimo_error == "camoufox_no_instalado"


def test_rechazo_del_pase_y_refresco_fallido_se_clasifica_como_ban(monkeypatch, tmp_path):
    monkeypatch.delenv("ZENROWS_API_KEY", raising=False)
    pase = _PasePrueba()
    cli = fc.Cliente(espera_s=0, pase=_ProveedorPase(actual=pase, error="sin memoria"))
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen",
               side_effect=[_http_error(403, b'{"code":"TURNSTILE_SILENT"}') for _ in range(3)]) as op:
        for partido in (5, 6, 7):
            with pytest.raises(fc.AccesoDenegado, match="TURNSTILE_SILENT"):
                cli.get("matchDetails", {"matchId": partido})
    assert op.call_count == 3 and cli.pase_fallos == 3 and cli.pase_rechazos == 3


# --- respaldo con ZenRows ante un bloqueo de FotMob (28-oct-2026) -------------------------------

class _ZResp:
    """Respuesta de ZenRows: JSON sin comprimir y el coste de la petición en la cabecera."""
    def __init__(self, cuerpo, coste="1"):
        self.cuerpo, self.headers = json.dumps(cuerpo).encode(), {"X-Request-Cost": coste}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.cuerpo


def _con_zenrows(monkeypatch, tmp_path, **extra):
    monkeypatch.setenv("ZENROWS_API_KEY", "k" * 32)
    monkeypatch.setenv("FOTMOB_ZENROWS_ESTADO", str(tmp_path / "estado.json"))
    for k, v in extra.items():
        monkeypatch.setenv(k, str(v))
    return fc.Cliente(espera_s=0)


def _red(zenrows, directo=403):
    """urlopen simulado: FotMob directo da `directo`; ZenRows responde con lo que diga la lista `zenrows`."""
    llamadas = {"fotmob": [], "zenrows": []}

    def urlopen(req, timeout=0):
        url = req.full_url
        if "api.zenrows.com" in url:
            llamadas["zenrows"].append(url)
            r = zenrows.pop(0)
            if isinstance(r, Exception):
                raise r
            return r
        llamadas["fotmob"].append(url)
        raise _http_error(directo)
    return urlopen, llamadas


def test_un_bloqueo_se_resuelve_por_zenrows_basico_si_hay_clave(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    red, llamadas = _red([_ZResp({"general": {"matchId": "5"}})])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        d = cli.get("matchDetails", {"matchId": 5})
    assert d["__via__"] == "zenrows" and json.loads(d["__raw__"])["general"]["matchId"] == "5"
    assert len(llamadas["zenrows"]) == 1 and "premium_proxy" not in llamadas["zenrows"][0]
    assert "fotmob.com%2Fapi%2Fdata%2FmatchDetails" in llamadas["zenrows"][0]


def test_zenrows_escala_a_proxy_premium_si_el_basico_falla(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    red, llamadas = _red([_http_error(422), _ZResp({"general": {"matchId": "5"}}, coste="10")])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        d = cli.get("matchDetails", {"matchId": 5})
    assert d["__via__"] == "zenrows"
    assert "premium_proxy" not in llamadas["zenrows"][0] and "premium_proxy=true" in llamadas["zenrows"][1]


def test_tras_un_bloqueo_no_se_insiste_en_directo_durante_la_pausa(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    red, llamadas = _red([_ZResp({"general": {}}), _ZResp({"general": {}})])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        cli.get("matchDetails", {"matchId": 5})
        fc.Cliente(espera_s=0).get("matchDetails", {"matchId": 6})     # otra pasada del cron: el estado persiste
    assert len(llamadas["fotmob"]) == 1 and len(llamadas["zenrows"]) == 2


def test_el_tope_diario_de_creditos_de_zenrows_vuelve_a_ser_un_bloqueo(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path, FOTMOB_ZENROWS_MAX_DIA=1)
    # ZenRows informa el coste en dólares (0,001 = 1 crédito): contar 0 dejaría el tope sin efecto.
    red, llamadas = _red([_ZResp({"general": {}}, coste="0.001"), _ZResp({"general": {}})])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        cli.get("matchDetails", {"matchId": 5})                          # gasta el crédito del día
        with pytest.raises(fc.AccesoDenegado):
            cli.get("matchDetails", {"matchId": 6})
    assert len(llamadas["zenrows"]) == 1


def test_si_zenrows_tampoco_responde_es_un_bloqueo_y_la_clave_no_se_filtra(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    red, _ = _red([_http_error(422), _http_error(422)])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        with pytest.raises(fc.AccesoDenegado) as exc:
            cli.get("matchDetails", {"matchId": 5})
    assert "k" * 32 not in str(exc.value)


def test_un_429_es_limite_de_ritmo_y_no_se_esquiva_con_zenrows(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path)
    red, llamadas = _red([], directo=429)
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        with pytest.raises(fc.AccesoDenegado):
            cli.get("matchDetails", {"matchId": 5})
    assert llamadas["zenrows"] == [] and len(llamadas["fotmob"]) == 1


def test_zenrows_apagado_por_configuracion_no_se_usa(monkeypatch, tmp_path):
    cli = _con_zenrows(monkeypatch, tmp_path, FOTMOB_ZENROWS="0")
    red, llamadas = _red([])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        with pytest.raises(fc.AccesoDenegado):
            cli.get("matchDetails", {"matchId": 5})
    assert llamadas["zenrows"] == []


def test_correr_pasa_las_opciones_de_relleno_y_respeta_el_enfriamiento():
    from unittest.mock import MagicMock, patch

    c = MagicMock()
    with patch.object(fc, "en_enfriamiento", return_value=False), \
            patch.object(fc, "capturar_posteriores", return_value={"guardados": 0}) as f, \
            patch.object(fc, "_log"):
        fc.correr(c, "posteriores", cli=object(), dias_atras=20, maximo=500)
    assert f.call_args.kwargs == {"dias_atras": 20, "maximo": 500}
    with patch.object(fc, "en_enfriamiento", return_value=True), \
            patch.object(fc, "capturar_posteriores") as f:
        assert "omitido" in fc.correr(c, "posteriores", cli=object())
    f.assert_not_called()


class _Refresco:
    """Conexión falsa de `refrescar_xg`: devuelve los candidatos y anota cada consulta."""

    def __init__(self, filas):
        self.filas, self.sql = filas, []

    def execute(self, sql, params=None):
        self.sql.append((" ".join(sql.split()), params))
        return _Filas(self.filas)

    def commit(self):
        pass


class _Cli:
    def __init__(self, payload):
        self.payload, self.pedidos = payload, []

    def get(self, endpoint, params):
        self.pedidos.append((endpoint, params))
        return self.payload


def test_refrescar_xg_pide_otra_pagina_a_quien_solo_tiene_una_temprana():
    c = _Refresco([{"match_id": "m1", "fotmob_match_id": "9"}])
    cli = _Cli({"general": {"matchId": "9", "finished": True}, "__raw__": b"{}"})
    with patch.object(fc, "_guardar_original", return_value=(1, KICKOFF)) as g:
        r = fc.refrescar_xg(c, cli)
    assert r == {"candidatos": 1, "guardados": 1, "descartados": 0}
    assert cli.pedidos == [("matchDetails", {"matchId": "9"})]
    assert g.call_args.args[1:4] == ("m1", "9", "posterior")       # otra página original; fotmob_partido no se toca
    sql, params = c.sql[0]
    assert "home_xg IS NULL" in sql and "capturado_en >= m.kickoff_utc + %s * interval '1 hour'" in sql
    assert params[2] == fc.XG_MIN_HORAS == 20.0


def test_refrescar_xg_descarta_la_pagina_de_otro_partido_o_sin_terminar():
    c = _Refresco([{"match_id": "m1", "fotmob_match_id": "9"}, {"match_id": "m2", "fotmob_match_id": "10"}])
    cli = _Cli({"general": {"matchId": "9", "finished": False}, "__raw__": b"{}"})
    with patch.object(fc, "_guardar_original") as g:
        r = fc.refrescar_xg(c, cli)
    assert r["guardados"] == 0 and r["descartados"] == 2
    g.assert_not_called()


def test_refrescar_xg_tambien_cubre_los_xg_guardados_antes_de_la_hora_minima():
    c = _Refresco([])
    fc.refrescar_xg(c, _Cli({}))
    sql, params = c.sql[0]
    assert "m.xg_recorded_at < m.kickoff_utc + %s * interval '1 hour'" in sql
    assert params[2] == params[3] == fc.XG_MIN_HORAS == 20.0


def _provisional(match_id, payload, original=(1.0, 0.5)):
    return {"match_id": match_id, "xg_source": "sofascore", "home_xg": original[0], "away_xg": original[1],
            "xg_recorded_at": KICKOFF, "capturado_en": KICKOFF, "payload_gz": gzip.compress(json.dumps(payload).encode())}


def test_revisar_xg_registra_el_corregido_junto_al_original_sin_tocar_matches():
    c = _Completar([_provisional("m1", _posterior(xg=(1.4, 0.6))), _provisional("m2", _posterior(xg=None))])
    r = fc.revisar_xg(c)
    assert r == {"candidatos": 2, "registrados": 1, "sin_xg": 1}
    insert = [(s, p) for s, p in c.escrituras if "INSERT INTO xg_corregido" in s]
    assert len(insert) == 1
    assert insert[0][1] == ("m1", 1.4, 0.6, KICKOFF, "sofascore", 1.0, 0.5, KICKOFF)
    assert not any(s.lstrip().startswith("UPDATE matches") for s, _ in c.escrituras)


def test_completar_solo_usa_paginas_tomadas_pasada_la_hora_minima():
    class Registra(_Completar):
        def execute(self, sql, params=None):
            if sql.lstrip().startswith("SELECT"):
                self.consulta = (" ".join(sql.split()), params)
            return super().execute(sql, params)
    c = Registra([_fila("m1", _posterior())])
    fc.completar(c)
    sql, params = c.consulta
    assert "o.capturado_en >= m.kickoff_utc + %s * interval '1 hour'" in sql
    assert params[-1] == 20.0


def test_correr_completar_registra_tambien_el_xg_corregido():
    from unittest.mock import MagicMock
    c = MagicMock()
    with patch.object(fc, "en_enfriamiento", return_value=False),             patch.object(fc, "completar", return_value={"completados": 0}),             patch.object(fc, "revisar_xg", return_value={"registrados": 3}), patch.object(fc, "_log"):
        res = fc.correr(c, "completar", cli=object())
    assert res["xg_corregido"] == {"registrados": 3}


def _posterior(goles=(2, 1), xg=(1.4, 0.6)):
    items = [{"key": "yellow_cards", "stats": [3, 1]}, {"key": "corners", "stats": [7, 2]}]
    if xg:
        items.append({"key": "expected_goals", "stats": list(xg)})
    return {"general": {"matchId": "9"},
            "header": {"teams": [{"score": goles[0]}, {"score": goles[1]}]},
            "content": {"stats": {"Periods": {"All": {"stats": [{"title": "Top", "stats": items}]}}}}}


class _Completar:
    """Conexión falsa: devuelve las filas pedidas y guarda cada escritura."""

    def __init__(self, filas):
        self.filas, self.escrituras = filas, []

    def execute(self, sql, params=None):
        if sql.lstrip().startswith("SELECT"):
            return _Filas(self.filas)
        self.escrituras.append((sql, params))

        class R:
            rowcount = 1
        return R()

    def transaction(self):
        from contextlib import nullcontext
        return nullcontext()

    def commit(self):
        pass


def _fila(match_id, payload, goles=(2, 1), **ya):
    from qf.ingest.archivo_a_matches import COLUMNAS_MATCHES
    fila = {k: None for k in COLUMNAS_MATCHES}
    fila.update(match_id=match_id, home_goals=goles[0], away_goals=goles[1], home_xg=None, away_xg=None,
                fotmob_match_id="9", capturado_en=KICKOFF, payload_gz=gzip.compress(json.dumps(payload).encode()))
    fila.update(ya)
    return fila


def test_completar_rellena_solo_lo_vacio_con_procedencia_y_xg_de_fotmob():
    c = _Completar([_fila("m1", _posterior(), home_corners=4, away_corners=2)])
    r = fc.completar(c)
    assert r["completados"] == 1 and r["con_xg"] == 1
    update = next(p for s, p in c.escrituras if "COALESCE" in s)
    assert update["home_yellow"] == 3 and update["away_yellow"] == 1
    assert "home_corners" not in update                         # ya tenía dato: no se toca
    xg = next(p for s, p in c.escrituras if "xg_source = 'fotmob'" in s)
    assert xg[:3] == (1.4, 0.6, KICKOFF)                        # hora real de captura de la página
    campos = {p[1] for s, p in c.escrituras if "matches_enriquecimiento" in s}
    assert campos == {"home_yellow", "away_yellow", "stats", "xg"}
    assert update["stats"].obj["home"] == {"amarillas": 3, "corners": 7, "xg": 1.4, "rojas": 0}


def test_completar_no_pisa_stats_de_otra_fuente():
    c = _Completar([_fila("m1", _posterior(), stats={"home": {"faltas": 9}, "away": {"faltas": 8}})])
    fc.completar(c)
    update = next(p for s, p in c.escrituras if "COALESCE" in s)
    assert "stats" not in update


def test_completar_no_aplica_con_marcador_distinto_ni_inventa_xg():
    c = _Completar([_fila("m1", _posterior(goles=(0, 0))), _fila("m2", _posterior(xg=None), home_xg=1.1, away_xg=0.3)])
    r = fc.completar(c)
    assert r["conflicto_marcador"] == 1 and r["con_xg"] == 0
    assert not any("xg_source" in s for s, _ in c.escrituras)
    assert all(p.get("match_id") != "m1" for s, p in c.escrituras if "COALESCE" in s)


def test_completar_espera_36_horas_desde_el_saque():
    c = _Completar([])
    vistos = []
    c.execute = lambda sql, params=None: vistos.append(params) or _Filas([])
    fc.completar(c)
    desde, hasta, horas_min_xg = vistos[0]
    assert horas_min_xg == 20.0
    assert (datetime.now(timezone.utc) - hasta).total_seconds() >= 36 * 3600 - 5


def test_estadisticas_no_esperan_ni_exigen_pagina_tardia():
    class Registra(_Completar):
        def execute(self, sql, params=None):
            if sql.lstrip().startswith("SELECT"):
                self.consulta = (" ".join(sql.split()), params)
            return super().execute(sql, params)
    c = Registra([])
    fc.completar_estadisticas(c)
    sql, params = c.consulta
    assert "interval '1 hour'" not in sql                       # sin el margen de XG_MIN_HORAS
    assert "home_xg IS NULL" not in sql                         # un xG vacío no hace candidato al partido
    desde, hasta = params
    assert (datetime.now(timezone.utc) - hasta).total_seconds() < 5


def test_estadisticas_rellenan_corners_y_tarjetas_de_una_pagina_reciente_sin_tocar_el_xg():
    c = _Completar([_fila("m1", _posterior(), home_yellow=3, away_yellow=1)])
    r = fc.completar_estadisticas(c)
    assert r["completados"] == 1
    update = next(p for s, p in c.escrituras if "COALESCE" in s)
    assert update["home_corners"] == 7 and update["away_corners"] == 2
    assert "home_yellow" not in update                          # ya tenía dato: no se toca
    assert not any("xg_source" in s for s, _ in c.escrituras)
    campos = {p[1] for s, p in c.escrituras if "matches_enriquecimiento" in s}
    assert "xg" not in campos and "home_corners" in campos


def test_estadisticas_no_aplican_con_marcador_distinto():
    c = _Completar([_fila("m1", _posterior(goles=(0, 0)))])
    r = fc.completar_estadisticas(c)
    assert r["conflicto_marcador"] == 1 and r["completados"] == 0
    assert not c.escrituras


def test_correr_completar_incluye_las_estadisticas():
    from unittest.mock import MagicMock
    c = MagicMock()
    with patch.object(fc, "en_enfriamiento", return_value=False),             patch.object(fc, "completar", return_value={"completados": 0}),             patch.object(fc, "revisar_xg", return_value={"registrados": 0}),             patch.object(fc, "completar_estadisticas", return_value={"completados": 5}), patch.object(fc, "_log"):
        res = fc.correr(c, "completar", cli=object())
    assert res["estadisticas"] == {"completados": 5}


def test_referencias_no_pide_competiciones_retiradas():
    from qf.league_policy import RETIRED_LEAGUES

    pedidas = []

    class Cli:
        def get(self, endpoint, params):
            pedidas.append(params["id"])
            return {"fixtures": {"allMatches": []}}

    class C:
        def execute(self, sql, params=None):
            return iter([])

        def commit(self):
            pass

    fc.actualizar_referencias(C(), Cli())
    retiradas = {fc.COMPETITIONS[l][0] for l in RETIRED_LEAGUES if l in fc.COMPETITIONS}
    assert pedidas and not retiradas & set(pedidas)


def test_completar_no_depende_del_enfriamiento_porque_no_pide_nada():
    from unittest.mock import MagicMock

    with patch.object(fc, "en_enfriamiento", return_value=True), \
            patch.object(fc, "completar", return_value={"completados": 0}) as f,             patch.object(fc, "revisar_xg", return_value={}), patch.object(fc, "_log"):
        assert fc.correr(MagicMock(), "completar", cli=object())["completados"] == 0
    f.assert_called_once()


def _final(razon="FT", local=8226, visita=9748, goles=(3, 0)):
    return {"general": {"matchId": "6112350", "finished": True},
            "header": {"status": {"finished": True, "cancelled": False, "awarded": False, "reason": {"short": razon}},
                       "teams": [{"id": local, "score": goles[0]}, {"id": visita, "score": goles[1]}]},
            "content": {"stats": {"Periods": {"All": {"stats": [{"title": "Top", "stats": [
                {"key": "corners", "stats": [6, 4]}]}]}}}}}


class _Huerfanos:
    """Conexión falsa para el respaldo de resultados."""

    def __init__(self):
        from qf.ingest.archivo_a_matches import COLUMNAS_MATCHES
        self.escrituras = []
        self.partido = {"match_id": "eu.uel:hoffenheim-lyon", "kickoff_utc": KICKOFF, "home_team_id": 61452,
                        "away_team_id": 68872, "fotmob_match_id": "6112350"}
        self.actual = {k: None for k in COLUMNAS_MATCHES}
        self.actual.update(match_id="eu.uel:hoffenheim-lyon", home_goals=3, away_goals=0, home_xg=None, away_xg=None)

    def execute(self, sql, params=None):
        if "JOIN fotmob_referencia" in sql:
            return _Filas([self.partido])
        if "FROM fotmob_equipo" in sql:
            return _Filas([{"fotmob_team_id": 8226, "team_id": 61452}, {"fotmob_team_id": 9748, "team_id": 68872}])
        if "INSERT INTO fotmob_original" in sql:
            return _Filas([{"id": 1, "capturado_en": KICKOFF}])
        if sql.lstrip().startswith("SELECT m.match_id, m.home_goals"):
            return _Filas([self.actual])
        self.escrituras.append((sql, params))

        class R:
            rowcount = 1
        return R()

    def cursor(self):
        from contextlib import nullcontext
        return nullcontext(None)

    def transaction(self):
        from contextlib import nullcontext
        return nullcontext()

    def commit(self):
        pass


def _cli(payload):
    class Cli:
        def get(self, endpoint, params):
            return {**payload, "__raw__": json.dumps(payload).encode()}
    return Cli()


def test_resultados_cierra_con_fotmob_y_liquida():
    c = _Huerfanos()
    with patch.object(fc.fm, "insertar"), patch("qf.eval.clv.settle_pending", return_value={"picks": 1}) as liq, \
            patch("qf.ingest.salud.record_health"):
        r = fc.cerrar_huerfanos(c, _cli(_final()))
    assert r["cerrados"] == 1 and r["settled"] == {"picks": 1}
    cierre = next(p for s, p in c.escrituras if "status = 'finished'" in s)
    assert cierre[:3] == (3, 0, "6112350")
    liq.assert_called_once()
    corners = next(p for s, p in c.escrituras if "COALESCE" in s)
    assert (corners["home_corners"], corners["away_corners"]) == (6, 4)


@pytest.mark.parametrize("payload,motivo", [(_final(razon="AET"), "abiertos"), (_final(razon="Pen"), "abiertos"),
                                            (_final(local=9748, visita=8226), "equipos_distintos")])
def test_resultados_no_cierra_prorroga_penaltis_ni_equipos_cambiados(payload, motivo):
    c = _Huerfanos()
    with patch.object(fc.fm, "insertar"), patch("qf.eval.clv.settle_pending") as liq, \
            patch("qf.ingest.salud.record_health"):
        r = fc.cerrar_huerfanos(c, _cli(payload))
    assert r[motivo] == 1 and r["cerrados"] == 0
    assert not any("status = 'finished'" in s for s, _ in c.escrituras)
    liq.assert_not_called()


def test_marcador_final_rechaza_valores_raros():
    assert fc._marcador_final(_final()) == (3, 0)
    assert fc._marcador_final(_final(goles=(True, 0))) is None
    assert fc._marcador_final(_final(goles=("3", 0))) is None
    p = _final()
    p["header"]["status"]["cancelled"] = True
    assert fc._marcador_final(p) is None


# --- respaldo con Scrape.do (17-dic-2026): FotMob exige Turnstile y ZenRows ya no pasa ----------

def _con_scrapedo(monkeypatch, tmp_path, **extra):
    monkeypatch.setenv("SCRAPEDO_API_KEY", "s" * 32)
    cli = _con_zenrows(monkeypatch, tmp_path, **extra)
    cli.respaldo_pago = True
    return cli


def _red_pago(scrapedo):
    llamadas = []

    def urlopen(req, timeout=0):
        url = req.full_url
        if "api.scrape.do" in url:
            llamadas.append(url)
            r = scrapedo.pop(0)
            if isinstance(r, Exception):
                raise r
            return r
        raise _http_error(422 if "api.zenrows.com" in url else 403)
    return urlopen, llamadas


def test_scrapedo_entra_con_proxy_premium_cuando_zenrows_falla(monkeypatch, tmp_path):
    cli = _con_scrapedo(monkeypatch, tmp_path)
    red, llamadas = _red_pago([_ZResp({"general": {"matchId": "5"}}, coste="10")])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        d = cli.get("matchDetails", {"matchId": 5})
    assert d["__via__"] == "scrapedo" and json.loads(d["__raw__"])["general"]["matchId"] == "5"
    assert len(llamadas) == 1 and "super=true" in llamadas[0]


def test_scrapedo_solo_se_gasta_si_la_accion_lo_pide(monkeypatch, tmp_path):
    cli = _con_scrapedo(monkeypatch, tmp_path)
    cli.respaldo_pago = False
    red, llamadas = _red_pago([])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        with pytest.raises(fc.AccesoDenegado):
            cli.get("matchDetails", {"matchId": 5})
    assert llamadas == []


def test_el_tope_diario_de_scrapedo_no_es_un_bloqueo(monkeypatch, tmp_path):
    cli = _con_scrapedo(monkeypatch, tmp_path, FOTMOB_SCRAPEDO_MAX_DIA=10)
    red, llamadas = _red_pago([_ZResp({"general": {}}, coste="10")])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        cli.get("matchDetails", {"matchId": 5})
        with pytest.raises(fc.SinCupo):
            cli.get("matchDetails", {"matchId": 6})
    assert len(llamadas) == 1


def test_si_scrapedo_tambien_falla_es_un_bloqueo_sin_filtrar_la_clave(monkeypatch, tmp_path):
    cli = _con_scrapedo(monkeypatch, tmp_path)
    red, llamadas = _red_pago([_http_error(502), _http_error(502)])
    with patch("qf.ingest.fotmob_captura.urllib.request.urlopen", side_effect=red):
        with pytest.raises(fc.AccesoDenegado) as exc:
            cli.get("matchDetails", {"matchId": 5})
    assert "s" * 32 not in str(exc.value) and len(llamadas) == 2


def test_correr_con_el_cupo_agotado_no_registra_denegacion():
    from unittest.mock import MagicMock
    with patch.object(fc, "en_enfriamiento", return_value=False), \
            patch.object(fc, "capturar_posteriores", side_effect=fc.SinCupo("tope")), \
            patch.object(fc, "_log") as log:
        r = fc.correr(MagicMock(), "posteriores", cli=object())
    assert r == {"tope_diario": "tope"}
    assert not log.call_args.kwargs.get("denegado")


def test_solo_posteriores_usa_el_respaldo_de_pago_y_no_le_frenan_otras_denegaciones(monkeypatch, tmp_path):
    from unittest.mock import MagicMock
    cli = _con_scrapedo(monkeypatch, tmp_path)
    cli.respaldo_pago = False
    visto = []
    with patch.object(fc, "en_enfriamiento", return_value=False) as frio, patch.object(fc, "_log"), \
            patch.object(fc, "capturar_posteriores", side_effect=lambda c, k: visto.append(k.respaldo_pago) or {}), \
            patch.object(fc, "capturar_previos", side_effect=lambda c, k: visto.append(k.respaldo_pago) or {}):
        fc.correr(MagicMock(), "posteriores", cli=cli)
        fc.correr(MagicMock(), "previos", cli=cli)
    assert visto == [True, False]
    assert [a.args[1:] for a in frio.call_args_list] == [("posteriores",), ()]


def test_referencias_solo_se_enfria_con_sus_propias_denegaciones():
    from unittest.mock import MagicMock
    with patch.object(fc, "en_enfriamiento", return_value=False) as frio, patch.object(fc, "_log"), \
            patch.object(fc, "actualizar_referencias", return_value={"nuevas": 0}):
        fc.correr(MagicMock(), "referencias", cli=object())
    assert [a.args[1:] for a in frio.call_args_list] == [("referencias",)]


def test_en_enfriamiento_filtra_por_accion_cuando_se_pide():
    from unittest.mock import MagicMock
    c = MagicMock()
    c.execute.return_value.fetchone.return_value = None
    assert fc.en_enfriamiento(c, "referencias") is False
    assert c.execute.call_args.args[1] == (fc.ENFRIAMIENTO_H, "referencias", "referencias")
    c.execute.return_value.fetchone.return_value = {"?column?": 1}
    assert fc.en_enfriamiento(c) is True
    assert c.execute.call_args.args[1] == (fc.ENFRIAMIENTO_H, None, None)


def test_posteriores_prioriza_ligas_principales_y_con_respaldo_de_pago_espera_al_xg():
    class Cli(_Cli):
        def __init__(self, bloqueado):
            super().__init__({})
            self.bloqueado = bloqueado

        def usara_respaldo_pago(self):
            return self.bloqueado

    consultas = {}
    for bloqueado in (False, True):
        c = _Refresco([])
        with patch.object(fc, "refrescar_xg", return_value={}):
            fc.capturar_posteriores(c, Cli(bloqueado))
        consultas[bloqueado] = c.sql[0]
    sql, params = consultas[False]
    assert "ORDER BY array_position(%s::text[], m.league_id::text)" in sql
    assert list(fc.LIGAS_PRIORITARIAS) in params
    espera = consultas[False][1][1] - consultas[True][1][1]
    assert espera.total_seconds() > (fc.XG_MIN_HORAS - 2.5) * 3600 - 60


def test_un_bloqueo_recien_vencido_sigue_contando_para_esperar_al_xg(monkeypatch, tmp_path):
    cli = _con_scrapedo(monkeypatch, tmp_path)
    ahora = datetime.now(timezone.utc)
    for horas, esperado in ((2, True), (30, False)):
        (tmp_path / "estado.json").write_text(json.dumps({"directo_hasta": (ahora - timedelta(hours=horas)).isoformat()}))
        assert cli.usara_respaldo_pago() is esperado
