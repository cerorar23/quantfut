# Por qué quedaban abiertos partidos y pronósticos (26-dic-2026)

Medido en producción en solo lectura el 26-dic entre las 20:50 y las 22:00 UTC. «Abierto» = la hora ya pasó y no hay resultado escrito.

## Qué había abierto

| Módulo | Abierto fuera de plazo | Causa |
|---|---|---|
| Fútbol, partidos | 45 de Ligue 2 y Superliga danesa, 8 de ligas activas | Ligas retiradas con partidos ya cargados; cruces que PropLine publicó y no se jugaron. `resultados()` solo mira 72 h: después, abiertos para siempre |
| Alta probabilidad y ampliada | 1 y 12, todos de Den Haag–Excelsior (aplazado) | La liquidación exigía partido terminado; un aplazado no se anulaba nunca |
| Sombra | 34 | Sin cierre completo de Pinnacle se saltaban siempre (32); aplazado (2) |
| Sombra sharp | 6 | De Ligue 2 y Superliga |
| Parley | 14 boletos anteriores a hoy | NBA: `/results` vacío una vez y no se volvía a pedir. Tenis: PropLine expira o retira el partido y nunca lo califica; el módulo avisaba cada día y no cerraba |
| Escalera | 1 paso del reto 21 | Reto cerrado a mano el 11-nov; sus pasos ya no se liquidan |

NBA (web y API): 247 de 249 partidos sellados con resultado; los otros 2 eran de ese día.

## Por qué tardaba

- **Fútbol, mediana ≈5 h desde el saque.** El cierre al pitido depende de FotMob, bloqueado; el respaldo de PropLine corría cada 3 h aunque los marcadores llegan cada hora.
- **Tenis en la escalera: 51 de 55 pasos de 30 días anulados a las 6 h.** La calificación de PropLine llega pasada la medianoche UTC porque su cupo se agota en la primera pasada; el respaldo (15 peticiones al día) se gastaba a las 00:24 en patas atascadas desde hacía semanas.
- **Córners:** solo se leían al cerrar el partido y llegan después. Serie B, Segunda, Suiza y Allsvenskan no tenían box score. 172 de 523 patas de córners, nulas por falta de dato.

## Qué cambia

1. `ingest/propline_marcador.py`: cierra tenis y NBA con el marcador y el box score ya archivados. Ganador de tenis solo sin duda (13+ juegos contra 11 o menos, o 12 contra 8 o menos): 2 fallos en unos 1.460 partidos comparados con los sets.
2. Escalera: ese marcador va antes del respaldo de pago. El plazo de 6 h no cambia. De los 51 nulos, 22 se habrían cerrado con resultado; no se tocan, son inmutables.
3. Parley: a los 5 días sin resultado la pata se cierra nula (`sin_resultado`) y el boleto sin fallos queda **nulo**, nunca ganado. Avisa por Telegram.
4. Respaldo de tenis: pasadas 12 h, cada fecha se repite cada 6 h; pasados 4 días, solo se lee lo archivado.
5. `ingest/rezagados.py`: córners tardíos y partidos no jugados. Se cierran solo con el calendario mundial de SportsAPIPro. Cada
   nombre se asigna al equipo más parecido de toda la liga, y «no se jugó» exige reconocer todos los nombres de esos días.
6. Aplazados: alta probabilidad y sombras se anulan a las 48 h (`db/123`). Sombra sin cierre de Pinnacle: se guarda el resultado y el CLV queda vacío.
7. Resultados cada media hora. Las cuatro ligas entran en la captura horaria y en el box score de PropLine (el sábado 12-dic se usaron 3.416 de 4.500 peticiones).
8. Salud: aviso nuevo «cierres de todos los módulos».

## Qué no arregla

- FotMob sigue bloqueado: el cierre pasa a ≈1 h tras el final, no al pitido.
- 29 de los 51 nulos de tenis no tenían marcador válido a las 6 h (sin empezar, en juego o dudoso). Alargar el plazo es decisión del titular (PR #595).
- El motor de tenis v2 se mide con la carga semanal de TML; sus pronósticos se cierran los lunes.

## Corrección del mismo día, antes de escribir nada

La primera versión aceptaba cualquier nombre parecido: tomaba Kasımpaşa–Alanyaspor (2-1) por el cruce inexistente
Kasımpaşa–Antalyaspor y daba por no jugado Sønderjyske–København. Se vio en la simulación previa a la limpieza y se frenó
la pasada automática antes de que escribiera. La regla «PropLine lo da por expirado» se quitó: por sí sola no prueba nada.
