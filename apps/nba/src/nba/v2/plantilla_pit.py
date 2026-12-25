"""Plantilla de un partido en un corte (punto en el tiempo): quién puede jugar, su último parte oficial y sus últimos partidos.

Misma regla de visibilidad que `pit.instantanea`: solo partidos de fecha ANTERIOR a la del pronosticado y recepción acreditada.
El parte oficial (`estado_disponibilidad`, fuente
`nba_oficial`) es el último con `recibido_en <= corte`. Candidatos de un equipo: quienes jugaron en sus últimos 10 partidos y cuyo último
partido jugado fue con ese equipo, más los nombrados en el parte cuyo último equipo es este; se exigen al menos 5 partidos jugados.
El PDF del parte no trae id de jugador: su entidad (`nombre:<normalizado>`) no es la de la caja, así que se cruza por nombre normalizado
y solo dentro de los dos equipos del partido (`cruzar_parte`). `nba.entidad` es inmutable: la unión se hace al leer, no reescribiéndola.
Por lo mismo, si las fuentes dejaron a una persona repartida en dos canónicas, sus cajas se juntan aquí (`unir_identidades`).
"""
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta, UTC
import hashlib
import json

from .pit import Instantanea

VENTANA_EQUIPO = 10
V = 30                                    # partidos de historia por jugador
MIN_PARTIDOS = 5
TOLERANCIA_HUELLA = 0.5                 # minutos: las dos fuentes de una misma caja coinciden (diferencia medida: 0,00)
MINUTOS_MAXIMOS = 60.0                  # un partido con más de 60 minutos de un jugador es un dato corrupto
DIAS_ATRAS = 2200                       # el modelo validado usa los últimos 30 partidos sin límite de edad (todo el archivo desde 2021)
METRICAS = ("minutos", "puntos", "rebotes", "asistencias", "triples_anotados")

Q_PLANTEL = """
SELECT d.entidad_id, array_agg(DISTINCT d.partido_id) FROM nba.dato d JOIN nba.metrica m ON m.metrica_id = d.metrica_id AND m.nombre = 'minutos'
JOIN nba.dato t ON t.partido_id = d.partido_id AND t.entidad_id = d.entidad_id AND t.valor = %(equipo)s
JOIN nba.metrica mt ON mt.metrica_id = t.metrica_id AND mt.nombre = 'equipo_del_jugador'
WHERE d.partido_id = ANY(%(pids)s) AND d.fase = 'final' AND d.valor > 0
  AND d.recibido_en <= %(corte)s AND t.recibido_en <= %(corte)s
  AND NOT EXISTS (SELECT 1 FROM nba.captura c WHERE c.captura_id IN (d.captura_id, t.captura_id) AND (c.recibido_en IS NULL OR c.recibido_en > %(corte)s))
GROUP BY d.entidad_id
"""

Q_PARTE = """
SELECT DISTINCT ON (d.entidad_id) d.entidad_id, d.etiqueta, d.recibido_en
FROM nba.dato d JOIN nba.metrica m ON m.metrica_id = d.metrica_id AND m.nombre = 'estado_disponibilidad'
WHERE d.partido_id = %(partido)s AND d.fuente = 'nba_oficial' AND d.recibido_en <= %(corte)s
  AND NOT EXISTS (SELECT 1 FROM nba.captura c WHERE c.captura_id = d.captura_id AND (c.recibido_en IS NULL OR c.recibido_en > %(corte)s))
ORDER BY d.entidad_id, d.recibido_en DESC, d.dato_id DESC
"""

Q_HOMONIMOS = """
SELECT DISTINCT p.entidad_id, c.canonica_id FROM nba.entidad p
JOIN nba.entidad c ON c.tipo = 'jugador' AND c.atributos->>'nombre_norm' = p.atributos->>'nombre_norm'
WHERE p.entidad_id = ANY(%(ids)s) AND p.tipo = 'jugador'
"""

Q_ULTIMO_EQUIPO = """
SELECT DISTINCT ON (t.entidad_id) t.entidad_id, t.valor::bigint
FROM nba.dato t JOIN nba.metrica mt ON mt.metrica_id = t.metrica_id AND mt.nombre = 'equipo_del_jugador'
JOIN nba.entidad e ON e.entidad_id = t.partido_id
WHERE t.entidad_id = ANY(%(jug)s) AND e.fecha_juego_et < %(fecha)s AND t.recibido_en <= %(corte)s
  AND NOT EXISTS (SELECT 1 FROM nba.captura c WHERE c.captura_id = t.captura_id AND (c.recibido_en IS NULL OR c.recibido_en > %(corte)s))
  AND EXISTS (SELECT 1 FROM nba.dato dm JOIN nba.metrica mm ON mm.metrica_id = dm.metrica_id AND mm.nombre = 'minutos'
              WHERE dm.partido_id = t.partido_id AND dm.entidad_id = t.entidad_id AND dm.valor > 0 AND dm.fase = 'final'
                AND dm.periodo = 0 AND dm.recibido_en <= %(corte)s
                AND NOT EXISTS (SELECT 1 FROM nba.captura c WHERE c.captura_id = dm.captura_id AND (c.recibido_en IS NULL OR c.recibido_en > %(corte)s)))
ORDER BY t.entidad_id, e.fecha_juego_et DESC, t.dato_id DESC
"""

Q_HISTORIA = """
SELECT d.entidad_id, e.fecha_juego_et, d.partido_id, m.nombre, d.valor, f.prioridad, d.recibido_en, d.dato_id, d.fuente
FROM nba.dato d JOIN nba.metrica m ON m.metrica_id = d.metrica_id JOIN nba.entidad e ON e.entidad_id = d.partido_id
JOIN nba.fuente f ON f.fuente = d.fuente
WHERE d.entidad_id = ANY(%(jug)s) AND m.nombre = ANY(%(metricas)s) AND d.fase = 'final' AND d.periodo = 0
  AND e.fecha_juego_et < %(fecha)s AND e.fecha_juego_et >= %(desde)s AND d.recibido_en <= %(corte)s
  AND NOT EXISTS (SELECT 1 FROM nba.captura c WHERE c.captura_id = d.captura_id AND (c.recibido_en IS NULL OR c.recibido_en > %(corte)s))
"""


@dataclass(frozen=True)
class JugadorPlantilla:
    id: int
    nombre: str
    estado: str | None
    minutos: tuple                         # de más antiguo a más reciente
    stats: tuple                           # una tupla (puntos, rebotes, asistencias, triples) por partido
    presencia: float = 0.0                 # parte de los últimos `VENTANA_EQUIPO` partidos de su equipo que jugó


@dataclass(frozen=True)
class Plantilla:
    partido_id: int
    corte: object
    lados: dict                            # {"local": (JugadorPlantilla, ...), "visitante": (...)}
    version_datos: str


def cruzar_parte(parte, homonimos: dict, lado_de: dict) -> dict:
    """{jugador del partido: último estado}. `parte` = [(entidad, estado, recibido_en)]; `homonimos` = {entidad: canónicos con su nombre};
    `lado_de` = {jugador: lado} de los dos equipos. Si el nombre está en ambos equipos solo vale el id exacto: no se adivina."""
    estados = {}
    for entidad, estado, _ in sorted(parte, key=lambda f: (f[2], f[0])):
        aqui = {j for j in homonimos.get(entidad, set()) | {entidad} if j in lado_de}
        if len({lado_de[j] for j in aqui}) > 1:
            aqui &= {entidad}
        estados.update(dict.fromkeys(aqui, estado))
    return estados


def unir_identidades(normas: dict, lado_de: dict, cajas: dict, prioridad: dict) -> dict:
    """{identidad repetida: la que manda}. `cajas` = {jugador: {partido: (minutos, fuentes)}}; manda la de mejor `prioridad` y, a igualdad, la más antigua.
    El nombre no basta: mismo lado, algún partido en común, los mismos minutos en todos ellos y ninguna fuente que dé los dos ids en un partido
    (eso son dos personas). Sin prueba no se une."""
    def misma_persona(a, b):
        comunes = cajas[a].keys() & cajas[b].keys()
        return bool(comunes) and all(abs(cajas[a][p][0] - cajas[b][p][0]) <= TOLERANCIA_HUELLA and not cajas[a][p][1] & cajas[b][p][1]
                                     for p in comunes)
    grupos = defaultdict(list)
    for jug in sorted((j for j in lado_de if normas.get(j) and cajas.get(j)), key=lambda j: (prioridad[j], j)):
        grupos[(lado_de[jug], normas[jug])].append(jug)
    manda = {}
    for jugs in grupos.values():
        principales = []
        for jug in jugs:
            iguales = [p for p in principales if misma_persona(p, jug)]
            if len(iguales) == 1:
                manda[jug] = iguales[0]
            else:
                principales.append(jug)
    return manda


def plantilla(db, inst: Instantanea) -> Plantilla:
    corte, fecha = inst.corte, inst.fecha
    equipos = db.execute("SELECT (atributos->>'local')::bigint, (atributos->>'visitante')::bigint FROM nba.entidad WHERE entidad_id = %s",
                         (inst.partido_id,)).fetchone()
    por_lado = {"local": (equipos[0], inst.local), "visitante": (equipos[1], inst.visitante)}
    parte = db.execute(Q_PARTE, {"partido": inst.partido_id, "corte": corte}).fetchall()
    homonimos = defaultdict(set)
    for entidad, canonico in db.execute(Q_HOMONIMOS, {"ids": [f[0] for f in parte]}).fetchall() if parte else ():
        homonimos[entidad].add(canonico)
    plantel, disputados = {}, {}
    for lado, (eq_id, tri) in por_lado.items():
        pids = [h[1] for h in inst.historia if tri in (h[2], h[3])][-VENTANA_EQUIPO:]
        filas = db.execute(Q_PLANTEL, {"equipo": eq_id, "pids": pids, "corte": corte}).fetchall() if pids else ()
        plantel[lado] = {jug: set(jugados) for jug, jugados in filas}
        disputados[lado] = len(pids)
    candidatos = set().union(*plantel.values(), *homonimos.values(), {f[0] for f in parte})
    if not candidatos:
        return Plantilla(inst.partido_id, corte, {"local": (), "visitante": ()}, hashlib.sha256(b"[]").hexdigest())
    ultimo = dict(db.execute(Q_ULTIMO_EQUIPO, {"jug": sorted(candidatos), "fecha": fecha, "corte": corte}).fetchall())
    crudo = defaultdict(dict)                    # (jugador, partido) -> {métrica: (prioridad, -recibido, -dato_id, valor)}
    fechas, fuentes = {}, defaultdict(set)
    for jug, f, pid, nombre, valor, prio, rec, dato_id, fuente in db.execute(
            Q_HISTORIA, {"jug": sorted(candidatos), "metricas": list(METRICAS), "fecha": fecha, "desde": fecha - timedelta(days=DIAS_ATRAS),
                         "corte": corte}).fetchall():
        clave = (prio, -rec.timestamp(), -dato_id)
        actual = crudo[(jug, pid)].get(nombre)
        if actual is None or clave < actual[0]:
            crudo[(jug, pid)][nombre] = (clave, valor)
        fechas[(jug, pid)] = f
        if nombre == "minutos":
            fuentes[(jug, pid)].add(fuente)
    partidos_de = defaultdict(list)
    for (jug, pid), mets in crudo.items():
        if "minutos" in mets and mets["minutos"][1] is not None and 0 < mets["minutos"][1] <= MINUTOS_MAXIMOS:     # minutos corruptos: el partido no cuenta
            partidos_de[jug].append((fechas[(jug, pid)], pid, mets))
    lado_de = {jug: lado for lado, (eq_id, _) in por_lado.items() for jug in candidatos if ultimo.get(jug) == eq_id}
    estados = cruzar_parte(parte, homonimos, lado_de)
    nombres, normas = {}, {}
    for jug, nombre, norma in db.execute("SELECT entidad_id, nombre, atributos->>'nombre_norm' FROM nba.entidad WHERE entidad_id = ANY(%s)",
                                         (sorted(candidatos),)).fetchall():
        nombres[jug], normas[jug] = nombre, norma
    cajas = {jug: {pid: (float(m["minutos"][1]), fuentes[(jug, pid)]) for _, pid, m in juegos} for jug, juegos in partidos_de.items()}
    prioridad = {jug: min(m["minutos"][0][0] for _, _, m in juegos) for jug, juegos in partidos_de.items() if juegos}
    repetidas = unir_identidades(normas, lado_de, cajas, prioridad)
    for jug, principal in repetidas.items():
        juntos = {pid: (f, pid, m) for f, pid, m in partidos_de[principal]}
        for f, pid, mets in partidos_de.pop(jug):
            previos = juntos[pid][2] if pid in juntos else {}
            juntos[pid] = (f, pid, {n: min((x[n] for x in (previos, mets) if n in x), key=lambda v: v[0]) for n in previos.keys() | mets.keys()})
        partidos_de[principal] = list(juntos.values())
        jugados = plantel[lado_de[jug]]
        if jug in jugados:
            jugados[principal] = jugados.get(principal, set()) | jugados.pop(jug)
        if jug in estados:
            estados.setdefault(principal, estados[jug])
    candidatos -= repetidas.keys()
    lados = {}
    for lado, (eq_id, tri) in por_lado.items():
        jugadores = []
        for jug in sorted(candidatos):
            if ultimo.get(jug) != eq_id or len(partidos_de[jug]) < MIN_PARTIDOS:
                continue
            if jug not in plantel[lado] and jug not in estados:
                continue
            juegos = sorted(partidos_de[jug], key=lambda x: (x[0], x[1]))[-V:]
            stats = tuple(tuple(float(m[n][1]) if n in m and m[n][1] is not None else float("nan")      # estadística ausente = desconocida, nunca 0
                                for n in ("puntos", "rebotes", "asistencias", "triples_anotados"))
                          for _, _, m in juegos)
            jugadores.append(JugadorPlantilla(jug, nombres.get(jug) or str(jug), estados.get(jug), tuple(float(m["minutos"][1]) for _, _, m in juegos), stats,
                                              len(plantel[lado].get(jug, ())) / max(disputados.get(lado, 0), 1)))
        lados[lado] = tuple(jugadores)
    huella = hashlib.sha256(json.dumps([[l, j.id, j.estado, j.minutos, j.stats, j.presencia] for l, js in sorted(lados.items()) for j in js],
                                       separators=(",", ":")).encode()).hexdigest()
    return Plantilla(inst.partido_id, corte, lados, huella)
