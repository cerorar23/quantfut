-- Exportación en bruto para entrenar_reparto_minutos.py. Solo lee; el orden, la prioridad de fuentes y el corte se resuelven en local.
-- docker exec -i nba-db psql -U nba_admin -d nba_datos -f /tmp/exportar_reparto.sql ; los CSV quedan en /tmp/ y se comprimen con gzip.
SET default_transaction_read_only = on;
\copy (SELECT entidad_id, canonica_id, fecha_juego_et AS fecha, temporada, atributos->>'local' AS l, atributos->>'visitante' AS v FROM nba.entidad WHERE tipo = 'partido') TO '/tmp/partidos.csv' WITH CSV HEADER
\copy (SELECT entidad_id, canonica_id, nombre, atributos->>'nombre_norm' AS nn FROM nba.entidad WHERE tipo = 'jugador') TO '/tmp/jugadores.csv' WITH CSV HEADER
\copy (SELECT DISTINCT ON (d.partido_id) d.partido_id, d.valor FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE m.nombre = 'inicio_programado_utc' ORDER BY d.partido_id, d.recibido_en DESC) TO '/tmp/inicio.csv' WITH CSV HEADER
\copy (SELECT d.partido_id, d.entidad_id, d.etiqueta, d.recibido_en FROM nba.dato d JOIN nba.metrica m USING (metrica_id) WHERE m.nombre = 'estado_disponibilidad' AND d.fuente = 'nba_oficial') TO '/tmp/estados.csv' WITH CSV HEADER
\copy (SELECT d.partido_id, d.entidad_id, m.nombre, d.valor, f.prioridad, extract(epoch FROM d.recibido_en)::bigint AS rec FROM nba.dato d JOIN nba.metrica m USING (metrica_id) JOIN nba.fuente f ON f.fuente = d.fuente WHERE d.fase = 'final' AND d.periodo = 0 AND m.nombre IN ('minutos', 'puntos', 'rebotes', 'asistencias', 'triples_anotados', 'equipo_del_jugador')) TO '/tmp/caja.csv' WITH CSV HEADER
