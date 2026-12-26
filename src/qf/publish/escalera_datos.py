"""
Base de datos del reto escalera: elegir el siguiente escalón, liquidar e
informar. Las reglas están en `escalera.py`.

ORDEN: `daily.run()` llama a `select_and_persist()` justo ANTES de `seal()` y
`hashchain._collect` mete en el lote los retos creados y los escalones
decididos ese día. Un escalón solo se enseña si su lote existe y se selló
DESPUÉS de decidirlo, como la línea de alta probabilidad: lo que no está en un
lote sellado no existe.
"""
from __future__ import annotations

import argparse
import json
import logging
import math
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from ..config import settings
from ..db import conn, execute, query, query_one
from ..eval.clv import _settle_outcome
from ..model import estadisticas_mercado as em
from ..model.devig import devig, two_way_devig
from ..model.pricing import score_matrix
from . import alta_prob as ap
from . import alta_prob_datos as ad
from . import escalera as es
from . import escalera_ext as ext
from . import hashchain
from . import picks as pk
from . import ventana

log = logging.getLogger(__name__)

# `MARGEN_APLAZADO` (48 h) lo siguen importando parley y tarjetas_seg; el reto
# escalera anula aplazados/reprogramados pasadas 6 h para cubrirlos el mismo día.
MARGEN_APLAZADO = timedelta(hours=48)
ESCALERA_MARGEN_APLAZADO = timedelta(hours=6)


def _sql_sellado() -> str:
    """Mismo criterio que `alta_prob_datos._sql_sellado`, con la fecha de la escalera."""
    desde = hashchain.LOTE_ESCALERA_DESDE
    corte = (f"AND b.batch_date >= DATE '{desde.isoformat()}'"
             if desde is not None else "AND FALSE")
    return f"""JOIN prediction_batches b
             ON b.batch_date = (p.decided_at AT TIME ZONE 'UTC')::date
            AND p.decided_at <= b.created_at
            AND (
                 (b.batch_kind = 'diario' AND p.reemplaza_paso_id IS NULL)
              OR (b.batch_kind = 'escalera' AND b.match_id = p.paso_id::text)
            )
            {corte}"""


_SQL_RETOS = (
    "SELECT r.*, c.closed_at FROM escalera_retos r "
    "LEFT JOIN escalera_cierres c USING (reto_id) ORDER BY r.reto_id"
)


def _retos() -> list[dict]:
    return query(_SQL_RETOS)


def _pasos(reto_id: int, solo_sellados: bool = False) -> list[dict]:
    return query(
        f"""SELECT p.paso_id, p.reto_id, p.paso, p.reemplaza_paso_id,
                   -- NBA y tenis: «deporte:id de PropLine», el mismo id que en la elección.
                   coalesce(p.match_id, p.deporte || ':' || p.evento_id) AS match_id,
                   p.market, p.selection, p.line,
                   p.prob, p.fair_price, p.price, p.book, p.decided_at, p.deporte,
                   r.outcome, r.home_goals, r.away_goals, r.valor,
                   coalesce(m.kickoff_utc, p.kickoff_utc, p.evento_inicio) AS kickoff_utc,
                   coalesce(m.league_id, p.deporte) AS league_id,
                   coalesce(th.canonical_name, p.evento_local) AS local,
                   coalesce(ta.canonical_name, p.evento_visitante) AS visitante
                   {', b.batch_date, b.chain_sha256' if solo_sellados else ''}
            FROM escalera_pasos p
            LEFT JOIN matches m ON m.match_id = p.match_id
            LEFT JOIN teams th ON th.team_id = m.home_team_id
            LEFT JOIN teams ta ON ta.team_id = m.away_team_id
            LEFT JOIN escalera_resultados r ON r.paso_id = p.paso_id
            {_sql_sellado() if solo_sellados else ''}
            WHERE p.reto_id = %s
            ORDER BY p.paso""", (reto_id,))


def es_de_cobro(reto: dict) -> bool:
    """Reto de la regla del 2026-12-26: objetivo de cobro con margen máximo por escalón."""
    return reto.get("target_cuota") is not None and reto.get("ev_min") is not None


def dias_restantes(reto: dict, now: datetime) -> int | None:
    """Días (UTC) en los que aún se puede elegir escalón, contando hoy. None: sin plazo."""
    if reto.get("dias_max") is None:
        return None
    pasados = (now.astimezone(timezone.utc).date() - reto["created_at"].astimezone(timezone.utc).date()).days
    return int(reto["dias_max"]) - pasados


def vencido(reto: dict, now: datetime | None = None) -> bool:
    """Pasaron `dias_max` días desde que se creó (NULL: reto sin plazo, regla anterior).

    En los retos de cobro cuentan días de calendario: por horas, el job del día 11 podía correr
    unos segundos antes de cumplirse el plazo y elegir otro escalón.
    """
    dias = reto.get("dias_max")
    now = now or datetime.now(timezone.utc)
    if es_de_cobro(reto):
        quedan = dias_restantes(reto, now)
        return quedan is not None and quedan <= 0
    return dias is not None and now >= reto["created_at"] + timedelta(days=int(dias))


def estado_reto(reto: dict, pasos: list[dict], now: datetime | None = None,
                cerrado: bool = False) -> dict:
    t_cuota = reto.get("target_cuota")
    return es.estado(Decimal(str(reto["stake_inicial"])), int(reto["pasos_objetivo"]),
                     reto["freeroll_x"],
                     [es.Paso(int(p["paso"]), float(p["price"]), p["outcome"]) for p in pasos],
                     vencido=vencido(reto, now),
                     target_cuota=float(t_cuota) if t_cuota is not None else None,
                     cerrado=bool(cerrado or reto.get("closed_at") is not None))


# --------------------------------------------------------------------------
# Elección
# --------------------------------------------------------------------------

def _partidos(now: datetime) -> list[dict]:
    return query(
        """SELECT m.match_id, m.kickoff_utc, m.league_id, m.home_team_id, m.away_team_id,
                  m.referee
           FROM matches m JOIN leagues l ON l.league_id = m.league_id
           WHERE m.status = 'scheduled' AND l.active
             AND m.kickoff_utc BETWEEN %s AND %s
           ORDER BY m.kickoff_utc""",
        (now + pk.MIN_LEAD, ventana.fin_ventana(now, es.HORIZONTE)))


# --- Córners y tarjetas: modelo estadístico, sin cuotas -----------------------

class Modelos:
    """
    Acumuladores de córners y tarjetas por liga, construidos UNA vez por
    pasada con los partidos terminados antes de `now` (punto en el tiempo).
    """
    def __init__(self, now: datetime):
        self.now = now
        self._cache: dict[tuple[str, str], em.Acumulador | None] = {}

    def de(self, liga: str, mercado: str) -> em.Acumulador | None:
        clave = (liga, mercado)
        if clave not in self._cache:
            self._cache[clave] = self._construir(liga, mercado)
        return self._cache[clave]

    def _construir(self, liga: str, mercado: str) -> em.Acumulador | None:
        if mercado == "corners":
            valores = "home_corners AS vl, away_corners AS vv"
            hay = "home_corners IS NOT NULL AND away_corners IS NOT NULL"
        else:
            valores = ("home_yellow + coalesce(home_red, 0) AS vl, "
                       "away_yellow + coalesce(away_red, 0) AS vv")
            hay = "home_yellow IS NOT NULL AND away_yellow IS NOT NULL"
        filas = query(
            f"""SELECT kickoff_utc, home_team_id, away_team_id, referee, {valores}
                FROM matches
                WHERE league_id = %s AND status = 'finished' AND {hay}
                  AND kickoff_utc < %s AND kickoff_utc > %s - interval '4 years'
                  AND coalesce(result_recorded_at, kickoff_utc + interval '3 hours') <= %s
                ORDER BY kickoff_utc""", (liga, self.now, self.now, self.now))
        if not filas:
            return None
        acc = em.acumulador(mercado)
        for f in filas:
            acc.agregar(f["kickoff_utc"], f["home_team_id"], f["away_team_id"],
                        int(f["vl"]), int(f["vv"]), f["referee"])
        return acc


def _cuotas_mercados(match_id: str, now: datetime) -> list[dict]:
    """
    Última cotización de cada casa para ambos anotan, doble oportunidad, hándicap,
    córners y tarjetas, ya recibida en `now` y con menos de MAX_EDAD_PRECIO.
    """
    if getattr(settings, "odds_provider", "the_odds_api") != "propline":
        return []
    return query("""SELECT DISTINCT ON(bookmaker,market,selection,line)
                   bookmaker,market,selection,line,price,captured_at AS provider_updated_at
                   FROM odds_snapshots WHERE match_id=%s AND source='propline'
                     AND market IN ('btts','double_chance','spreads','corners','cards','corners_home','corners_away')
                     AND captured_at<=%s AND captured_at>=%s
                   ORDER BY bookmaker,market,selection,line,captured_at DESC""",
                     (match_id,now,now-es.MAX_EDAD_PRECIO))


def _ref_casa(rows: list[dict], c) -> tuple:
    """(cuota, casa, hora) de la mejor casa de la lista para ese mercado, lado y línea."""
    precios = [(float(r["price"]), pk.canonical_book(r["bookmaker"]), r["provider_updated_at"])
               for r in rows
               if pk.canonical_book(r["bookmaker"]) in settings.soft_books
               and r["market"] == c.market and r["selection"] == c.selection
               and (c.line is None or (r["line"] is not None
                                       and abs(float(r["line"]) - c.line) < 1e-9))]
    return max(precios) if precios else (None, None, None)


_CONTRARIO = {"over": "under", "under": "over", "yes": "no", "no": "yes"}


def prob_mercado(rows: list[dict], c) -> float | None:
    """
    Probabilidad sin margen que da el mercado a ese lado y línea: la de
    Pinnacle si cotiza los dos lados; si no, la media de las casas de la lista
    que los cotizan. None si nadie cotiza los dos lados.
    """
    otro = _CONTRARIO[c.selection]
    por_casa: dict[str, dict[str, float]] = {}
    for r in rows:
        if r["market"] != c.market or r["selection"] not in (c.selection, otro):
            continue
        if c.line is not None and (r["line"] is None or abs(float(r["line"]) - c.line) >= 1e-9):
            continue
        por_casa.setdefault(pk.canonical_book(r["bookmaker"]), {})[r["selection"]] = float(r["price"])
    pares = {b: q for b, q in por_casa.items() if c.selection in q and otro in q}
    usar = ([pares[settings.sharp_book]] if settings.sharp_book in pares
            else [q for b, q in pares.items() if b in settings.soft_books])
    if not usar:
        return None
    return sum(two_way_devig(q[c.selection], q[otro], settings.devig_method)[0]
               for q in usar) / len(usar)


def prudente(c, rows: list[dict]):
    """
    Córners y tarjetas con la MENOR probabilidad entre el modelo y el mercado
    (decisión del usuario, 2026-10-09). La primera vista previa con cuotas
    reales elegía «menos de 6,5 tarjetas» y «más de 7,5 córners» con el
    modelo ~11 puntos por encima de la propia casa sin margen: elegir el
    máximo entre cientos de candidatos premia justo los errores del modelo
    hacia arriba, y la prueba histórica no pudo medir eso (football-data no
    trae cuotas de córners ni tarjetas). Sin los dos lados cotizados no se
    puede contrastar: el candidato no entra.
    """
    pm = prob_mercado(rows, c)
    return None if pm is None else replace(c, prob=min(c.prob, pm))


def supremacia_modelo(match_id: str) -> float | None:
    """log(λ/μ) de la predicción más reciente del Motor A, o None si no hay o si el
    modelo no conoce a alguno de los equipos. Es el contexto de los córners de cada
    equipo (`estadisticas_mercado.CONTEXTO_EQUIPO`): nunca sale de las cuotas."""
    row = query_one("SELECT home_lambda, away_lambda, data_completeness->>'both_teams_known' AS conocido "
                    "FROM predictions WHERE match_id=%s ORDER BY generated_at DESC LIMIT 1", (match_id,))
    if not row or str(row.get("conocido")).lower() == "false":
        return None
    try:
        lam, mu = float(row["home_lambda"]), float(row["away_lambda"])
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(lam) and math.isfinite(mu)) or lam <= 0 or mu <= 0:
        return None
    return math.log(lam / mu)


def _candidatos_estadisticos(m: dict, modelos: "Modelos") -> list:
    out = []
    sup = supremacia_modelo(m["match_id"]) if m.get("match_id") else None
    for mercado, lineas in em.LINEAS_HABILITADAS.items():
        acc = modelos.de(m["league_id"], em.FUENTE[mercado])
        if acc is None:
            continue
        lam = acc.lambdas(modelos.now, m["home_team_id"], m["away_team_id"], m.get("referee"))
        if lam is None:
            continue
        for lado, linea in lineas:
            if not em.disponible(mercado, lado, linea, sup):
                continue
            pr = em.prob(mercado, lam, lado, linea, sup)
            out.append(ap.Candidato(mercado, lado, linea, pr))
    return out


def opciones(m: dict, now: datetime, rho: float | None,
             modelos: "Modelos | None" = None,
             incluir_doble: bool = False,
             consenso: bool = False) -> list[es.Opcion] | None:
    """
    Todos los candidatos de un partido con la mejor cuota de la lista. Los de
    Pinnacle (1X2, goles, ambos anotan, hándicap) necesitan su precio vigente;
    córners y tarjetas salen del modelo estadístico, recortado a lo que da el
    mercado (`prudente`), y de las cuotas de API-Football. None si no hay ni
    precio de Pinnacle ni nada con cuota.

    `incluir_doble`: añade la doble oportunidad (probabilidad = suma de las del 1X2 de
    Pinnacle sin margen; cuota REAL de API-Football, bet 12). Solo la usa el parley: la
    escalera no la considera, así que su selección no cambia.

    `consenso` (solo el parley v2, 2026-11-06): la probabilidad de referencia sale del consenso de
    las casas y Pinnacle deja de ser obligatorio. Por defecto no cambia nada.
    """
    match_id, kickoff = m["match_id"], m["kickoff_utc"]
    out = []
    filas_mercados = _cuotas_mercados(match_id, now)
    snap = ad._snapshot(match_id, kickoff, now, consenso)
    if snap is not None:
        totales, equipos = ad._referencias(match_id, snap, now)
        p = ad.referencia_1x2(snap, consenso)
        cands = ap.candidatos_1x2(p)
        if incluir_doble:
            cands += ap.candidatos_doble(p)
        linea = ad.linea_pinnacle(totales, consenso) if rho is not None else None
        ajuste = ap.ajuste_goles(p, linea[0], linea[1], rho) if linea else None
        cands += ap.candidatos_goles(ajuste, es.LINEAS_GOLES)
        cands += ap.candidatos_equipo(ajuste, ("home", "away"))
        mat = (score_matrix(ajuste["lambda"], ajuste["mu"], ajuste["rho"])
               if ajuste is not None else None)
        if mat is not None and es.BTTS_LADOS:
            si = float(1.0 - mat[0, :].sum() - mat[:, 0].sum() + mat[0, 0])
            cands += [ap.Candidato("btts", lado, None, si if lado == "yes" else 1.0 - si)
                      for lado in es.BTTS_LADOS]
        # Hándicap: solo hay cuotas de las casas en The Odds API.
        lineas_ah: list[dict] = []
        if es.LINEAS_HANDICAP and snap.source in ("the_odds_api", "propline"):
            cands += es.candidatos_handicap(p, mat)
            lineas_ah = _handicaps(match_id, snap.as_of)
        for c in cands:
            if c.market in ("btts", "double_chance"):
                price, book, _ = _ref_casa(filas_mercados, c)
            elif c.market == "spreads":
                price, book = _ref_handicap(lineas_ah, c)
            else:
                price, book = ad._ref(snap, totales, c, equipos)
            if price is not None:
                out.append(es.Opcion(match_id, c, float(price), book, snap.source, snap.as_of))
    if modelos is not None and filas_mercados:
        for c in _candidatos_estadisticos(m, modelos):
            c = prudente(c, filas_mercados)
            if c is None:
                continue
            price, book, as_of = _ref_casa(filas_mercados, c)
            if price is not None:
                out.append(es.Opcion(match_id, c, float(price), book, "propline", as_of))
    return out if (snap is not None or out) else None


def _handicaps(match_id: str, as_of: datetime) -> list[dict]:
    """Hándicaps de la MISMA respuesta de The Odds API que el 1X2."""
    return query(
        """SELECT bookmaker, selection, line, price FROM odds_snapshots
           WHERE match_id = %s AND market = 'spreads' AND source = 'the_odds_api'
             AND captured_at = %s""".replace("source = 'the_odds_api'",
                 "source = 'propline'" if getattr(settings, "odds_provider", "the_odds_api") == "propline"
                 else "source = 'the_odds_api'"),
        (match_id, as_of))


def _ref_handicap(rows: list[dict], c) -> tuple[float | None, str | None]:
    """Mejor cuota de la lista para ese lado y esa línea (la del propio lado)."""
    precios = [(float(r["price"]), pk.canonical_book(r["bookmaker"])) for r in rows
               if pk.canonical_book(r["bookmaker"]) in settings.soft_books
               and r["selection"] == c.selection and r["line"] is not None
               and abs(float(r["line"]) - c.line) < 1e-9]
    return max(precios) if precios else (None, None)


def prob_reto(pasos: list[dict]) -> float:
    """∏ p de los escalones que cuentan (aplazado y push no): lo prometido del reto."""
    prob = 1.0
    for p in pasos:
        if p["outcome"] not in ("void", "push"):
            prob *= float(p["prob"])
    return prob


def _abierto(reto: dict, pasos: list[dict], ganados: int, saldo: Decimal | None = None,
             now: datetime | None = None) -> es.Abierto:
    """El reto tal como se creó: los de la regla anterior siguen con su rango de cuota."""
    objetivo = reto.get("prob_objetivo")
    t_cuota = reto.get("target_cuota")
    de_cobro = es_de_cobro(reto)
    return es.Abierto(reto["reto_id"], ganados, int(reto["pasos_objetivo"]),
                      prob_ganada=prob_reto(pasos),
                      prob_objetivo=None if objetivo is None else float(objetivo),
                      cuota_min=float(reto["cuota_min"]), cuota_max=float(reto["cuota_max"]),
                      target_cuota=float(t_cuota) if t_cuota is not None else None,
                      saldo_actual=Decimal(str(saldo)) if saldo is not None else es.STAKE,
                      ev_min=float(reto["ev_min"]) if de_cobro else None,
                      dias_restantes=(dias_restantes(reto, now or datetime.now(timezone.utc))
                                      if de_cobro else None))


def _evaluar_opciones(now: datetime) -> tuple[list[es.Opcion], int]:
    """Evalúa los candidatos disponibles ahora (fútbol y otros deportes) para la escalera."""
    rho = ad._rho_activo()
    todas, sin_precio = [], 0
    modelos = Modelos(now)
    for m in _partidos(now):
        res = opciones(m, now, rho, modelos, incluir_doble=True)
        if res is None:
            sin_precio += 1
            continue
        todas.extend(res)
    try:
        todas.extend(ext.opciones(now))
    except Exception:   # un archivo de PropLine roto no debe dejar el fútbol sin escalón
        log.exception("Escalera: NBA y tenis sin candidatos")
    return todas, sin_precio


# Clave del candado de Postgres que comparten el job diario y el reemplazo intradía.
CANDADO_ELECCION = 4502026111


@contextmanager
def _turno():
    """
    Un solo proceso elige escalones a la vez. El job diario (09:00) y el reemplazo
    (cada 5 min) leen los escalones ocupados y eligen ~50 s después: en paralelo,
    ninguno ve el del otro y dos retos acaban en el mismo partido (retos 23 y 24,
    15-nov-2026). El segundo espera y lee el estado ya con el escalón del primero.
    """
    with conn() as c:
        c.execute("SELECT pg_advisory_xact_lock(%s)", (CANDADO_ELECCION,))
        yield


def select_and_persist(now: datetime | None = None, dry_run: bool = False) -> dict:
    if dry_run:
        return _select_and_persist(now, True)
    with _turno():
        return _select_and_persist(now, False)


def _select_and_persist(now: datetime | None, dry_run: bool) -> dict:
    now = now or datetime.now(timezone.utc)
    hoy = now.astimezone(timezone.utc).date()
    if not settings.escalera_enabled and not dry_run:
        return {"estado": "desactivado"}
    if not dry_run and not hashchain.lote_lleva_escalera(hoy):
        return {"estado": "sin_corte",
                "motivo": "LOTE_ESCALERA_DESDE no fijada o posterior a hoy: no se elige nada"}
    if not dry_run and ad._lote_sellado(hoy):
        return {"estado": "lote_sellado", "motivo": "Lote del día ya sellado: no se elige nada"}

    # Retos abiertos: los que esperan resultado y los que necesitan escalón.
    abiertos, en_curso, ocupados = [], [], set()
    for reto in _retos():
        pasos = _pasos(reto["reto_id"])
        st = estado_reto(reto, pasos, now)
        if st["estado"] in es.CERRADOS:
            continue
        # Solo ocupan un objetivo los retos de la regla vigente: los anteriores terminan
        # con la suya sin retrasar los cobros nuevos.
        if es_de_cobro(reto):
            abiertos.append(float(reto["target_cuota"]))
        if st["estado"] == "en_curso":
            # Con freeroll, lo cobrado cuenta: saldo vivo + inversión ya retirada.
            en_curso.append(_abierto(reto, pasos, st["ganados"], st["saldo"] + st["retirado"], now))
        ocupados |= {p["match_id"] for p in pasos if p["outcome"] is None}

    todas, sin_precio = _evaluar_opciones(now)
    plan = es.planificar(en_curso, abiertos, todas, ocupados)
    # Lo que sirve hoy para la regla de cobros, con precio casi justo.
    en_rango = [o for o in todas if es.apta(o) and o.ev >= es.EV_MIN]
    out = {"estado": "elegido" if plan else "sin_candidato",
           "retos_abiertos": len(abiertos), "necesitan_escalon": len(en_curso),
           "evaluados": len(todas), "sin_precio": sin_precio,
           "en_rango": len(en_rango),
           "en_rango_por_deporte": {d: sum(o.deporte == d for o in en_rango)
                                    for d in ("futbol", *ext.DEPORTES)},
           "plan": [{"reto_id": r, "nuevo_de": n, **_opcion_json(o)}
                    for r, n, escalones in plan for o in escalones]}
    if dry_run:
        mejores = sorted(en_rango, key=lambda o: o.ev, reverse=True)[:12]
        out["mejores_en_rango"] = [_opcion_json(o) for o in mejores]
        return out

    for reto_id, nuevo_de, escalones in plan:
        if reto_id is None:
            t_cuota = float(nuevo_de)
            pasos_obj = es.PASOS[t_cuota]
            reto_id = query_one(
                """INSERT INTO escalera_retos (stake_inicial, pasos_objetivo, cuota_min, cuota_max,
                                               ev_min, freeroll_x, prob_objetivo, dias_max, target_cuota)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING reto_id""",
                (es.STAKE, pasos_obj, es.CUOTA_PASO[0], es.CUOTA_MAX, es.EV_MIN, es.FREEROLL_X,
                 round(es.prob_completar(t_cuota, pasos_obj), 4), es.DIAS_MAX, t_cuota)
            )["reto_id"]
        for o in escalones:
            _insertar_paso(reto_id, o)
    log.info("Escalera: %s", out)
    return out


def _insertar_paso(reto_id: int, o: es.Opcion, reemplaza_paso_id: str | None = None) -> str:
    siguiente = query_one("SELECT coalesce(max(paso), 0) + 1 AS n FROM escalera_pasos "
                          "WHERE reto_id = %s", (reto_id,))["n"]
    evento_id, sport, inicio, local, visitante = o.evento or (None,) * 5
    match_id = None if o.evento else o.match_id
    row = query_one(
        """INSERT INTO escalera_pasos (reto_id, paso, match_id, market, selection, line, prob,
                                       fair_price, price, book, odds_source, odds_as_of,
                                       deporte, evento_id, evento_sport, evento_inicio,
                                       evento_local, evento_visitante, kickoff_utc,
                                       reemplaza_paso_id)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
                   (SELECT kickoff_utc FROM matches WHERE match_id = %s),
                   %s)
           RETURNING paso_id""",
        (reto_id, siguiente, match_id, o.cand.market, o.cand.selection,
         o.cand.line, round(o.cand.prob, 6), round(1.0 / o.cand.prob, 4), o.price, o.book,
         o.odds_source, o.odds_as_of, o.deporte, evento_id, sport, inicio, local, visitante,
         match_id, reemplaza_paso_id))
    return str(row["paso_id"]) if row else ""


def reemplazar_nulos(now: datetime | None = None, dry_run: bool = False,
                     seal: bool = True, git_push: bool = True) -> dict:
    """Liquida pendientes y cubre al instante los retos activos cuyo último escalón quedó 'void'."""
    if dry_run:
        return _reemplazar_nulos(now, True, seal, git_push)
    with _turno():
        return _reemplazar_nulos(now, False, seal, git_push)


def _reemplazar_nulos(now: datetime | None, dry_run: bool, seal: bool, git_push: bool) -> dict:
    now = now or datetime.now(timezone.utc)
    hoy = now.astimezone(timezone.utc).date()
    if not settings.escalera_enabled and not dry_run:
        return {"estado": "desactivado"}
    if not dry_run and not hashchain.lote_lleva_escalera(hoy):
        return {"estado": "sin_corte",
                "motivo": "LOTE_ESCALERA_DESDE no fijada o posterior a hoy: no se reemplaza nada"}

    settled = settle_pending(now)["settled"] if not dry_run else 0
    ocupados: set[str] = set()
    candidatos_reto: list[tuple[dict, list[dict], dict, dict]] = []
    for reto in _retos():
        pasos = _pasos(reto["reto_id"])
        st = estado_reto(reto, pasos, now)
        if st["estado"] in es.CERRADOS:
            continue
        ocupados |= {p["match_id"] for p in pasos if p["outcome"] is None and p.get("match_id")}
        if st["estado"] != "en_curso" or not pasos:
            continue
        ultimo = pasos[-1]
        if ultimo["outcome"] == "void":
            candidatos_reto.append((reto, pasos, st, ultimo))

    if not candidatos_reto:
        return {"estado": "sin_reemplazos", "settled": settled, "reemplazados": 0, "plan": []}

    todas, sin_precio = _evaluar_opciones(now)
    elegidos: list[tuple[dict, dict, es.Opcion]] = []
    for reto, pasos, st, void_paso in sorted(candidatos_reto, key=lambda item: -item[2]["ganados"]):
        abierto = _abierto(reto, pasos, st["ganados"], st["saldo"] + st["retirado"], now)
        usados_reto = ocupados | {p["match_id"] for p in pasos if p.get("match_id")}
        elegida = es.elegir(todas, abierto, usados_reto)
        if elegida is None:
            continue
        ocupados.add(elegida.match_id)
        elegidos.append((reto, void_paso, elegida))

    out = {"estado": "reemplazado" if elegidos else "sin_candidato",
           "settled": settled,
           "retos_con_nulo": len(candidatos_reto),
           "reemplazados": 0,
           "evaluados": len(todas),
           "sin_precio": sin_precio,
           "plan": [{"reto_id": reto["reto_id"],
                     "reemplaza_paso": void_paso["paso"],
                     **_opcion_json(op)} for reto, void_paso, op in elegidos]}
    if dry_run or not elegidos:
        return out

    sellados = []
    for item, (reto, void_paso, op) in zip(out["plan"], elegidos):
        nuevo_paso_id = _insertar_paso(reto["reto_id"], op, reemplaza_paso_id=str(void_paso["paso_id"]))
        item["paso_id"] = nuevo_paso_id
        if seal and nuevo_paso_id:
            receipt = hashchain.seal_escalera(nuevo_paso_id, git_push=git_push)
            if not receipt:
                from . import telegram as tg
                tg.alert(f"Escalera: escalón de reemplazo {nuevo_paso_id} (reto #{reto['reto_id']}) SIN SELLAR.")
            else:
                item["chain_sha256"] = receipt.get("chain_sha256")
                sellados.append(nuevo_paso_id)
        out["reemplazados"] += 1
    log.info("Escalera reemplazo intradía: %s", out)
    return out


def _opcion_json(o: es.Opcion) -> dict:
    return {"match_id": o.match_id, "deporte": o.deporte, "market": o.cand.market,
            "selection": o.cand.selection,
            "line": o.cand.line, "prob": round(o.cand.prob, 4), "price": o.price,
            "book": o.book, "ev_pct": round(o.ev * 100, 2)}


# --------------------------------------------------------------------------
# Liquidación e informe
# --------------------------------------------------------------------------

# Córners y tarjetas llegan con las estadísticas del partido. Si pasado este
# margen siguen sin llegar, el escalón se da por nulo (no se adivina).
MARGEN_SIN_ESTADISTICAS = timedelta(hours=72)


def total_estadistico(market: str, r: dict) -> int | None:
    """Córners, o tarjetas = amarillas + rojas, una por tarjeta (db/046)."""
    if market == "corners_home":
        return None if r["home_corners"] is None else int(r["home_corners"])
    if market == "corners_away":
        return None if r["away_corners"] is None else int(r["away_corners"])
    if market == "corners":
        vals = (r["home_corners"], r["away_corners"])
    else:
        vals = (r["home_yellow"], r["away_yellow"])
        if None in vals:
            return None
        vals = (*vals, r["home_red"] or 0, r["away_red"] or 0)
    return None if None in vals else int(sum(vals))


def resultado(r: dict, now: datetime) -> tuple | None:
    """(outcome, goles local, goles visitante, valor) o None si aún no se puede liquidar."""
    ko_orig = r.get("kickoff_original") or r["kickoff_utc"]
    movido = abs(r["kickoff_utc"] - ko_orig) > ESCALERA_MARGEN_APLAZADO
    if r["status"] == "postponed":
        return ("void", None, None, None) if ko_orig < now - ESCALERA_MARGEN_APLAZADO else None
    if movido or r["status"] != "finished" or r["home_goals"] is None:
        return ("void", None, None, None) if ko_orig < now - ESCALERA_MARGEN_APLAZADO else None
    hg, ag = int(r["home_goals"]), int(r["away_goals"])
    if r["market"] in es.ESTADISTICOS:
        total = total_estadistico(r["market"], r)
        if total is None:
            if ko_orig < now - MARGEN_SIN_ESTADISTICAS:
                return ("void", None, None, None)
            return None
        line = float(r["line"])
        gana = total > line if r["selection"] == "over" else total < line
        return ("win" if gana else "loss", hg, ag, total)
    outcome, _, _ = _settle_outcome(r["market"], r["selection"], r["line"], hg, ag)
    # Las líneas de la escalera son enteras o medias: no hay medias ganadas.
    if outcome not in ("win", "loss", "push"):
        return ("void", None, None, None)
    return (outcome, hg, ag, None)


def settle_pending(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    rows = query(
        """SELECT p.paso_id, p.market, p.selection, p.line, m.status, m.kickoff_utc,
                  coalesce(p.kickoff_utc, m.kickoff_utc) AS kickoff_original,
                  m.home_goals, m.away_goals, m.home_corners, m.away_corners,
                  m.home_yellow, m.away_yellow, m.home_red, m.away_red
           FROM escalera_pasos p
           JOIN matches m ON m.match_id = p.match_id
           LEFT JOIN escalera_resultados r ON r.paso_id = p.paso_id
           WHERE r.paso_id IS NULL
             AND NOT EXISTS (SELECT 1 FROM escalera_cierres c WHERE c.reto_id = p.reto_id)
             AND ((m.status = 'finished' AND m.home_goals IS NOT NULL)
                  OR coalesce(p.kickoff_utc, m.kickoff_utc) < %s)""",
        (now - ESCALERA_MARGEN_APLAZADO,))
    n = 0
    for r in rows:
        res = resultado(r, now)
        if res is None:
            continue
        n += execute(
            """INSERT INTO escalera_resultados (paso_id, outcome, home_goals, away_goals, valor)
               VALUES (%s,%s,%s,%s,%s) ON CONFLICT (paso_id) DO NOTHING""",
            (r["paso_id"], *res)) or 0
    externos = query(
        """SELECT p.paso_id, p.deporte, p.evento_id, p.evento_inicio, p.evento_local,
                  p.evento_visitante, p.selection, p.book, p.market, p.line
           FROM escalera_pasos p
           LEFT JOIN escalera_resultados r ON r.paso_id = p.paso_id
           WHERE r.paso_id IS NULL AND p.evento_id IS NOT NULL AND p.evento_inicio < %s
             AND NOT EXISTS (SELECT 1 FROM escalera_cierres c WHERE c.reto_id = p.reto_id)""",
        (now - timedelta(hours=3),))
    if externos:
        with ext.respaldo_tenis_activo():
            for r in externos:
                res = ext.resultado(r, now)
                if res is None:
                    continue
                if res[0] == "void" and ext.sin_filas_de_resultado(r, now):
                    # Se anula igual (si no, el reto no expiraría nunca), pero se avisa: no es un partido
                    # anulado, es que ni PropLine ni el respaldo trajeron resultado y la fila es inmutable.
                    from . import telegram as tg
                    tg.alert(f"Escalera: escalón anulado SIN resultado en PropLine ({r['deporte']} {r['evento_local']} "
                             f"vs {r['evento_visitante']}, evento {r['evento_id']}). Revisar el resultado real a mano.")
                n += execute(
                    """INSERT INTO escalera_resultados (paso_id, outcome, home_goals, away_goals, valor, fuente)
                       VALUES (%s,%s,%s,%s,%s,'propline') ON CONFLICT (paso_id) DO NOTHING""",
                    (r["paso_id"], *res)) or 0
    return {"settled": n}


def _texto_otro_deporte(market: str, selection: str, line, local: str, visitante: str, deporte: str) -> str | None:
    """Hándicap y total de NBA (puntos) y tenis (juegos); None si el mercado no es de esos."""
    if line is None or market not in ("totals", "spreads", "total_games", "handicap_games"):
        return None
    unidad = "puntos" if deporte == "nba" else "juegos"
    if market in ("totals", "total_games"):
        return f"{'Más' if selection == 'over' else 'Menos'} de {abs(float(line)):g} {unidad}".replace(".", ",")
    equipo = local if selection == "home" else visitante
    return f"{equipo} {float(line):+g} (hándicap de {unidad})".replace(".", ",")


def texto(market: str, selection: str, line, local: str, visitante: str, deporte: str = "futbol") -> str:
    if deporte != "futbol":
        otro = _texto_otro_deporte(market, selection, line, local, visitante, deporte)
        if otro is not None:
            return otro
    if market == "spreads":
        return es.texto_handicap(selection, float(line), local, visitante)
    if market in es.ESTADISTICOS:
        return es.texto_total(market, selection, float(line), local, visitante)
    if market == "btts":
        return es.texto_btts(selection)
    return ap.texto(market, selection, line, local, visitante)  # incluye double_chance


def _paso_publico(p: dict) -> dict:
    return {"paso": p["paso"], "match_id": p["match_id"], "league_id": p["league_id"],
            "deporte": p.get("deporte", "futbol"),
            "kickoff_utc": p["kickoff_utc"], "local": p["local"], "visitante": p["visitante"],
            "texto": texto(p["market"], p["selection"], p["line"], p["local"], p["visitante"],
                           p.get("deporte") or "futbol"),
            "market": p["market"],
            # La app reconstruye el texto en el idioma del usuario desde estos campos
            # (`pick_labels.dart`); `texto` sigue siendo el español.
            "selection": p["selection"],
            "line": None if p["line"] is None else float(p["line"]),
            # Misma precisión pública reducida que la línea de alta probabilidad.
            "prob": round(float(p["prob"]), 2), "price": float(p["price"]), "book": p["book"],
            "outcome": p["outcome"],
            "marcador": (f"{p['home_goals']}-{p['away_goals']}"
                         if p["home_goals"] is not None else None),
            # Córners o tarjetas del partido, para enseñar con qué se liquidó.
            "valor": p.get("valor"),
            "batch_date": p.get("batch_date"), "chain_sha256": p.get("chain_sha256")}


def _json_estado(st: dict) -> dict:
    return {k: (str(v) if isinstance(v, Decimal) else v) for k, v in st.items()}


def informe_publico() -> dict:
    retos = query(_SQL_RETOS)
    salida, escalones = [], []
    for reto in retos:
        pasos = _pasos(reto["reto_id"], solo_sellados=True)
        st = estado_reto(reto, pasos)
        escalones += [p for p in pasos if p["outcome"] in ("win", "loss")]
        visibles = pasos if st["estado"] in es.CERRADOS else [p for p in pasos if p["outcome"] != "void"]
        salida.append({"reto_id": reto["reto_id"], "inicio": reto["created_at"],
                       "stake_inicial": str(reto["stake_inicial"]),
                       "pasos_objetivo": reto["pasos_objetivo"],
                       "target_cuota": reto.get("target_cuota"),
                       "cuota_min": reto["cuota_min"], "cuota_max": reto["cuota_max"],
                       "freeroll_x": reto["freeroll_x"],
                       # None: reto de la regla anterior. `prob_reto`: ∏ p de sus escalones,
                       # solo cerrado (abierto delataría la del escalón VIP en juego).
                       "prob_objetivo": reto.get("prob_objetivo"),
                       "prob_reto": (round(prob_reto(pasos), 4)
                                     if pasos and st["estado"] in es.CERRADOS else None),
                       "dias_max": reto.get("dias_max"),
                       "regla": "cobro" if es_de_cobro(reto) else "anterior",
                       # Probabilidad de llegar al objetivo desde el saldo actual (abiertos de cobro).
                       "prob_completar": (round(es.prob_completar(
                           float(reto["target_cuota"]), int(reto["pasos_objetivo"]), st["ganados"],
                           st["saldo"] + st["retirado"]), 4)
                           if es_de_cobro(reto) and st["estado"] not in es.CERRADOS else None),
                       **_json_estado(st),
                       "pasos": [_paso_publico(p) for p in visibles]})
    cerrados = [r for r in salida if r["estado"] in es.CERRADOS]
    actuales = [r for r in salida if r["estado"] not in es.CERRADOS]
    nuevos = [r for r in cerrados if r["prob_objetivo"] is not None]
    resueltos = [r for r in nuevos if r["estado"] != "expirado" and r["prob_reto"] is not None]
    acumulado, serie = Decimal("0"), []
    for r in cerrados:
        acumulado += Decimal(r["ganancia"])
        serie.append({"reto_id": r["reto_id"], "ganancia": r["ganancia"], "acumulado": str(acumulado)})
    return {
        "activo": settings.escalera_enabled,
        "reglas": {"cuota_min": es.CUOTA_MIN, "cuota_max": es.CUOTA_MAX,
                   "longitudes": list(es.LONGITUDES), "targets": list(es.TARGETS),
                   "max_escalones": es.MAX_ESCALONES, "prob_reto": es.PROB_RETO,
                   "prob_min": es.PROB_MIN_PASO,
                   "cuota_paso": list(es.CUOTA_PASO),
                   "pasos": {f"{t:g}": n for t, n in es.PASOS.items()},
                   "prob_objetivos": {f"{t:g}": round(es.prob_completar(t, n), 4)
                                      for t, n in es.PASOS.items()},
                   "prob_max": es.PROB_MAX, "por_dia": es.POR_DIA, "dias_max": es.DIAS_MAX,
                   "umbrales": {str(n): round(es.umbral(es.PROB_RETO, 1.0, n), 4)
                                for n in (2, 3, 4, 5, 6, 7, 8, 9, 10)},
                   "stake": str(es.STAKE), "freeroll_x": es.FREEROLL_X, "ev_min": es.EV_MIN,
                   "lineas_handicap": list(es.LINEAS_HANDICAP)},
        "actuales": actuales,
        "historial": list(reversed(cerrados)),
        "resumen": es.resumen(cerrados),
        # Los retos al 80 % aparte de los de la regla anterior: no se mezclan.
        # Lo prometido se compara con los que se resolvieron (los expirados no llegaron).
        "regla_80": {**es.resumen(nuevos),
                     "prob_media": (round(sum(r["prob_reto"] for r in resueltos) / len(resueltos) * 100, 1)
                                    if resueltos else None)},
        # Por objetivo de cobro, solo con la regla vigente: un ×4,5 anterior cobraba ×3,9.
        "por_longitud": {f"{t:g}": es.resumen([r for r in cerrados if r["regla"] == "cobro"
                                               and float(r["target_cuota"]) == t]) for t in es.TARGETS},
        "serie": serie,
        "escalones": {"n": len(escalones),
                      "aciertos": sum(1 for p in escalones if p["outcome"] == "win"),
                      "prob_media": (round(sum(float(p["prob"]) for p in escalones)
                                           / len(escalones) * 100, 1) if escalones else None)},
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    a = argparse.ArgumentParser(description="Reto escalera")
    a.add_argument("accion", choices=["preview", "settle", "informe", "reemplazar"])
    accion = a.parse_args().accion
    out = {"preview": lambda: select_and_persist(dry_run=True),
           "settle": settle_pending, "informe": informe_publico,
           "reemplazar": reemplazar_nulos}[accion]()
    print(json.dumps(out, indent=2, ensure_ascii=False, default=str))
