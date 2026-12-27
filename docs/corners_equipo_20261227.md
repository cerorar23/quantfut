# Córners por equipo con cuota real desde 1,20 (27-dic-2026)

Decisión del titular: motor propio para la tarjeta «Córners por equipo», solo con cuotas reales de 1,20 o más.

## Regla (`src/qf/publish/corners_equipo.py`)
- Como mucho un pronóstico por partido: el más probable entre las líneas ya validadas (`estadisticas_mercado.LINEAS_HABILITADAS`).
- Probabilidad entre 65 y 85 %. Es la menor entre el modelo y la media sin margen de las casas que cotizan los dos lados.
- Cuota: la mediana de las casas (un precio que ofrece una de ellas), nunca menor de 1,20. Se guardan la casa y la hora de recepción.
- Las cuotas salen del archivo compartido de PropLine, con todas sus casas. No gasta peticiones ni cambia `odds_snapshots`.
- Se guarda en `alta_prob_ext`, antes de sellar, y se liquida con ella. No hay tabla ni migración nuevas.
- La API muestra estos mercados desde el 65 %; el resto sigue con el mínimo de la regla de acceso (73 %).
- Se apaga con `CORNERS_EQUIPO_ENABLED=0`. Si falla, los demás pronósticos del día siguen.

## Medición
Archivo de PropLine a las 09:00 UTC, partidos anteriores a cada uno y última predicción previa al inicio. Es una simulación, no historial sellado.
Las casas con estas líneas aparecen en el archivo desde el 1-dic: 203 partidos con cuota, hasta el 26-dic (sin datos del 18 al 24).

| Pronósticos | Prometido | Real | Cuota mediana | Retorno por unidad |
|---|---|---|---|---|
| 116 | 71,8 % | 80,2 % (error típico 4,2 puntos) | 1,28 | 1,03 |

- **No demuestra ventaja:** son pocos días y el acierto extra cabe en la suerte. Lo que promete es casi lo mismo que el mercado.
- El tramo de 75 % o más acertó 16 de 24 (67 %), menos de lo que promete. Es una muestra corta: hay que vigilarlo.
- Se probó también la probabilidad del modelo sola (promete 72,9 %, acierta 75,8 %, retorno 0,98 en 120 pronósticos). Se eligió la prudente por ser
  la regla ya vigente en los demás córners y por prometer menos.
- Repetido el código final a las 09:10 UTC: 6 pronósticos el 26-dic (20 partidos) y 10 el 27-dic (13 partidos).

## Límites
- Sin predicción del Motor A casi ninguna línea está habilitada. Championship, 2. Bundesliga, Suiza y Noruega no tendrán pronósticos.
- LaLiga 2 y Serie B no tienen captura todos los días.
- La tarjeta se llena desde el primer lote sellado tras el despliegue. No se rellena hacia atrás.
- Leer el archivo tarda unos 43 s en un domingo cargado (57 partidos), una vez al día.
