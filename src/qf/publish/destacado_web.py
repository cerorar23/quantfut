"""Selección congelada antes del inicio, protegida por su inmutabilidad y su sello.

Vive en `predictions.data_completeness`; la de los partidos que el modelo no predice, en `destacado_mercado` (db/124).
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from ..config import settings
from ..db import execute, query, query_one

log = logging.getLogger(__name__)


def obtener(match_id: str, sellado: bool = True, consulta=None) -> dict | None:
    condicion = """AND EXISTS (SELECT 1 FROM prediction_batches b
        WHERE b.created_at >= p.generated_at AND
        ((p.etapa='diaria' AND b.batch_kind='diario'
          AND b.batch_date=(p.generated_at AT TIME ZONE 'UTC')::date)
         OR (p.etapa='final' AND b.batch_kind='partido' AND b.match_id=p.match_id)))""" if sellado else ''
    condicion_mercado = """AND EXISTS (SELECT 1 FROM prediction_batches b
        WHERE b.batch_kind='diario' AND b.created_at >= d.decided_at
          AND b.batch_date=(d.decided_at AT TIME ZONE 'UTC')::date)""" if sellado else ''
    row = (consulta or query_one)(f"""SELECT snapshot FROM (
        SELECT p.data_completeness->'web_destacado' AS snapshot, p.generated_at AS en, p.prediction_id::text AS id
        FROM predictions p JOIN matches m USING(match_id)
        WHERE p.match_id=%s AND p.generated_at < m.kickoff_utc
          AND jsonb_typeof(p.data_completeness->'web_destacado'->'fila')='object'
          {condicion}
        UNION ALL
        SELECT d.web_destacado, d.decided_at, d.match_id
        FROM destacado_mercado d JOIN matches m USING(match_id)
        WHERE d.match_id=%s AND d.decided_at < m.kickoff_utc
          AND jsonb_typeof(d.web_destacado->'fila')='object'
          {condicion_mercado}) x ORDER BY en, id LIMIT 1""", (match_id, match_id))
    snapshot = row.get('snapshot') if row else None
    if not isinstance(snapshot, dict) or snapshot.get('version') != 1:
        return None
    try:
        at = datetime.fromisoformat(snapshot['decidido_en'])
        ko = datetime.fromisoformat(snapshot['kickoff_utc'])
        if at.tzinfo is None or ko.tzinfo is None or at >= ko:
            return None
    except (KeyError, TypeError, ValueError):
        return None
    return snapshot


def congelar(partido: dict, lam: tuple[float, float, float], ahora=None, medias: dict | None = None) -> dict | None:
    from ..api import partido_mercados as pm
    reloj_explicito = ahora is not None
    ahora = ahora or datetime.now(timezone.utc)
    if ahora >= partido['kickoff_utc']:
        return None
    anterior = obtener(partido['match_id'], sellado=False)
    if anterior:
        return anterior
    filas, marcadores = pm.filas_goles(*lam, partido['home_team'], partido['away_team'])
    filas += pm.filas_primer_tiempo(lam[0], lam[1], partido.get('league_id') or pm.liga_de_partido(partido['match_id']))
    corners, cards = pm.lambdas_estadisticas(partido['match_id'])
    filas += pm.filas_estadisticas(corners, cards, medias)
    filas += pm.filas_complementarias(*lam, partido['home_team'], partido['away_team'], {f['id'] for f in filas})
    filas = pm.con_cuotas_casas(filas, pm.cuotas_casas(partido['match_id'], con_respaldo=False))
    _, _, destacado = pm.aplicar_acceso_web(filas, marcadores, {}, False)
    ahora = ahora if reloj_explicito else datetime.now(timezone.utc)
    if ahora >= partido['kickoff_utc']:
        return None
    return {'version': 1, 'decidido_en': ahora.isoformat(), 'kickoff_utc': partido['kickoff_utc'].isoformat(),
            'regla': {'cuota_min': pm.RANGO_DESTACADO[0], 'cuota_max': pm.RANGO_DESTACADO[1]},
            'fila': destacado}


def _partidos_sin_modelo(ahora: datetime) -> list[dict]:
    """Los de la ventana diaria que `daily._upcoming` no predice: el torneo o uno de los equipos es de una liga sin modelo."""
    from . import ventana
    return query("""SELECT m.match_id, m.league_id, m.kickoff_utc, th.canonical_name AS home_team, ta.canonical_name AS away_team
        FROM matches m
        JOIN teams th ON th.team_id = m.home_team_id
        JOIN teams ta ON ta.team_id = m.away_team_id
        JOIN leagues lg ON lg.league_id = m.league_id
        JOIN leagues lh ON lh.league_id = th.league_id
        JOIN leagues la ON la.league_id = ta.league_id
        WHERE m.status = 'scheduled' AND lg.active AND m.kickoff_utc > %s AND m.kickoff_utc <= %s
          AND NOT (lg.model_enabled AND lh.model_enabled AND la.model_enabled)
          AND NOT EXISTS (SELECT 1 FROM predictions p WHERE p.match_id = m.match_id)
          AND NOT EXISTS (SELECT 1 FROM destacado_mercado d WHERE d.match_id = m.match_id)
        ORDER BY m.kickoff_utc, m.match_id""", (ahora, ventana.fin_ventana(ahora)))


def elegir_sin_modelo(ahora: datetime | None = None) -> dict:
    """Congela, con las cuotas de este momento, el destacado de los partidos sin modelo. Va ANTES de sellar el lote del día.

    Sin 1X2 y goles válidos de Pinnacle no se guarda nada. Con cuotas pero sin mercado que pase el filtro se guarda sin
    `fila`: la ficha tiene sus mercados y el destacado queda vacío, como en una liga con modelo.
    """
    out = {'estado': 'activo', 'guardados': 0, 'con_destacado': 0, 'sin_precio': 0, 'fallos': []}
    if not settings.destacado_sin_modelo_enabled:
        return {**out, 'estado': 'desactivado'}
    from . import alta_prob_datos, ancla_mercado
    reloj = ahora
    ahora = ahora or datetime.now(timezone.utc)
    if alta_prob_datos._lote_sellado(ahora.astimezone(timezone.utc).date()):
        return {**out, 'estado': 'lote_ya_sellado'}         # quedaría fuera de la cadena para siempre
    rho = alta_prob_datos._rho_activo()
    if rho is None:
        return {**out, 'estado': 'sin_modelo_activo'}
    for m in _partidos_sin_modelo(ahora):
        try:
            momento = reloj or datetime.now(timezone.utc)
            ancla = ancla_mercado.calcular(m['match_id'], m['kickoff_utc'], rho, momento)
            if ancla is None:
                out['sin_precio'] += 1
                continue
            conteos = ancla_mercado.calcular_conteos(m['match_id'], m['kickoff_utc'], momento)
            snap = congelar(m, (ancla['lambda'], ancla['mu'], ancla['rho']), reloj, medias=ancla_mercado.leer_conteos(conteos))
            if snap is None:                                # empezó mientras se calculaba
                continue
            n = execute("""INSERT INTO destacado_mercado (match_id, web_destacado, ancla, conteos) VALUES (%s,%s,%s,%s)
                           ON CONFLICT (match_id) DO NOTHING""",
                        (m['match_id'], json.dumps(snap), json.dumps(ancla), json.dumps(conteos) if conteos else None)) or 0
            out['guardados'] += n
            out['con_destacado'] += n if snap.get('fila') else 0
        except Exception:  # noqa: BLE001 - un partido caído no detiene a los demás
            log.exception('Sin destacado de mercado para %s', m['match_id'])
            out['fallos'].append(m['match_id'])
    log.info('Destacados sin modelo: %s', out)
    return out
