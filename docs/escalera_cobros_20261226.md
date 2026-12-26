# Reto escalera: cobros ×2 · ×3,50 · ×4,50 · ×6 · ×7 · ×9 en 10 días (2026-12-26)

Decisión del titular: seis cobros nuevos, con la mayor probabilidad posible y hasta 10 días por reto.
Parte de la auditoría `escalera_auditoria_20261226.md`.

## La regla

| Cobro | Escalones | Cuota por escalón | Máximo teórico | Se publica |
|---|---|---|---|---|
| ×2 | 2 | ≈ 1,41 | 50,0 % | 48 % |
| ×3,50 | 2 | ≈ 1,87 | 28,6 % | 27 % |
| ×4,50 | 3 | ≈ 1,65 | 22,2 % | 21 % |
| ×6 | 3 | ≈ 1,82 | 16,7 % | 16 % |
| ×7 | 3 | ≈ 1,91 | 14,3 % | 13 % |
| ×9 | 4 | ≈ 1,73 | 11,1 % | 10 % |

1. La cuota que falta para el cobro se reparte entre los escalones que quedan. De lo que la paga (hasta un
   30 % más), se toma el pronóstico **más probable** de fútbol, NBA o tenis.
2. Precio casi justo: probabilidad × cuota ≥ 0,98. Si no hay ninguno y sobran días, el reto espera.
3. Un escalón por día y reto, sin repetir partido. Diez días de calendario para elegir; después, «expirado».
4. Sin freeroll: retirar la inversión a ×2,5 obliga a recuperarla después y baja la probabilidad de llegar.
5. Mercados: 1X2, doble oportunidad, hándicap, goles y goles por equipo (fútbol); ganador, hándicap y total
   (NBA); ganador (tenis). Fuera: ambos marcan (margen del 6 %), córners y tarjetas (prometen de más) y las
   líneas de juegos de tenis.
6. En hándicap y total de NBA no se toma un precio mejor que el justo (ver «Lo que casi sale mal»).

## Por qué pocos escalones

Probabilidad × cobro ≈ (1 − margen)^escalones. El tope es 1 / cobro y cada escalón paga otra vez el margen de
la casa. Probabilidad media de completar en 54 días de cuotas (24-oct a 16-dic-2026, 09:35 UTC, 10 días):

| Cobro | 1 paso | 2 pasos | 3 pasos | 4 pasos | 6 pasos | 8 pasos |
|---|---|---|---|---|---|---|
| ×2 | 48,9 % | 47,8 % | 46,9 % | | 42,2 % | 42,3 % |
| ×3,50 | | 27,7 % | 26,7 % | 26,2 % | 25,2 % | 24,2 % |
| ×4,50 | | 21,3 % | 21,1 % | 20,5 % | 19,6 % | 18,8 % |
| ×6 | | | 15,9 % | 15,4 % | 14,8 % | 14,1 % |
| ×7 | | | 13,7 % | 13,3 % | 12,7 % | 12,1 % |
| ×9 | | | 10,6 % | 10,5 % | 9,9 % | 9,4 % |

En ×2 se prefieren 2 escalones a 1 (−1 punto): con uno solo no sería una escalera.

## Resultado con el código real

`escalera.planificar` sobre los 54 días, con las líneas alternativas de NBA del archivo PropLine y los
resultados reales. 45 fechas de inicio que se solapan: no son 45 pruebas independientes.

| Cobro | Retos | Llegan al cobro en plazo | Prometido | Completados | Días (media · máx.) |
|---|---|---|---|---|---|
| ×2 | 45 | 100 % | 49,3 % | 53,3 % | 2,0 · 2 |
| ×3,50 | 45 | 100 % | 28,7 % | 24,4 % | 2,1 · 3 |
| ×4,50 | 44 | 100 % | 22,0 % | 27,3 % | 3,1 · 4 |
| ×6 | 43 | 100 % | 16,7 % | 18,6 % | 3,3 · 5 |
| ×7 | 42 | 100 % | 14,3 % | 11,9 % | 3,2 · 5 |
| ×9 | 41 | 100 % | 10,9 % | 12,2 % | 4,2 · 6 |
| **Todos** | 260 | 100 % | **24,0 %** | **25,0 %** | |

«Llega» = si acierta todo, cobra lo anunciado. Escalones: 532 distintos, 57,7 % prometido y 60,7 % ± 2,1 real.
Por deporte: 415 de NBA, 110 de fútbol y 7 de tenis. La NBA domina porque cada partido trae decenas de líneas con
precio casi justo; sin NBA esos días, entran fútbol y tenis.

## Lo que casi sale mal

La primera versión se midió sin las líneas alternativas de NBA y parecía correcta. Con ellas elegía casi solo
NBA y acertó el 54,8 % donde prometía el 58,4 % (totales: 49,3 % frente a 57,2 %). La probabilidad de esas
líneas es el consenso de las casas: si una paga más que el precio justo, suele fallar el consenso, y buscar el
más probable entre cientos de líneas escoge justo esos errores.

| Precio frente al justo (NBA) | Totales: real − prometido | Hándicap: real − prometido |
|---|---|---|
| 0 a +0,5 % | −3,8 ± 2,7 | −0,9 ± 2,0 |
| +0,5 a +1 % | −5,6 ± 3,3 | −7,0 ± 2,7 |

El tope se fijó en 0 por esa razón. Con −0,5 % y −1 % el total da 27,0 % y 25,5 %: no depende del número. Se
eligió con los mismos datos con los que se mide, así que hay que confirmarlo con los retos sellados.

## Lo que no promete

- **No se cumplirá «siempre».** De cada 100 retos se completarán unos 24, parecido al 26 % anterior; lo que
  cambia es que ahora pagan lo que anuncian (antes los de ×4,5 a ×20 no podían pasar de ×3,9).
- **No hay ganancia demostrada.** El valor esperado es de 0 a −8 % por reto; los periodos con saldo positivo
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
