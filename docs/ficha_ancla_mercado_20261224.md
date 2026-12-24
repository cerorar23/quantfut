# Ficha y destacado de fútbol desde el mercado (24-dic-2026)

Decisión del titular (24-dic-2026): la ficha y el destacado usan Pinnacle sin margen cuando hay cuota válida; el modelo queda de respaldo.
También pidió abarcar más mercados.

## Qué se midió
Producción, 25-sep a 22-dic-2026, última predicción de cada partido frente a la última cuota de Pinnacle antes del inicio.

| | Modelo | Pinnacle | Diferencia |
|---|---|---|---|
| Log-loss 1X2 (n = 1.286) | 0,9955 | 0,9687 | 0,0268 ± 0,0051 |
| Log-loss más/menos 2,5 (n = 1.011) | 0,6805 | 0,6678 | 0,0127 ± 0,0046 |

- Peso óptimo del modelo en la mezcla del 1X2: 0. Donde el modelo da 10-15 puntos más que el mercado (n = 144), promete 37,9 %, el mercado 26,1 % y ocurre 25,0 %.
- Media de los mercados de la ficha, modelo − ancla, por residuo del ajuste: ≤ 0,01: 0,0147 ± 0,0041 (n = 464); 0,01-0,02: 0,0070 ± 0,0032 (n = 416);
  0,02-0,03: −0,0001 ± 0,0070 (n = 115). Por eso el límite es 0,02 y por encima se usa el modelo.
- Destacado del modelo: prometía 81,3 % y acertó 78,9 % (n = 696). Simulado con la misma regla, el acierto con el mercado es casi igual
  (77,1 % frente a 76,2 %, sin diferencia demostrable). **Lo que mejora es que el porcentaje sea cierto, no que se acierte mucho más.**

## Qué cambia
- `publish/ancla_mercado.py` calcula (lambda, mu) al predecir y las guarda en `data_completeness.ancla_mercado` (fila inmutable). Las lambdas del modelo no cambian.
- La usan la lista de mercados, la tarjeta de quien ya ve un pronóstico y el destacado (web y app). El destacado se sella como siempre.
- **El 1X2 público de todos los partidos (cabecera, agenda, SEO) sigue siendo el del modelo.** Desde el 3-oct-2026 no se publica el precio justo de Pinnacle
  de cada partido, así que el ancla tampoco va en `/matches/{id}` ni en el lote. Consecuencia: la cabecera puede decir 56 % y la lista 69 %.
  `FICHA_ANCLA_CABECERA=1` en la API las iguala; lo decide el titular.
- Los destacados ya congelados no cambian. Córners y tarjetas siguen con su modelo.
- Del 25-nov al 17-dic, el 95 % de las predicciones tenía a Pinnacle completo en las 6 h anteriores; con el límite de residuo, se espera ≈ 82 % con ancla (estimado).
- Apagado: `FICHA_ANCLA_MERCADO=0` en worker y API.

## Mercados nuevos (solo web, solo con ancla)
`model/mercados_derivados.py`, 19 opciones: rangos de goles (1-3, 1-4, 2-4, 2-5 y 1-3 de cada equipo), doble oportunidad o victoria local con más/menos goles,
y 2ª mitad (gol, marca cada equipo, gol en las dos mitades). Doble prueba: 14.216 partidos de 2019-2025 (`python -m qf.eval.mercados_derivados`) con el criterio
de `alta_prob_calibracion`, y los de producción de 2026/27 con ≥ 50 partidos sin quedar a más de 2 errores por debajo.

- Ninguna casa que leamos los cotiza: llevan cuota justa y no pueden ser el destacado ni ocupar un mercado gratis si queda otro.
- Descartados: 2ª mitad ambos marcan «no», 1ª mitad menos de 1,5, hándicap −2, y los que no llegaron a 50 partidos en 2026/27 (p. ej. victoria visitante y más de 1,5).

## Límites
- Se midieron 70 opciones: alguna aprobada puede serlo por azar. Repetir la medida de producción a finales de febrero.
- Para vigilar entre lo ya publicado: doble oportunidad «12» promete de más (76,4 → 75,0 en el histórico; 76,6 → 75,3 en producción).
- La cuota usada en la medición es la última antes del inicio; la del destacado es la de las 09:00 UTC, algo menos precisa.
