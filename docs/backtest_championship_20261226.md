# Championship: segunda medición para activar el modelo — 26-dic-2026

**Conclusión: no se activa.** Sigue fallando C2 y además el modelo de la Premier apunta a empeorar. `model_enabled` sigue en `FALSE`; no se ha tocado producción.

Repite [backtest_ligas_nuevas_20261109.md](backtest_ligas_nuevas_20261109.md) y
[backtest_mercados_ligas_nuevas_20261109.md](backtest_mercados_ligas_nuevas_20261109.md) con los mismos criterios (C1-C4, A1-A2), el mismo tramo
(desde 2025-07-01) y datos hasta el 26-dic. Fijado antes de ejecutar: decide `pit17c` (las 17 competiciones encendidas + Championship, lo que se
activaría); `pit21` repite el conjunto de noviembre. Control de C4: las 17 solas. `pit21` recortado al 8-nov reproduce noviembre (706 partidos, log-loss 1,0652).

## 1X2

| Tramo (`pit17c`) | n | log-loss | base previa | mejora | IC95 dif. vs base | C2 |
|---|---:|---:|---:|---:|---|:-:|
| Todo | 802 | 1,0668 | 1,0802 | 1,25 % | [−0,0287, +0,0017] | no |
| Hasta 8-nov | 706 | 1,0650 | 1,0787 | 1,27 % | [−0,0307, +0,0033] | no |
| Temporada 25/26 | 541 | 1,0629 | 1,0808 | 1,66 % | [−0,0373, +0,0015] | no |
| Temporada 26/27 | 261 | 1,0748 | 1,0791 | 0,40 % | [−0,0269, +0,0183] | no |

C1 y C3 cumplen (ECE 0,0205; sesgo máximo 0,007). `pit21` da lo mismo (1,23 %, [−0,0286, +0,0021]). Donde hay cierre de Pinnacle (497 partidos) el
mercado gana: RPS 0,2182 frente a 0,2251.

## C4: qué pasa con las ligas publicadas

Formalmente cumple (ninguna empeora más de 0,005 con el intervalo entero por encima de 0), pero **la Premier empeora 0,0142 de log-loss,
IC95 [−0,0007, +0,0290], 547 partidos**. Es tanto como lo que el modelo aporta en la Championship. Pesan sobre todo tres recién ascendidos
(Sunderland, Hull, Burnley). Europa League mejora 0,0108 (81 partidos). Las demás se mueven menos de 0,002.

## Mercados (alta probabilidad, ≥ 75 %)

| Familia | Partidos | Lados | Prometido | Real | A1 | Fuera por A2 |
|---|---:|---:|---:|---:|:-:|---|
| Goles | 802 | 15.937 | 87,2 % | 87,0 % | sí | hándicap ±0,75 (no se muestra) |
| Primera mitad | 748 | 821 | 81,4 % | 80,0 % | sí | «menos de 1,5 en 1T» (+14,4 puntos, n = 56) |
| Córners | 795 | 7.421 | 83,9 % | 84,9 % | sí | — |
| Tarjetas | 787 | 3.308 | 90,5 % | 89,8 % | sí | — |

Cumplir la promesa no es distinguir partidos. Mejora de Brier sobre la frecuencia de la propia liga (IC95 por partidos):

- **Aportan algo:** córners por equipo desde 3,5 (casi todas las líneas, 0,8 a 2,6 %) y tarjetas 5,5 y 6,5 (≈ 2 %).
- **Sin demostrar:** 1X2 y doble oportunidad (+1,4 %, el intervalo incluye 0).
- **Restan con el intervalo entero bajo 0:** más de 2,5 (−3,5 %) y más de 0,5 (−2,9 %). **No se ve aporte:** más de 1,5 (−2,2 %), ambos marcan (−2,3 %), córners totales (≈ 0) y la primera mitad (−1,6 a +0,9 %).

El modelo se queda corto en goles: más de 2,5 al 47,0 % frente al 52,0 % real, y ambos marcan al 50,8 % frente al 57,9 %.

## Límites

- Desde noviembre solo hay 96 partidos nuevos. Es una segunda mirada a los mismos datos: repetir la prueba hasta que pase inflaría el falso aprobado.
- Se mide el modelo crudo. Donde hay cuota la ficha usa la del mercado, que no depende de `model_enabled`.
- Los intervalos por mercado no corrigen por haber mirado unos 60 mercados.

Reproducir: `scripts/entrenamiento_local/mediciones/championship_20261226/` (`cargar.py`, `correr.py`, `ev1x2.py`, `evmerc.py <familia>`).
