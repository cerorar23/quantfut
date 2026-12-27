"""Historial de 30 días por familia de mercado (titular, 2026-12-27): lo que pinta «Mercados y resultados».

Un pronóstico por familia y partido, siempre de los YA sellados y con cuotas recibidas antes del sello:
* equipo (hándicap, total, puntos): el que marcó la regla de publicación vigente (`publicacion.elegir`);
* ganador: el favorito del modelo;
* jugador: el más probable de la banda 60-95 % con cuota ≥ 1,20. La regla de publicación los excluye porque prometen más de
  lo que aciertan; aquí salen con su acierto real y `publicado: false`, para que la pantalla no los llame publicados.

Calcular un partido cuesta ≈ 0,3 s, así que un hilo mantiene la foto en memoria y la petición solo la lee.
"""
from __future__ import annotations

import logging
import threading
import time
from datetime import UTC, date, datetime, timedelta

from . import mercados_partido
from .comun import PARTIDOS
from .publicacion import PROPS_NBA, regla_desde_entorno

DIAS = 30
INICIO = date(2026, 10, 26)
BANDA = (.60, .95)
REFRESCO_S = 600
# Pasado este margen el resultado oficial ya no cambia: el partido no se vuelve a calcular.
CERRADO = timedelta(days=3)
log = logging.getLogger(__name__)


def elegidos(salida: dict, precio_min: float) -> list[dict]:
    """El pronóstico de cada familia que acertó o falló; las familias sin candidato no salen."""
    mejor: dict[str, tuple] = {}
    for m in salida["markets"]:
        familia, p, precio = m["market"], m["probability"], m.get("price")
        if familia == "winner":
            vale = p >= .5
        elif familia in PROPS_NBA:
            vale = precio is not None and precio >= precio_min and BANDA[0] <= p <= BANDA[1]
        else:
            vale = bool(m.get("publicable"))
        clave = (p, precio or 0, str(m["id"]))
        if vale and (familia not in mejor or clave > mejor[familia][0]):
            mejor[familia] = (clave, m)
    return [{**m, "publicado": m["market"] not in PROPS_NBA} for _, m in mejor.values() if m.get("outcome") in ("win", "loss")]


def ventana(ahora: datetime, ultimo: date) -> date:
    return max(min(ultimo, ahora.date()) - timedelta(days=DIAS), INICIO)


class Historial:
    def __init__(self, conexion, resumen):
        self._conexion, self._resumen = conexion, resumen
        self._partidos: dict[int, dict] = {}
        self._foto: dict | None = None

    def actualizar(self, ahora: datetime | None = None) -> None:
        ahora = ahora or datetime.now(UTC)
        with self._conexion() as db:
            filas = db.execute(
                "SELECT partido_id, max(objetivo_en) FROM nba.pronostico WHERE mercado = 'equipo' AND periodo = 0 "
                "AND objetivo_en >= %s AND objetivo_en < %s GROUP BY 1 ORDER BY 2 DESC",
                (datetime.combine(INICIO, datetime.min.time(), UTC), ahora)).fetchall()
        if not filas:
            return
        desde = ventana(ahora, filas[0][1].date())
        vigentes = {pid: fecha for pid, fecha in filas if fecha.date() >= desde}
        for pid, fecha in vigentes.items():
            if (previo := self._partidos.get(pid)) and previo["cerrado"]:
                continue
            # Una conexión por partido: no se retiene el cupo de la API mientras se calcula el resto.
            with self._conexion() as db:
                fila = db.execute(PARTIDOS + " AND e.entidad_id = %s", (pid,)).fetchone()
                if fila is None:
                    continue
                salida, partido = mercados_partido.consultar(db, fila), self._resumen(db, fila)
            sellado = (partido.get("pronostico") or {}).get("sellado_en")
            if not partido["inicio_utc"] or not sellado or datetime.fromisoformat(sellado) >= datetime.fromisoformat(partido["inicio_utc"]):
                continue
            destacado = salida.get("destacado")
            self._partidos[pid] = {
                "cerrado": partido["resultado"] is not None and ahora - fecha > CERRADO,
                "partido": {**partido, "markets": elegidos(salida, regla_desde_entorno().precio_min) if partido["resultado"] else [],
                            "destacado": destacado if destacado and destacado.get("outcome") in ("win", "loss") else None}}
            time.sleep(.02)
        self._partidos = {pid: v for pid, v in self._partidos.items() if pid in vigentes}
        partidos = sorted((v["partido"] for v in self._partidos.values() if v["partido"]["markets"]),
                          key=lambda p: (p["inicio_utc"], p["id"]), reverse=True)
        cuenta: dict[str, list[int]] = {}
        for p in partidos:
            for m in p["markets"]:
                c = cuenta.setdefault(m["market"], [0, 0])
                c[0] += m["outcome"] == "win"
                c[1] += 1
        self._foto = {"dias": DIAS, "desde": desde.isoformat(), "hasta": partidos[0]["inicio_utc"] if partidos else None,
                      "generado_en": ahora.isoformat(),
                      "familias": [{"id": k, "ganados": g, "resueltos": n, "publicado": k not in PROPS_NBA}
                                   for k, (g, n) in sorted(cuenta.items())], "partidos": partidos}

    def foto(self) -> dict | None:
        """None hasta la primera pasada completa: nunca una cuenta a medias."""
        return self._foto

    def iniciar(self) -> None:
        def bucle():
            while True:
                try:
                    self.actualizar()
                except Exception:  # noqa: BLE001 - se conserva la última foto buena
                    log.exception("historial de NBA")
                time.sleep(REFRESCO_S if self._foto else 30)
        threading.Thread(target=bucle, name="historial-nba", daemon=True).start()
