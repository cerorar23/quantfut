"""Exporta SELECT a un archivo local nuevo usando NBA_DB_DSN_LECTOR; no entrena ni publica.

Donde falta la caja de equipo (la oficial no llega siempre), suma la de los jugadores de una sola fuente. En los partidos con ambas,
tiros y rebotes coinciden en el 98-100 % y las pérdidas también desde 2026-27; en 2025-26 la oficial añadía unas 0,7 de equipo.
"""
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from nba.api.estadisticas import ventana_regular
from nba.v2.duracion import minutos_partido

DE_JUGADORES = ('minutos', 'tiros_campo_intentados', 'tiros_libres_intentados', 'rebotes_ofensivos', 'perdidas')

CONSULTA = """
WITH juegos AS (
 SELECT e.entidad_id,e.fecha_juego_et,e.temporada,(e.atributos->>'local')::bigint lo,(e.atributos->>'visitante')::bigint vi
 FROM nba.entidad e WHERE e.tipo='partido' AND e.canonica_id=e.entidad_id AND e.fecha_juego_et < %(fecha)s
), elegido AS (
 SELECT DISTINCT ON (d.partido_id,d.entidad_id,m.nombre) d.partido_id,d.entidad_id,m.nombre,d.valor,d.recibido_en
 FROM juegos j JOIN nba.dato d ON d.partido_id=j.entidad_id AND d.entidad_id IN(j.lo,j.vi)
 JOIN nba.metrica m USING(metrica_id) JOIN nba.fuente f USING(fuente)
 WHERE d.fase='final' AND d.periodo=0 AND d.recibido_en<=%(corte)s
 AND m.nombre IN('puntos','posesiones','minutos','tiros_campo_intentados','tiros_libres_intentados','rebotes_ofensivos','perdidas')
 ORDER BY d.partido_id,d.entidad_id,m.nombre,f.prioridad,d.recibido_en DESC,d.dato_id DESC
), lados AS (
 SELECT partido_id,entidad_id,jsonb_object_agg(nombre,valor) valores,max(recibido_en) recibido_en
 FROM elegido GROUP BY partido_id,entidad_id
)
SELECT j.entidad_id,j.fecha_juego_et,j.temporada,tl.id_en_fuente,tv.id_en_fuente,l.valores,v.valores,l.recibido_en,v.recibido_en
FROM juegos j JOIN nba.entidad tl ON tl.entidad_id=j.lo JOIN nba.entidad tv ON tv.entidad_id=j.vi
JOIN lados l ON l.partido_id=j.entidad_id AND l.entidad_id=j.lo
JOIN lados v ON v.partido_id=j.entidad_id AND v.entidad_id=j.vi
WHERE l.valores ? 'puntos' AND v.valores ? 'puntos'
ORDER BY j.fecha_juego_et,j.entidad_id
"""

# Una fila por partido, fuente y equipo; `completos` = jugadores con minutos que traen todas las métricas.
CONSULTA_JUGADORES = """
WITH ultimo AS (
 SELECT DISTINCT ON (d.partido_id,d.entidad_id,d.fuente,m.nombre) d.partido_id,d.entidad_id,d.fuente,m.nombre,d.valor,d.recibido_en
 FROM nba.dato d JOIN nba.metrica m USING(metrica_id) JOIN nba.entidad e ON e.entidad_id=d.entidad_id AND e.tipo='jugador'
 WHERE d.partido_id=ANY(%(partidos)s) AND d.fase='final' AND d.periodo=0 AND d.recibido_en<=%(corte)s
 AND m.nombre IN('equipo_del_jugador','puntos','minutos','tiros_campo_intentados','tiros_libres_intentados','rebotes_ofensivos','perdidas')
 ORDER BY d.partido_id,d.entidad_id,d.fuente,m.nombre,d.recibido_en DESC,d.dato_id DESC
), jugador AS (
 SELECT partido_id,entidad_id,fuente,jsonb_object_agg(nombre,valor) v,max(recibido_en) recibido_en FROM ultimo GROUP BY 1,2,3
)
SELECT j.partido_id,j.fuente,t.id_en_fuente,count(*),
 count(*) FILTER (WHERE v ?& ARRAY['puntos','tiros_campo_intentados','tiros_libres_intentados','rebotes_ofensivos','perdidas']),
 jsonb_build_object('puntos',sum((v->>'puntos')::float),'minutos',sum((v->>'minutos')::float),
  'tiros_campo_intentados',sum((v->>'tiros_campo_intentados')::float),'tiros_libres_intentados',sum((v->>'tiros_libres_intentados')::float),
  'rebotes_ofensivos',sum((v->>'rebotes_ofensivos')::float),'perdidas',sum((v->>'perdidas')::float)),
 max(j.recibido_en)
FROM jugador j JOIN nba.fuente f USING(fuente) JOIN nba.entidad t ON t.entidad_id=(v->>'equipo_del_jugador')::float::bigint
WHERE (v->>'minutos')::float>0
GROUP BY j.partido_id,j.fuente,t.id_en_fuente,f.prioridad ORDER BY j.partido_id,f.prioridad
"""


def sin_caja(fila):
    """Falta la caja de algún equipo y es temporada regular o posterior: la pretemporada no entrena."""
    fecha, temporada, lados = fila[1], fila[2], fila[5:7]
    return (any(v.get(k) is None for v in lados for k in DE_JUGADORES if not (k != 'minutos' and v.get('posesiones') is not None))
            and fecha >= ventana_regular(temporada)[0])


def completar(filas, cajas):
    """Rellena los partidos sin caja con la primera fuente (por prioridad) cuya suma cuadre en los dos equipos."""
    fuentes = defaultdict(dict)
    for pid, fuente, tri, jugadores, completos, suma, recibido in cajas:
        fuentes[pid].setdefault(fuente, {})[tri] = (jugadores == completos, suma, recibido)
    salida, recuperados = [], Counter()
    for fila in filas:
        fila = list(fila)
        if sin_caja(fila):
            for fuente, equipos in fuentes.get(fila[0], {}).items():
                if set(equipos) != {fila[3], fila[4]}:
                    continue
                lados = [equipos[fila[3]], equipos[fila[4]]]
                duracion = {minutos_partido(s['minutos']) for _, s, _ in lados}
                if (all(ok for ok, _, _ in lados) and len(duracion) == 1 and None not in duracion
                        and all(s['puntos'] == fila[5 + i]['puntos'] for i, (_, s, _) in enumerate(lados))):
                    for i, (_, suma, recibido) in enumerate(lados):
                        # Se sustituye la caja entera: nunca se mezclan métricas de dos orígenes.
                        fila[5 + i] = dict({k: suma[k] for k in ('puntos', *DE_JUGADORES)}, suma_de_jugadores=fuente)
                        fila[7 + i] = max(fila[7 + i], recibido)
                    recuperados[fuente] += 1
                    break
            else:
                recuperados['sin_recuperar'] += 1
        salida.append(fila)
    return salida, dict(recuperados)


def exportar(db, destino):
    with db.transaction():
        db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        corte = db.execute('SELECT clock_timestamp()').fetchone()[0]
        filas = db.execute(CONSULTA, {'corte':corte,'fecha':corte.astimezone(ZoneInfo('America/New_York')).date()}).fetchall()
        cajas = db.execute(CONSULTA_JUGADORES, {'corte':corte,'partidos':[f[0] for f in filas if sin_caja(f)]}).fetchall()
    filas, recuperados = completar(filas, cajas)
    # Exclusivo: no pisa una exportación ni muestra credenciales.
    with destino.open('x', encoding='utf8') as f:
        json.dump(dict(captured_at_utc=corte.isoformat(),query=CONSULTA+';'+CONSULTA_JUGADORES,sin_caja_de_equipo=recuperados,rows=filas),f,default=lambda x:x.isoformat())
    return dict(partidos=len(filas), sin_caja_de_equipo=recuperados)


if __name__ == '__main__':
    with psycopg.connect(os.environ['NBA_DB_DSN_LECTOR']) as db:
        print(json.dumps(exportar(db, Path(sys.argv[1]))))
