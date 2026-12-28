# Ambos marcan con la probabilidad del mercado (27-dic-2026)

Pedido del titular: ¿por qué hay tan pocos «Ambos marcan» y puede haber más con un motor aparte?

## Causa de que haya pocos

- En la línea del 80 % está apagado (`alta_prob.BTTS_HABILITADOS = ()`): nunca llega al 80 %.
- En la ampliación 62-95 % solo entra el «sí» (`BTTS_EXT`), con la probabilidad de la matriz de Dixon-Coles.
  Dixon-Coles casi nunca da más del 62 % al «sí»: 3 pronósticos en 30 días.

## Medición: Pinnacle sin margen (`escalera_datos.prob_mercado`)

- **Datos:** cuotas de PropLine en `odds_snapshots` del 23-oct al 27-dic, 1.182 partidos terminados en 50 días.
  Se usa la última cotización de cada casa en las 6 h anteriores a la pasada de las 09:00 UTC que elige el partido.
  football-data no trae este mercado, así que no hay historia más larga.
- **Criterio:** el mismo de `alta_prob_calibracion`, fijado antes de ver los datos.
- **Script:** `python -m qf.eval.btts_mercado .local/btts/filas.csv` (consulta de extracción en este documento, abajo).

| Lado | Candidatos 62-95 % | Publicables (con cuota de casa) | Prometido | Real | Diferencia | ¿Pasa? |
|---|---|---|---|---|---|---|
| «Sí» | 358 (7,2/día) | 333 (6,7/día) | 66,63 % | 65,17 % | −1,46 pts | **No** (límite −1,0) |
| «Sí», sin exigir cuota | 358 | — | 66,64 % | 65,64 % | −1,00 pts | Justo en el límite |
| «No» | 7 | 7 | 64,0 % | 42,9 % | — | Sin muestra |

Por tramos, el «sí» publicable pasa todos los tramos que deciden: 62-67 % (n=202, 64,3 → 63,9) y 67-72 % (n=103, 69,1 → 68,0).
Falla solo el déficit global, por 0,46 puntos. El error estándar con n=333 es de unos 2,6 puntos.
En todo el rango, el mercado sobreestima el «sí» en 2,0 puntos durante este periodo (55,8 % real frente a 57,9 % prometido).

**Corrección a lo dicho antes:** el volumen no está en el «no». El mercado casi nunca le da más del 62 % al «no»
(7 veces en 50 días). Está en el «sí»: el mercado lo pone por encima del 62 % en el 30 % de los partidos, mientras que
Dixon-Coles casi nunca lo hace.

## Decisión

Pendiente del titular. Con el criterio fijado, el «sí» por mercado no pasa (−1,46 frente a −1,0). No se despliega sin su visto bueno.

## Extracción (VPS)

```sql
\copy (WITH m AS (SELECT match_id, league_id, kickoff_utc, home_goals, away_goals,
  date_trunc('day', kickoff_utc - interval '15 minutes' - interval '9 hours') + interval '9 hours' AS sel
  FROM matches WHERE status='finished' AND home_goals IS NOT NULL AND kickoff_utc >= '2026-10-23')
SELECT DISTINCT ON (o.match_id, o.bookmaker, o.selection) o.match_id, m.league_id, m.kickoff_utc, m.sel,
  m.home_goals, m.away_goals, o.bookmaker, o.selection, o.price, o.captured_at
FROM odds_snapshots o JOIN m USING (match_id)
WHERE o.market='btts' AND o.source='propline' AND o.captured_at <= m.sel AND o.captured_at >= m.sel - interval '6 hours'
ORDER BY o.match_id, o.bookmaker, o.selection, o.captured_at DESC) TO STDOUT WITH CSV HEADER
```
