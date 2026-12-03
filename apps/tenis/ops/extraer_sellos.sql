-- Sellos de tenis v2 con sus resultados de TML, como un JSON (3-dic-2026). Solo lectura.
-- Los partidos de PropLine no traen resultado: el resultado llega con la carga semanal de TML como OTRO partido. Se enlazan por el
-- mismo par de jugadores (orden canonico por id, igual en ambos) con la edicion a +-14 dias del inicio efectivo; si un sello encuentra
-- mas de un partido de TML (el mismo par en dos torneos cercanos) es ambiguo y `medir_sellos.py` lo deja fuera.
-- Uso (VPS): docker exec -i tenis-db psql -U tenis_admin -d tenis -At -f - < extraer_sellos.sql > sellos_tml.json
SELECT json_agg(x) FROM (
  SELECT s.pronostico_id, s.partido_id, s.version_modelo, s.sellado_en, p.jugador_1, p.jugador_2,
         tenis.inicio_efectivo(p.partido_id) AS inicio,
         s.entradas->>'pi_base' AS pi_base, s.entradas->>'pi_modelo' AS pi_modelo, s.entradas->>'edad_dif' AS edad_dif,
         s.entradas->>'circuito' AS circuito, s.entradas->>'superficie' AS superficie, s.entradas->>'historia_corta' AS historia_corta,
         s.distribucion->'mercados' AS mercados,
         (SELECT json_agg(json_build_object('tml_partido', t.partido_id, 'lunes', e.lunes_semana, 'ronda', t.ronda, 'estado', r.estado,
                  'ganador', r.ganador, 'retira', r.retira, 'sets', r.sets, 'sets_completos', r.sets_completos)
                  ORDER BY abs(e.lunes_semana - tenis.inicio_efectivo(p.partido_id)::date))
            FROM tenis.partido t JOIN tenis.edicion e USING (edicion_id) JOIN tenis.resultado r ON r.partido_id = t.partido_id
           WHERE t.fuente = 'tml' AND t.jugador_1 = p.jugador_1 AND t.jugador_2 = p.jugador_2
             AND abs(e.lunes_semana - tenis.inicio_efectivo(p.partido_id)::date) <= 14) AS resultados_tml
  FROM tenis.pronostico s JOIN tenis.partido p USING (partido_id)
  ORDER BY s.pronostico_id
) x;
