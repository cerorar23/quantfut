"""Obtiene y conserva el cookie Turnstile emitido por el navegador de FotMob.

La dependencia del navegador es opcional: si falta o el host no tiene memoria
suficiente, la captura sigue por su respaldo HTTP configurado.
"""
from __future__ import annotations

try:
    import fcntl
except ImportError:  # pruebas locales en Windows; producción corre en Linux
    fcntl = None
import json
import logging
import os
import tempfile
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator

log = logging.getLogger(__name__)

_URL = "https://www.fotmob.com/"
_COOKIE = "turnstile_verified"
_STATE_DEFAULT = Path(tempfile.gettempdir()) / "fotmob_turnstile" / "pase.json"
_REFRESCO_ANTES = timedelta(hours=6)
_MEMORIA_MIN = 2 * 1024**3
_RETO = "Confirm you're human"


@dataclass(frozen=True)
class Pase:
    valor: str
    vence: datetime

    @property
    def cookie(self) -> str:
        return f"{_COOKIE}={self.valor}"


def _parsear(valor: str, expira_navegador: float | None = None) -> Pase | None:
    partes = valor.split(".")
    if (len(partes) != 5 or partes[0] != "3" or partes[2] not in ("g", "s")
            or not partes[1].isdigit() or not partes[3] or not partes[4]):
        return None
    emitido = datetime.fromtimestamp(int(partes[1]), timezone.utc)
    vence = emitido + timedelta(days=1 if partes[2] == "g" else 7)
    if expira_navegador and expira_navegador > 0:
        vence = min(vence, datetime.fromtimestamp(expira_navegador, timezone.utc))
    return Pase(valor, vence)


def _memoria_disponible() -> int | None:
    try:
        for linea in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if linea.startswith("MemAvailable:"):
                return int(linea.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def _obtener_en_navegador() -> Pase:
    memoria = _memoria_disponible()
    if memoria is None or memoria < _MEMORIA_MIN:
        raise RuntimeError("memoria_no_disponible" if memoria is None else "memoria_insuficiente")
    try:
        from camoucat.sync_api import Camoucat
    except ImportError as exc:
        raise RuntimeError("camoufox_no_instalado") from exc
    with Camoucat(headless=True, humanize=True) as navegador:
        contexto = navegador.new_context()
        pagina = contexto.new_page()
        pagina.goto(_URL, wait_until="domcontentloaded", timeout=60000)
        limite = time.monotonic() + 75
        while time.monotonic() < limite:
            for cookie in contexto.cookies([_URL]):
                if cookie.get("name") == _COOKIE and cookie.get("value"):
                    pase = _parsear(str(cookie["value"]), cookie.get("expires"))
                    if pase:
                        return pase
            try:
                titulos = pagina.locator("h1").all_text_contents()
                if any(_RETO in t for t in titulos):
                    for marco in pagina.frames:
                        if "challenges.cloudflare.com" in marco.url:
                            caja = marco.locator("body").bounding_box()
                            if caja:
                                pagina.mouse.click(caja["x"] + 30, caja["y"] + caja["height"] / 2)
                            break
            except Exception:  # la página puede navegar mientras responde al reto
                pass
            time.sleep(1)
    raise RuntimeError("reto_turnstile_sin_pase")


class PaseTurnstile:
    """Pase compartido por los procesos del cron y refrescado bajo flock."""

    def __init__(self, ruta: str | os.PathLike | None = None, obtener=None):
        self.ruta = Path(ruta or os.environ.get("FOTMOB_TURNSTILE_ESTADO", _STATE_DEFAULT))
        self._obtener = obtener or _obtener_en_navegador
        self.ultimo_error: str | None = None

    def vigente(self) -> Pase | None:
        try:
            dato = json.loads(self.ruta.read_text(encoding="utf-8"))
            pase = _parsear(str(dato.get("valor", "")), dato.get("vence_navegador"))
        except (OSError, ValueError, TypeError):
            return None
        return pase if pase and datetime.now(timezone.utc) + _REFRESCO_ANTES < pase.vence else None

    @contextmanager
    def _candado(self) -> Iterator[None]:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(str(self.ruta) + ".lock", os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if fcntl is not None:
                fcntl.flock(descriptor, fcntl.LOCK_EX)
            else:
                import msvcrt
                msvcrt.locking(descriptor, msvcrt.LK_LOCK, 1)
            yield
        finally:
            if fcntl is not None:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
            else:
                import msvcrt
                os.lseek(descriptor, 0, os.SEEK_SET)
                msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
            os.close(descriptor)

    def refrescar(self, rechazado: Pase | None = None) -> Pase | None:
        try:
            with self._candado():
                actual = self.vigente()
                if actual and actual != rechazado:
                    return actual
                nuevo = self._obtener()
                tmp = self.ruta.with_suffix(self.ruta.suffix + ".tmp")
                tmp.write_text(json.dumps({"valor": nuevo.valor}), encoding="utf-8")
                os.chmod(tmp, 0o600)
                os.replace(tmp, self.ruta)
                self.ultimo_error = None
                return nuevo
        except Exception as exc:  # el respaldo del transporte sigue disponible
            self.ultimo_error = f"{type(exc).__name__}: {exc}"
            log.warning("pase Turnstile no disponible: %s", self.ultimo_error)
            return None
