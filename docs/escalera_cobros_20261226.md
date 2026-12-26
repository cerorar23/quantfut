# Reto escalera: cobros ×2 · ×3,50 · ×4,50 · ×6 · ×7 · ×9 en 10 días (2026-12-26)

Decisiones del titular: seis cobros nuevos, con la mayor probabilidad posible, hasta 10 días por reto y
escalones de cuota 1,30 a 1,40. Parte de la auditoría `escalera_auditoria_20261226.md`.

## La regla

| Cobro | Escalones | Cuota por escalón | Máximo teórico | Se publica |
|---|---|---|---|---|
| ×2 | 2 | ≈ 1,42 | 50,0 % | 48 % |
| ×3,50 | 4 | ≈ 1,37 | 28,6 % | 26 % |
| ×4,50 | 5 | ≈ 1,35 | 22,2 % | 20 % |
| ×6 | 6 | ≈ 1,35 | 16,7 % | 15 % |
| ×7 | 6 | ≈ 1,38 | 14,3 % | 13 % |
| ×9 | 7 | ≈ 1,37 | 11,1 % | 10 % |

1. La cuota que falta para el cobro se reparte entre los escalones que quedan. De lo que la paga, con cuota de
   1,30 a 1,40, se toma el pronóstico **más probable** de fútbol, NBA o tenis.
2. El ×2 es la excepción: dos escalones necesitan 1,414. Con tres de 1,30 se cobraría ×2,20 y se completaría menos.
3. Precio casi justo: probabilidad × cuota ≥ 0,98. Si no hay ninguno y sobran días, el reto espera.
4. Un escalón por día y reto, sin repetir partido. Diez días de calendario para elegir; después, «expirado».
   Si un aplazamiento deja menos días que escalones, se reparte entre los días y la cuota pasa de 1,40.
5. Sin freeroll: retirar la inversión a ×2,5 obliga a recuperarla después y baja la probabilidad de llegar.
6. Mercados: 1X2, doble oportunidad, hándicap, goles y goles por equipo (fútbol); ganador, hándicap y total
   (NBA); ganador (tenis). Fuera: ambos marcan (margen del 6 %), córners y tarjetas (prometen de más) y las
   líneas de juegos de tenis.
7. En hándicap y total de NBA no se toma un precio mejor que el justo (ver «Lo que casi sale mal»).

## Por qué 1,30 a 1,40

Probabilidad × cobro ≈ (1 − margen)^escalones: más escalones nunca suben el máximo, que es 1 / cobro. Pero con
precio casi justo restan poco y cada uno se gana mucho más a menudo.

| | 2 a 4 escalones (cuota 1,42 a 1,92) | 2 a 7 escalones (1,30 a 1,40) |
|---|---|---|
| Retos completados, prometido | 24,0 % | 23,8 % |
| Acierto por escalón, prometido | 57,7 % | 72,5 % |
| Días hasta el cobro, ×9 (media · máx.) | 4,2 · 6 | 7,8 · 10 |

**¿Solo con los destacados?** No. Destacados de fútbol sellados con resultado, del 3-nov al 26-dic (NBA y tenis
sin medir):

| | n | Prometido | Real |
|---|---|---|---|
| Todos | 705 | 81,2 % | 77,7 % ± 1,5 |
| Cuota de casa 1,30 a 1,40 | 131 | 80,3 % | 77,9 % ± 3,5 |
| El más probable de cada día | 43 | 85,1 % | 67,4 % ± 5,4 |

A 1,34 hace falta el 74,6 % para no perder: es buena señal, no una prueba. Y solo hubo uno 28 de 43 días.

## Resultado con el código real

`escalera.planificar` sobre 54 días (24-oct a 16-dic-2026, 09:35 UTC), con las líneas alternativas de NBA del
archivo PropLine y los resultados reales. 45 fechas de inicio que se solapan: no son 45 pruebas independientes.

| Cobro | Retos | Llegan al cobro en plazo | Prometido | Completados | Días (media · máx.) |
|---|---|---|---|---|---|
| ×2 | 44 | 100 % | 49,3 % | 52,3 % | 2,0 · 2 |
| ×3,50 | 45 | 100 % | 27,8 % | 26,7 % | 4,1 · 5 |
| ×4,50 | 44 | 100 % | 21,4 % | 36,4 % | 5,3 · 7 |
| ×6 | 42 | 100 % | 15,8 % | 23,8 % | 6,4 · 8 |
| ×7 | 37 | 100 % | 13,6 % | 10,8 % | 6,8 · 10 |
| ×9 | 36 | 100 % | 10,4 % | 5,6 % | 7,8 · 10 |
| **Todos** | 248 | 100 % | **23,8 %** | **27,0 %** | |

«Llega» = si acierta todo, cobra lo anunciado. Escalones: 496 distintos, 72,5 % prometido y 74,4 % ± 2,0 real.
La cifra que hay que esperar es la prometida: la diferencia con lo completado es compatible con el azar.

- **Por deporte:** 419 de NBA, 74 de fútbol y 3 de tenis. Cada partido de NBA trae decenas de líneas a buen precio.
- **Sin NBA** (parón o verano), solo fútbol y tenis: se abren menos retos (de 45 fechas, 33 el ×2 y 7 el ×7 y el
  ×9), tardan más (8,7 días el ×6, 10 el ×7 y el ×9) y algunos no llegan (1 de 27 el ×3,50 y 1 de 7 el ×7).
  Los escalones aciertan lo prometido: 71,1 % frente a 74,4 % ± 3,1 real.
- Se probó ×7 con 7 escalones: misma probabilidad prometida (13,6 %), así que se quedan 6.

## Lo que casi sale mal

La primera versión se midió sin las líneas alternativas de NBA y parecía correcta. Con ellas elegía casi solo
NBA y acertó el 54,8 % donde prometía el 58,4 % (totales: 49,3 % frente a 57,2 %). La probabilidad de esas
líneas es el consenso de las casas: si una paga más que el precio justo, suele fallar el consenso, y buscar el
más probable entre cientos de líneas escoge justo esos errores.

| Precio frente al justo (NBA) | Totales: real − prometido | Hándicap: real − prometido |
|---|---|---|
| 0 a +0,5 % | −3,8 ± 2,7 | −0,9 ± 2,0 |
| +0,5 a +1 % | −5,6 ± 3,3 | −7,0 ± 2,7 |

El tope se fijó en 0 por esa razón, y se midió con los escalones de más cuota de la primera versión. Se
eligió con los mismos datos con los que se mide, así que hay que confirmarlo con los retos sellados.

## Lo que no promete

- **No se cumplirá «siempre».** De cada 100 retos se completarán unos 24, parecido al 26 % anterior; lo que
  cambia es que ahora pagan lo que anuncian (antes los de ×4,5 a ×20 no podían pasar de ×3,9).
- **No hay ganancia demostrada.** El valor esperado es de −1 a −13 % por reto, según escalones y margen; los periodos con saldo positivo
  de la simulación son compatibles con el azar.
- En fútbol, las cuotas iguales o mejores que el precio de Pinnacle acertaron más de lo prometido (+5,9 ± 2,7
  puntos, 268 partidos). Es un indicio, no una prueba.

## Otros cambios

- **Tenis:** espera el resultado 36 h, no 6 h (con 6 h se anularon 77 de 86 escalones y 53 tuvieron resultado
  después), y solo ATP, WTA y Challenger, sin dobles.
- **App y web:** la app ocultaba los escalones por debajo del 75 %, incluso su candado. Ahora se enseñan. Cada
  reto lleva su cobro y su probabilidad (`prob_completar`), que no usa el escalón en juego.
- **Retos ya abiertos:** terminan con la regla con la que se sellaron y no bloquean los cobros nuevos, así que
  unos días habrá dos retos del mismo cobro. Los nuevos se reconocen por `target_cuota` y `ev_min`.
- Sin migración: `escalera_retos` ya tiene las columnas.

## Vuelta atrás

Volver a la imagen anterior del worker y de la API. Los retos nuevos seguirían con sus escalones previstos,
pero elegidos con la regla anterior.
