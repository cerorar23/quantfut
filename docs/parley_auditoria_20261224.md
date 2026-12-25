# Auditoría del parley del día (24-dic-2026)

Encargo del titular: «no está funcionando cómo se escogen los partidos para completar los parley». Se auditó lo
publicado, se repitieron 54 días con las cuotas de ese momento y se cambió la regla de elección.

## Conclusión

La probabilidad de cada pata estaba bien. Fallaba **para qué se usaba**: el v2.1 persigue una cuota fija (2,10 ·
3,10 · 8,20 · 12,10) y, para llegar a ella, llena el boleto de patas al 50 %. Un boleto a cuota 12 acierta 1 de cada
13 veces aunque todo esté bien calculado.

La recalibración de los modelos del 24-dic **no cambia el parley**: sus patas usan el consenso de las casas sin
margen, no los modelos propios.

## Lo publicado (7-nov a 17-dic, boletos liquidados)

| Objetivo | Ganados | Real | Prometido | Unidades |
|---|---|---|---|---|
| 2,10 | 21 de 40 | 52 % | 47 % | — |
| 3,10 | 9 de 41 | 22 % | 31 % | −17,4 |
| 8,20 | 4 de 40 | 10 % | 11,6 % | −17,4 |
| 12,10 | 0 de 39 | 0 % | 7,3 % | −39,0 |
| **Diario v2.1** | **34 de 160** | 21 % | | |
| Sombra por probabilidad | 44 de 70 | 63 % | 53 % | |

Las patas más usadas eran monedas al aire bien calculadas: ganador de tenis 52,5 % real frente a 52,2 % prometido
(179 patas) y ganador de fútbol 49,0 % frente a 48,9 % (100 patas).

## Fallos encontrados

1. **Diseño por cuota objetivo**: lo de arriba.
2. **Sin tenis no había parley de fútbol.** El recibo «de cuotas» de la barrera era el de tenis repetido.
3. **La NBA no entraba en el parley diario** y su lote propio salió 10 veces en 40 días (1 ganado de 9), porque
   exigía varios partidos dentro de una ventana de 30 minutos.
4. **Sin parley desde el 18-dic.** Causa externa ya corregida (PropLine parado por el disco lleno), pero la web y la
   app enseñaban el del 17-dic como «Parley de hoy».
5. **Fallo pendiente de explotar en marzo.** El cron del servidor va en hora de Berlín. Con el cambio al horario de
   verano (28-mar-2027) correría una hora antes, el código respondería «antes de hora» y no habría parley nunca más.
6. **El cron del parley usa una imagen fija** (`f77f852e`), anterior a la del worker en marcha: los arreglos
   desplegados no le llegan.
7. **Se saltaba los mercados bloqueados** por el control de alta probabilidad (decisión del titular del 14-oct). Hoy
   la lista está vacía.
8. **Ganador de tenis mal calificado por PropLine**: a veces cuenta juegos y no sets. Los dos «push» comprobados
   (12-nov y 21-nov) eran falsos. De las 98 patas ya liquidadas que se cotejaron, ninguna estaba mal.
9. **La app repetía cada boleto**: el servidor manda el mismo lote en `dias` y en `v2`.

## La regla nueva (`parley_probabilidad` v3.0)

| Nivel | Patas | Probabilidad mínima | Cuota mínima |
|---|---|---|---|
| Más probable (gratis) | 2 | 60 % | 1,40 |
| Intermedio | 2 o 3 | 45 % | 1,80 |
| Más cuota | 2 a 4 | 33 % | 2,40 |
| Cuota alta | 2 a 5 | 25 % | 3,10 |

- Fútbol, tenis y NBA en el mismo lote. Un evento no se repite entre niveles.
- Cada pata, entre 60 % y 93 %. Ganador de tenis, desde 75 %.
- Fuera ambos marcan, córners, tarjetas y props de jugador: a las 03:35 no hay alineación confirmada.
- Pocas patas: cada una paga su margen (2-5 %), así que a igual cuota aciertan más dos patas que cuatro. La sombra
  obligaba a 2, 3 y 4.
- Si ninguna combinación llega, el nivel no sale.
- Tope de cuota 1,60 · 2,10 · 2,80 · 3,60: es el rango que se enseña en un boleto bloqueado y ninguno se sale de él.
  Solo actúa con muy pocos partidos; en los 54 días repetidos, nunca.

## Medición

54 días repetidos a las 09:35 UTC con las cuotas archivadas de ese momento (24-oct a 16-dic) y resultados reales.

| Regla | Ganados | Rendimiento |
|---|---|---|
| v2.1 (49 días) | 42 de 183 (23 %) | −20 % |
| Sombra (53 días) | 76 de 134 (57 %) | −1,5 % |
| v3.0 con tres niveles | 94 de 153 (61 %) | +8,4 % ± 7,4 |
| **v3.0 con cuatro niveles** | **111 de 198 (56 %)** | +6,4 % ± 7,3 |

| Nivel v3.0 | Ganados | Real | Prometido |
|---|---|---|---|
| Más probable | 41 de 50 | 82 % | 69 % |
| Intermedio | 31 de 53 | 58 % | 54 % |
| Más cuota | 22 de 50 | 44 % | 40 % |
| Cuota alta | 17 de 45 | 38 % | 30 % |

Por mitades, los tres primeros niveles: 44 de 76 antes del 20-nov y 50 de 77 después.

**Qué no demuestra:**
- El rendimiento positivo es compatible con el azar. Por pata, el rendimiento medido es −2,0 % en fútbol, −2,4 % en
  tenis y −6,4 % en NBA. Hay que esperar lo prometido (≈ 69, 54, 40 y 30 %) y una pérdida pequeña a la larga.
- La regla se eligió con estos mismos días, así que la cifra es algo optimista. Lo que la respalda fuera de ellos es
  la sombra sellada antes de jugarse: 44 de 70.
- 8 boletos quedaron sin resultado localizado.
- La NBA promete algo de más (−3,4 ± 3,9 puntos); no es concluyente.

## Más patas para llegar a la cuota (25-dic-2026)

Los mismos 54 días, obligando a un número fijo de patas: probabilidad del boleto y valor esperado según el mercado.

| Cuota mínima | 2 patas | 3 patas | 4 patas | 5 patas | 6 patas |
|---|---|---|---|---|---|
| 1,40 | 69 % (−2 %) | 59 % (−5 %) | 49 % (−7 %) | 40 % (−10 %) | 33 % (−13 %) |
| 1,80 | 54 % (−1 %) | 54 % (−3 %) | 49 % (−7 %) | 40 % (−10 %) | 33 % (−13 %) |
| 2,40 | 41 % (0 %) | 41 % (−1 %) | 40 % (−3 %) | 38 % (−7 %) | 33 % (−13 %) |
| 3,10 | casi nunca llega | 32 % (0 %) | 31 % (−1 %) | 30 % (−4 %) | 29 % (−8 %) |

Más patas solo ayudan cuando la cuota pedida es alta. El titular añadió el nivel de 3,10:

- **Se llena el último**, con los partidos que dejan los otros tres, que salen igual que antes.
- **Hasta 5 patas:** sale 46 días de 54. Con 4 saldría 41 y con 6, 47: la sexta no aporta.
- **Es el más caro:** valor esperado de −4,9 %, frente a −2 % a −3 % en los otros. Antes del 20-nov ganó 10 de 22 y
  después 7 de 23.

## Otros cambios

- **Barrera:** cada deporte depende solo de su fuente.
- **Un solo lote diario** por día aunque se cambie de estrategia, ninguno después de las 10:15 UTC y ninguno vacío
  mientras quede ventana.
- **Historial:** lo publicado con la regla anterior sigue visible y en la cuenta total; la web separa las dos reglas.
- **Liquidación:** el ganador de tenis lo decide el marcador por sets. Si las fuentes se contradicen no se liquida y
  avisa a las 72 h.

## Al desplegar

Sin migración. API y worker con `scripts/deploy.sh`. En el servidor, además, con copia previa de cada archivo:

1. `run.sh` y `run_nba.sh` de `releases/parley-v2-20261106`: la imagen, la del worker en marcha:
   `IMG=$(docker inspect -f '{{.Config.Image}}' quantfut-worker-1)`.
2. Cron del parley a dos horas (la que sobra termina en `antes_de_hora`, `ya_elegido` o `fuera_de_hora`):
   `35,40,45,50,55 10,11 * * *` y `0 11,12 * * *`.

**Vuelta atrás sin desplegar:** `PARLEY_ESTRATEGIA=parley_objetivo` en `.env` y recrear la API; el cron lo lee en la
pasada siguiente. Vuelven los cuatro objetivos y la sombra.

## Pendiente

- Revisar el 25-ene-2027: `python -m qf.publish.parley_v2_datos comparar 30`.
- Decisión del titular: ampliar los reintentos después de las 04:00 de México los días en que las cuotas llegan tarde.
- 19 patas antiguas sin fuente de resultado (13 del v2.1 de tenis, 1 de NBA y 5 de la sombra).
