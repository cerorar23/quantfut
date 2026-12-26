# Auditoría del reto escalera (26-dic-2026)

Encargo del titular: que los retos se cumplan más a menudo, con hasta 7 días por reto; decidir cuántos pasos, de qué
deportes y en qué mercados. Solo lectura: no se cambió ni se desplegó nada.

## Conclusión

Los pronósticos aciertan lo que prometen. Lo que falla es **el objetivo**: se pide encadenar de 3 a 6 aciertos de ≈ 80 %.
Seis seguidos salen el 22-26 % de las veces aunque todo esté bien elegido. Lo que decide cuántos retos se cumplen es
**cuánto paga el reto**, no el deporte, el mercado ni los días. Ninguna regla los cumple siempre ni da ganancia esperada.

## Lo publicado con la regla vigente (retos 22 a 81, desde el 11-nov)

| Objetivo | Retos | Completados | Fallidos | Expirados | Abiertos | Cobro real |
|---|---|---|---|---|---|---|
| ×2 | 11 | 3 | 7 | 0 | 1 | ×2,33 |
| ×2,8 | 12 | 3 | 8 | 0 | 1 | ×3,15 |
| ×4,5 | 7 | 3 | 2 | 1 | 1 | ×3,86 |
| ×7,5 | 9 | 3 | 5 | 0 | 1 | ×3,91 |
| ×12 | 10 | 0 | 9 | 0 | 1 | — |
| ×20 | 11 | 2 | 8 | 0 | 1 | ×3,92 |
| **Total** | **60** | **14** | **39** | **1** | **6** | |

14 de 54 cerrados: **26 %**. Los mismos pronósticos, cerrando el reto antes: ×1,2 → 46 de 58 (79 %); ×1,5 → 33 de 55
(60 %); ×1,9 → 27 de 54 (50 %).

Escalones (todas las reglas, sin nulos): NBA 122 de 154 (79 %, prometido 80 %), fútbol 60 de 75 (80 %, prometido 78 %),
tenis 8 de 9.

## Fallos encontrados

1. **Objetivos imposibles.** Se elige siempre el más probable con cuota ≥ 1,25, así que sale 1,25-1,28. Con un tope de 6
   pasos el máximo es ≈ ×3,9: los retos «×4,5», «×7,5», «×12» y «×20» son el mismo reto con distinto nombre, y se marcan
   «completado» pagando ×3,9. La web enseña «Objetivo ×20».
2. **El tenis casi siempre se anula: 77 de 86 escalones.** Se anula a las 6 h de la hora prevista y PropLine suele
   calificar entre 8 y 36 h. De esos 77, 53 tienen hoy resultado: 45 ganados, 7 perdidos, 1 devuelto. Además entran ITF
   y exhibiciones, que el parley ya excluye (`parley_ext.tenis_liquidable`). Un mismo reto llegó a tener 10 nulos.
   Corregirlo ahorra días y nulos a la vista, pero **no sube los completados**: recalculando los retos, siguen siendo 14.
3. **El plazo es de 10 días, no de 7**, y el día 10 todavía se elige un escalón nuevo (retos 72 y 73).

## Qué regla cumple más

54 días repetidos (24-oct a 16-dic) a las 09:35 UTC con las cuotas de ese momento; cada día se abren 3 retos sin repetir
partido. «Se cumple» es el producto de las probabilidades de las casas sin margen de los pronósticos elegidos. Es fiable
porque los elegidos acertaron el 82,4 % con 82,4 % prometido (1.280 pronósticos).

| Cobro del reto | 1 paso | 2 pasos | 3 pasos | 5 pasos | 7 pasos |
|---|---|---|---|---|---|
| ×1,20 | 81 % | 79 % | 77 % | 74 % | 74 % |
| ×1,30 | 74 % | 73 % | 71 % | 69 % | 66 % |
| ×1,50 | 64 % | 64 % | 62 % | 60 % | 57 % |
| ×2,00 | 48 % | 48 % | 47 % | 45 % | 43 % |
| Regla actual | | | ×2: 42 % · ×2,8: 28 % | | ×4,5 a ×20: 22 % |

Resultado real de esos retos simulados: ×1,30 en 2 pasos 75 %, ×1,50 en 2 pasos 69 %, ×2 en 3 pasos 51 % (± 3-5 puntos).

- **¿Varios en un día o uno por día?** Casi igual: ×1,50 en 3 pasos da 62 % con uno por día y 61 % con los tres el mismo
  día. Uno por día es algo mejor y dura 2-3 días.
- **¿Agotar los 7 días?** No ayuda: cada paso extra cuesta 1-2 puntos por el margen de la casa. Los 7 días valen como
  plazo máximo. Esperar a una cuota mejor tampoco subió los completados.
- **¿Qué deporte?** Los tres mezclados. En ×1,30: mezcla 74 %, solo fútbol 73 %, solo tenis 70 %.
- **¿Qué mercados?** Los de menor margen: total de goles (−1,6 %), hándicap de fútbol (−1,8 %), ganador (−0,7 %) y NBA
  (−1,4 %). El tenis (−3,1 %) solo como ganador desde el 75 %. Doble oportunidad es de las más caras (−3,4 %).
- **Valor esperado:** negativo siempre, de −1 % a −6 % con 1-3 pasos y de −6 % a −11 % con la regla actual. Las
  repeticiones con saldo positivo son azar.

## Propuesta (sin decidir)

| Reto | Pasos | Se cumple | Duración |
|---|---|---|---|
| Seguro ×1,30 | 2 | ≈ 73 % | 2 días |
| Medio ×1,50 | 2 | ≈ 64 % | 2 días |
| Alto ×2,00 | 3 | ≈ 47 % | 3 días |

- Los tres a la vez, un paso por día, plazo máximo de 7 días. En conjunto ≈ 61 % frente al 26 % actual.
- Cada paso pide la cuota que falta repartida entre los que quedan y toma el más probable.
- Tenis: solo ATP, WTA y Challenger, y esperar más el resultado: a las 24 h habían llegado 42 de los 53 y a las 36 h, 46.
- Los retos abiertos terminan con su regla. El historial no se toca.

## Límites

- 54 días y retos que comparten partidos: el error real es mayor que en retos independientes.
- El archivo repetido no trae las líneas alternativas de NBA, que en producción sí se usan (122 de 154).
- PropLine califica mal algún ganador de tenis; los 53 resultados recuperados no se cotejaron con otra fuente.
