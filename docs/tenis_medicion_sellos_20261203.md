# Tenis v2: precisión real de los sellos frente a los resultados de TML (3-dic-2026)

Primera medición de los pronósticos sellados en producción (17-nov a 3-dic). `ops/extraer_sellos.sql` (solo lectura) + `ops/medir_sellos.py`.

## Cómo se enlaza

Los partidos de PropLine no traen resultado: el resultado llega con la carga semanal de TML como **otro** partido. Se enlazan por el mismo par de jugadores (orden canónico por id, igual en ambos)
con la edición a ±14 días del inicio efectivo. Un sello con más de un partido de TML (el mismo par en dos torneos cercanos) es ambiguo y queda fuera. Retirada sin set completo no liquida (§I.3).

| | |
|---|---|
| Sellos | 118 (todos ATP/Challenger; **ninguno WTA**: sus torneos de PropLine no se resuelven contra TML) |
| Con resultado de TML | 81 (3 ambiguos fuera → **78 medidos**) |
| Sin resultado todavía | 37, con inicio del 22-nov al 3-dic: TML cargó el 30-nov y no llega a esos partidos |

## Resultado (n = 78)

| Ganador | |
|---|---|
| Acierto | 70,5 % |
| Log-loss | 0,623 [0,548; 0,698] (moneda: 0,693) |
| Diferencia con la moneda | −0,071 [−0,141; +0,004] |
| Probabilidad media sellada / frecuencia real | 0,536 / 0,538 |

- **Consistente con lo esperado** (log-loss del walk-forward ≈ 0,63), pero **el intervalo todavía roza el cero**: con 78 partidos no se puede afirmar que bata a la moneda con certeza.
- **Capa de edad** (53 sellos con edad): log-loss sin capa 0,6220, con capa 0,6177; diferencia −0,0043 [−0,0225; +0,0145]. Coincide con el −0,004 del walk-forward, pero el intervalo es 10 veces más ancho que el efecto: ni confirma ni desmiente.
- **Calibración** (tramos del favorito): 0,5-0,6 → real 64 % (n 36); 0,6-0,7 → 81 % (n 21); 0,7-0,8 → 72 % (n 18); 0,8+ → 67 % (n 3). Algo subconfiado en el tramo medio y sin muestra en el alto.
- **Mercados de totales: señal de sesgo a vigilar.** Probabilidad sellada frente a frecuencia real: 3 sets 32 % / 23 %; juegos > 21,5: 46 % / 33 %; juegos > 22,5: 40 % / 28 %. El modelo
  **sobrestima los partidos largos** en esta muestra (diferencias de 9 a 13 puntos, unas 2 desviaciones típicas cada una, y los tres mercados están correlacionados, no son tres pruebas independientes).
  Es lo contrario del sesgo del IID documentado en la literatura (subestima juegos). Con 75 partidos puede ser azar: repetir con más muestra antes de tocar nada.

## Límites (para no leer más de lo que hay)

- 78 partidos de dos semanas, todos de gira menor (Challenger sobre todo): no representa a los ATP 250/500 ni a la WTA.
- La referencia de los mercados de totales es la frecuencia de la propia muestra, optimista para la referencia.
- Sin cuotas de cierre en estos sellos no se mide contra el mercado, solo contra la moneda.
- Para distinguir una mejora de 0,007 de log-loss hacen falta del orden de miles de partidos; con ~40 sellos por semana, eso son meses.

## Cómo repetirla

```bash
# en el VPS, tras la carga semanal de TML (lunes 11:30) y la de nacimientos (12:00)
docker exec -i tenis-db psql -U tenis_admin -d tenis -At -f - < ~/tenis-isolated/extraer_sellos.sql > sellos_tml.json
python apps/tenis/ops/medir_sellos.py sellos_tml.json
```

Los 37 sellos de hoy sin resultado se medirán tras la carga de TML del 7-dic.
