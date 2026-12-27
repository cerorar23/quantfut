"""Historial de los últimos 30 días por familia de mercado (titular, 2026-12-27): lo que pinta «Mercados y resultados».

Solo lee pronósticos ya sellados y resueltos; no recalcula ni elige nada nuevo. La ventana termina en el último partido
resuelto (en tenis no hay torneos en diciembre y contar desde hoy saldría vacío) y nunca empieza antes del 26-oct-2026,
el inicio del historial público. Las fechas viajan en la respuesta para que la pantalla las enseñe.
"""
from __future__ import annotations

import gzip
import json
import os
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from fastapi.responses import Response

DIAS = 30
INICIO = date(2026, 10, 26)
_TTL = 600.0
_cache: dict[str, tuple[float, dict]] = {}
CAMPOS = ('match_id', 'league_id', 'kickoff_utc', 'local', 'visitante', 'market', 'selection', 'line', 'texto', 'prob',
          'ref_price', 'ref_book', 'outcome', 'home_goals', 'away_goals', 'home_corners', 'away_corners', 'local_escudo', 'visitante_escudo')


def familia(market: str) -> str:
    from .deportes_futbol import _FAMILIAS
    return 'btts' if market == 'btts' else _FAMILIAS.get(market, 'otros')


def _futbol() -> dict:
    from . import mobile, partido_mercados
    ahora = datetime.now(timezone.utc)
    inicio = max(ahora - timedelta(days=DIAS), datetime.combine(INICIO, datetime.min.time(), tzinfo=timezone.utc))
    filas = [{**r, 'fuente': 'alta'} for r in mobile.alta_resueltas(desde=inicio)]
    filas += [{**r, 'fuente': 'destacado'} for r in partido_mercados.destacados_resueltos(inicio.date())
              if r['kickoff_utc'] >= inicio]
    filas.sort(key=lambda r: (r['kickoff_utc'], r['match_id']), reverse=True)
    grupos: dict[str, list[dict]] = defaultdict(list)
    for r in filas:
        grupos[familia(r['market'])].append(r)
    return {'dias': DIAS, 'desde': inicio, 'hasta': filas[0]['kickoff_utc'] if filas else None,
            'total': _cuenta(filas), 'familias': [{'id': f, **_cuenta(g)} for f, g in sorted(grupos.items())],
            'grupos': dict(grupos)}


def _cuenta(filas: list[dict]) -> dict:
    return {'ganados': sum(r['outcome'] == 'win' for r in filas), 'resueltos': len(filas)}


def futbol(por_familia: int = 80) -> dict:
    """Los totales cuentan todo; `items` trae como mucho `por_familia` filas de cada familia (0 = todas)."""
    from .mobile import features
    if not features()['alta_probabilidad']['enabled']:
        return {'dias': DIAS, 'desde': None, 'hasta': None, 'total': _cuenta([]), 'familias': [], 'items': []}
    hit = _cache.get('futbol')
    if hit is None or time.monotonic() - hit[0] >= _TTL:
        hit = _cache['futbol'] = (time.monotonic(), _futbol())
    datos = {k: v for k, v in hit[1].items() if k != 'grupos'}
    items = [{**{k: r.get(k) for k in CAMPOS}, 'fuente': r['fuente'], 'familia': f}
             for f, g in hit[1]['grupos'].items() for r in (g[:por_familia] if por_familia else g)]
    items.sort(key=lambda r: (r['kickoff_utc'], r['match_id']), reverse=True)
    return {**datos, 'items': items}


def tenis() -> dict:
    """El JSON que publica el exportador del host (`tenis_publico.historial`), revisado campo a campo."""
    from .tenis_publico import read_public_history
    return read_public_history(os.environ.get('QF_TENNIS_PUBLIC_HISTORY',
                                              '/srv/quantfut/artifacts/public-sports/tennis-historial.json'))


def respuesta(datos: dict, accept_encoding: str | None) -> Response:
    cuerpo = json.dumps(datos, ensure_ascii=False, separators=(',', ':'),
                        default=lambda v: v.isoformat() if isinstance(v, (date, datetime)) else float(v)).encode()
    cab = {'Cache-Control': 'public, max-age=300', 'Vary': 'Accept-Encoding'}
    if 'gzip' in (accept_encoding or '').lower():
        cuerpo, cab['Content-Encoding'] = gzip.compress(cuerpo, 5), 'gzip'
    return Response(cuerpo, media_type='application/json', headers=cab)
