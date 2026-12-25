# Córners y tarjetas de la ficha desde el mercado (24-dic-2026)

Decisión del titular (24-dic-2026): Pinnacle donde cotice, otra casa si falta y el modelo al final, empezando por córners y tarjetas.
Sustituye, solo para la ficha y el destacado, a la del 8-oct-2026 («de acuerdo al histórico, no a las cuotas»).

## Qué cambia
- Al predecir, `ancla_mercado.calcular_conteos` toma la línea más equilibrada de la casa, le quita el margen y saca la media esperada de córners o
  tarjetas. Con esa media se calculan todas las líneas validadas. Se guarda en `predictions.data_completeness.ancla_conteos`.
- Orden: Pinnacle; si no cotiza los dos lados, la primera casa de `SOFT_BOOKS` que sí (hoy, en la práctica, solo Bovada); si no hay ninguna, el modelo estadístico.
- La usan la lista de mercados (web y app) y el destacado. Las líneas que se enseñan son las mismas de antes. Un partido sin modelo estadístico, pero con cuota, ahora también las trae.
- No sale en `/matches/{id}`, igual que el ancla de goles. Los destacados ya congelados no cambian.
- **No cambia** lo que publican alta probabilidad, ampliada, escalera ni parley: siguen con la menor entre modelo y mercado.
- Apagado: `FICHA_ANCLA_CONTEOS=0` en worker y API.

## Qué se midió
Partidos jugados del 27-sep al 22-dic-2026, con la cuota de la mañana (máximo 6 h). Pérdida (log-loss) por partido en las líneas de la ficha, frente al modelo; menos es mejor.
La regla completa incluye los partidos en los que se queda el modelo.

| | Córners (1.185 partidos) | Tarjetas (1.231 partidos) |
|---|---:|---:|
| **Una media por casa (elegida)** | −0,0050 ± 0,0017 | −0,0084 ± 0,0039 |
| Cada línea por separado | −0,0035 ± 0,0011 | −0,0050 ± 0,0031 |

- Leer cada línea por separado deja además 23 partidos con porcentajes que se contradicen (5 en córners, 18 en tarjetas).
- Prometido y real de media en esas líneas: córners, modelo 63,6 %, mercado 63,2 %, real 62,4 %; tarjetas, modelo 72,6 %, mercado 70,3 %, real 71,2 %.
- «Menos de 10,5 córners»: modelo 61,5 %, mercado 59,8 %, real 55,7 %. Mejora, pero sigue prometiendo de más.
- Con Pinnacle, 776 partidos con córners y 535 con tarjetas; solo con Bovada, 5 y 268.

## Límites
- **El respaldo en Bovada no está demostrado:** en los 268 partidos de tarjetas sin Pinnacle, −0,0039 ± 0,0124 frente al modelo. Donde cotizan las dos, Bovada queda a +0,0025 ± 0,0022 de Pinnacle.
- Las dos variantes se compararon en los mismos partidos con los que se eligió. Repetir la medida a finales de febrero.
- No sube mucho el acierto: lo que mejora es que el porcentaje sea cierto.
- Al calcular la media se supone la misma dispersión (φ) del modelo estadístico.
