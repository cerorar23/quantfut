"""El índice de PropLine se monta `:ro`: sin `-wal`, SQLite no puede crear `-shm` y falla al leer."""
import sqlite3

import pytest

from nba.v2.fuentes import propline


class _SinShm:
    def execute(self, *a):
        raise sqlite3.OperationalError("unable to open database file")

    def close(self):
        pass


def _base(tmp_path, monkeypatch):
    ruta = tmp_path / "index.sqlite"
    db = sqlite3.connect(ruta)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("CREATE TABLE r(a)")
    db.commit()
    db.close()
    real = sqlite3.connect
    monkeypatch.setattr(propline.sqlite3, "connect",
                        lambda base, *a, **k: real(base, *a, **k) if "immutable=1" in str(base) else _SinShm())
    return ruta


def test_sin_wal_se_abre_como_inmutable(tmp_path, monkeypatch):
    indice = propline.abrir_indice(_base(tmp_path, monkeypatch))
    assert indice.execute("SELECT count(*) FROM r").fetchone() == (0,)


def test_con_wal_presente_no_se_ignora(tmp_path, monkeypatch):
    ruta = _base(tmp_path, monkeypatch)
    (tmp_path / "index.sqlite-wal").write_bytes(b"")
    with pytest.raises(sqlite3.OperationalError):
        propline.abrir_indice(ruta)
