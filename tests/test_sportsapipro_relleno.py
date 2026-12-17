import gzip
import json
from datetime import datetime, timezone

from qf.ingest import sportsapipro_relleno as r
from qf.normalize import slugify

KO = datetime(2026, 12, 8, 20, 0, tzinfo=timezone.utc)
PARTIDO = {"match_id": "m", "league_id": "eu.ucl", "kickoff_utc": KO, "home_team_id": 1, "away_team_id": 2,
           "home_goals": 2, "away_goals": 1}
NOMBRES = {1: {slugify("Arsenal")}, 2: {slugify("Inter")}}


def _evento(eid=10, goles=(2, 1), local="Arsenal", torneo=7):
    return {"id": eid, "startTimestamp": int(KO.timestamp()), "homeTeam": {"name": local},
            "awayTeam": {"name": "Inter"}, "tournament": {"uniqueTournament": {"id": torneo}},
            "homeScore": {"current": goles[0]}, "awayScore": {"current": goles[1]}}


def _stats(*items, periodo="ALL"):
    return {"data": {"statistics": [{"period": periodo, "groups": [{"statisticsItems": [
        {"key": k, "homeValue": a, "awayValue": b} for k, a, b in items]}]}]}}


def test_extraer_no_inventa_ceros():
    out = r.extraer(_stats(("expectedGoals", 1.25, 0.4), ("yellowCards", 2, 0)))
    assert out == {"home_xg": 1.25, "away_xg": 0.4, "home_yellow": 2, "away_yellow": 0}


def test_extraer_descarta_periodos_y_valores_invalidos():
    assert r.extraer(_stats(("expectedGoals", 1.0, 1.0), periodo="1ST")) == {}
    assert r.extraer(_stats(("expectedGoals", 1.0, None), ("yellowCards", 1.5, 0), ("redCards", -1, 0))) == {}


def test_elegir_exige_marcador_nombre_liga_y_unico():
    assert r.elegir(PARTIDO, [_evento()], NOMBRES)["id"] == 10
    assert r.elegir(PARTIDO, [_evento(goles=(1, 1))], NOMBRES) is None
    assert r.elegir(PARTIDO, [_evento(local="Chelsea")], NOMBRES) is None
    assert r.elegir(PARTIDO, [_evento(torneo=17)], NOMBRES) is None
    assert r.elegir(PARTIDO, [_evento(10), _evento(11)], NOMBRES) is None
    assert r.elegir(PARTIDO, [_evento(10), _evento(10)], NOMBRES)["id"] == 10


def test_archivo_respeta_presupuesto_reserva_y_no_repite(tmp_path):
    llamadas = []

    def call(url, key):
        llamadas.append(url)
        return 200, b'{"events": []}', 30

    a = r.Archivo(tmp_path, "k", peticiones=5, reserva=30, call=call)
    assert a.leer("calendario", "x", "/schedule/x")[0] == {"events": []}
    assert a.leer("calendario", "x", "/schedule/x")[0] == {"events": []}
    assert a.leer("calendario", "y", "/schedule/y") is None
    assert len(llamadas) == 1
    assert r.Archivo(tmp_path, "k", call=call).leer("calendario", "z", "/schedule/z") is None


def test_carpeta_solo_terminados_y_estadisticas_con_fecha_del_archivo(tmp_path):
    for eid, estado in ((10, "finished"), (11, "inprogress")):
        d = tmp_path / str(eid)
        d.mkdir()
        e = dict(_evento(eid), status={"type": estado})
        (d / "event.json.gz").write_bytes(gzip.compress(json.dumps(e).encode()))
    (tmp_path / "10" / "statistics.json.gz").write_bytes(gzip.compress(b'{"statistics": []}'))
    c = r.Carpeta(tmp_path)
    assert [e["id"] for e in c.leer("calendario", "2026-12-08", "")[0]["events"]] == [10]
    doc, recibido = c.leer("estadisticas", "10", "")
    assert doc == {"statistics": []} and recibido.tzinfo is not None
