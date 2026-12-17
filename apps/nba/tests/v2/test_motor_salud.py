"""`motor.main` avisa de la salud antes de sellar: un motor que revienta no puede callar la alerta."""
import pytest

from nba.v2 import alertas, motor


def test_la_alerta_de_salud_sale_aunque_el_motor_falle(base_migrada_dsn, monkeypatch, tmp_path):
    enviados = []
    monkeypatch.setenv("NBA_DB_DSN", base_migrada_dsn)
    monkeypatch.setenv("NBA_MOTOR_DIR", str(tmp_path))
    monkeypatch.setattr(alertas, "salud", lambda db, ahora: [("x", "aviso de salud")])
    monkeypatch.setattr(alertas, "_enviar_telegram", lambda t, c, m: enviados.append(m))
    monkeypatch.setenv("NBA_ALERTA_TG_TOKEN", "t")
    monkeypatch.setenv("NBA_ALERTA_CHAT", "c")

    def reventar(*a, **k):
        raise RuntimeError("artefacto caducado")

    monkeypatch.setattr(motor, "ejecutar", reventar)
    with pytest.raises(RuntimeError):
        motor.main([])
    assert enviados == ["aviso de salud"]
