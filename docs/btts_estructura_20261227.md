# Ambos marcan: Weibull con cópula de Frank frente a Dixon-Coles (27-dic-2026)

Pregunta del titular: ¿hay un método mejor que Dixon-Coles para «Ambos marcan», sin intentar ganarle al mercado?
Se compara la forma de la matriz con dependencia (conteo Weibull unido por cópula de Frank; Boshnakov, Kharrat y McHale,
2017) con Dixon-Coles, las dos ancladas igual al 1X2 y al 2,5 de Pinnacle sin margen. Script: `qf.eval.btts_estructura`.

## Hallazgo principal: lo que frena «Ambos marcan» no es el motor

La app enseña solo lo que está entre **73 % y 95 %** (`api/mobile.py`, `HIGH_MIN = .73`, decisión del titular del 12-oct).
`alta_prob_ext` sí sella «Ambos marcan sí» desde el 62 %: 274 desde el 12-oct, 106 en los últimos 30 días. Llegan a la app
solo los 6 que pasan del 73 %.

Resultados reales en producción (`alta_prob_ext` con `alta_prob_ext_results`, 27-dic):

| Tramo | Resueltos | Prometido | Real |
|---|---|---|---|
| 62-67 % | 187 | 64,24 % | 65,78 % |
| 67-73 % | 81 | 69,10 % | 61,73 % |
| 73-95 % (lo que se ve) | 6 | 74,71 % | 83,33 % |

En conjunto, 62-95 %: unos 65,9 % prometidos frente a 65,0 % reales (−0,9 puntos), dentro del límite de −1,0.

## Prueba histórica (football-data, 7 ligas)

- Forma ajustada en 2019-2022 (7.112 partidos), prueba en 2022-2025 (7.104 partidos).
- Parámetros: c = 1,077 (algo de infradispersión) y κ = 0,40 (dependencia positiva).

| | Dixon-Coles (producción) | Weibull-Frank |
|---|---|---|
| Log-verosimilitud del marcador exacto (prueba) | 2,8902 | **2,8881** |
| Log-loss de «Ambos marcan» | 0,68364 | 0,68296 (IC95 de la mejora: −0,0005 a +0,0021, no significativa) |
| «Sí» prometido de media / real | 51,99 % / 54,03 % (−2 pts) | 54,52 % / 54,01 % |
| «Sí» 62-95 %: candidatos | 454 | **931** |
| «Sí» 62-95 %: prometido → real | 64,59 → 66,08, pasa | 65,11 → 65,09, pasa |
| «No» 62-95 % | 122, 64,3 → 57,4, **no pasa** | 32, sin tramo que decida |

## Prueba fuera de tiempo (PropLine, 23-oct a 27-dic de 2026, todas las ligas, 1.146 partidos)

| | Dixon-Coles (producción) | Weibull-Frank |
|---|---|---|
| Log-loss de «Ambos marcan» | **0,67781** | 0,68020 |
| «Sí» prometido de media / real | 56,55 % / 55,50 % | 59,05 % / 55,52 % |
| «Sí» 62-95 %: candidatos (por día) | 281 (5,6) | 405 (8,1) |
| «Sí» 62-95 %: prometido → real | 65,99 → 66,19, **pasa** | 66,97 → 64,20 (−2,78), **no pasa** |

**Conclusión:** Weibull-Frank mejora la forma en la historia, pero en esta temporada promete de más. En estos dos meses
hay menos «Ambos marcan» de lo que dice el mercado, y el sesgo de Dixon-Coles hacia abajo lo compensa. **No se despliega.**
Se puede volver a medir cuando la muestra de esta temporada crezca. El volumen de «Ambos marcan» depende del filtro de
visualización del 73 %, que decide el titular.

## Extracción del 1X2 y el 2,5 (VPS)

Igual que la de `docs/btts_mercado_20261227.md`, con
`o.bookmaker='pinnacle' AND ((o.market='h2h') OR (o.market='totals' AND o.line=2.5))` y
`DISTINCT ON (o.match_id, o.market, o.selection)`. Carga: `btts_estructura.run_vivo(csv, c, kappa)`.
