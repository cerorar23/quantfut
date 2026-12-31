> Recortado el 2026-11-10: aquí solo las decisiones desde el 1-nov-2026. El diario completo está en
> `harness/archivo/progreso_hasta_20261110.md` (consúltalo con `grep` solo si necesitas historia anterior).

## 2026-12-31 · FotMob: «referencias» deja de heredar el frío de las otras capturas

- Del 24 al 31-dic ninguna pasada de `referencias` llegó a correr: `posteriores` reintentaba cada ~13 h el mismo partido (5795575), que no pasa ni por ZenRows ni por Scrape.do, y cada denegación reiniciaba las 12 h de frío común. A las 05:50 siempre había una reciente.
- `referencias` solo pide el hub de la liga, no la página del partido protegida por Turnstile; ahora mira solo sus propias denegaciones, como ya hacía `posteriores` con respaldo de pago. `previos`, `resultados` y el vivo siguen con el frío común.
- Sigue sin resolverse que el pase de Turnstile falle (`reto_turnstile_sin_pase`) y que `posteriores` insista en un partido imposible.

## 2026-12-27 · Ambos marcan se muestra desde el 62 % (decisión del titular)

- Mínimo propio en `acceso_reglas.RANGO_WHERE`, como el de córners por equipo. Rige solo desde el lote del 28-dic: los lotes ya repartidos no ganan filas, porque el historial tiene que ser lo que se vio en su momento.
- El texto «73-95 %» de la app y la web no cambia (el rango general sigue igual); un «Ambos marcan» al 64 % queda por debajo del texto.

## 2026-12-27 · Ambos marcan: lo frena el filtro del 73 %, no el motor; Weibull-Frank no se despliega

- `alta_prob_ext` sella «sí» desde el 62 % (274 desde el 12-oct, 65,0 % real frente a 65,9 % prometido), pero la app solo enseña 73-95 % (`HIGH_MIN`). Por eso solo se ven 6.
- Weibull con cópula de Frank, anclada a Pinnacle: mejor marcador y calibración en 2022-2025, pero en la temporada actual promete de más (−2,78 puntos en «sí»). El sesgo de Dixon-Coles hacia abajo compensa la caída de «Ambos marcan» de este año. Hay que medir fuera de tiempo antes de cambiar la forma de la matriz. `docs/btts_estructura_20261227.md`.

## 2026-12-27 · Ambos marcan por mercado: el «sí» falla por 0,46 puntos y no se despliega sin visto bueno

- Con Pinnacle sin margen, el «sí» pasa del 62 % en el 30 % de los partidos (6,7 publicables al día, frente a 3 en 30 días con Dixon-Coles). El «no» casi nunca pasa del 62 % (7 en 50 días): el volumen no estaba donde se supuso.
- Con el criterio fijado, lo publicable da −1,46 puntos frente al límite de −1,0, aunque todos los tramos que deciden pasan. No se relaja el criterio después de ver los datos: decide el titular. Detalle en `docs/btts_mercado_20261227.md`.

## 2026-12-27 · Avisos push encendidos de fábrica (`app/avisos-encendidos`, app 1.2.9+22)

- **Decisión del titular:** al instalar la app por primera vez, el interruptor de avisos viene encendido. Sustituye a la pregunta de Inicio.
- **Se activa una sola vez, con cuenta y tras el recorrido inicial.** Un «no» guardado, en la app o en el permiso del teléfono, se respeta siempre.
- **Vale para todo el que no haya elegido**, también quien actualiza: el teléfono no distingue bien una instalación nueva de una actualización.
- **Cerrar sesión ya no cuenta como apagarlos:** antes guardaba un «no» y al volver a entrar los avisos seguían apagados.
- El recordatorio de monedas sigue exigiendo su consentimiento aparte.

## 2026-12-27 · AdGem sustituye a Tapjoy en las monedas (`monedas/adgem-offerwall`)

- **Decisión del titular:** quitar Tapjoy de la app y del panel y usar AdGem como offerwall.
- **SDK nativo de Android y no el enlace web:** según su documentación, el enlace web es para propiedades «Desktop/Web». Una app usa el SDK.
  El App ID llega del servidor, así que el SDK se configura al abrir el muro, una vez por App ID.
- **Postback v3 (POST firmado con HMAC-SHA256 del cuerpo):** se deduplica por `conversion_id`. Si `amount` es 0 (instalación sin pago), se responde 200 sin acreditar.
  AdGem no documenta reversiones, así que no hay ruta de reversión.
- **La fila de Tapjoy se conserva si tiene eventos (FK)**, apagada y sin listarse (`db/125`). Un GET a `/rewards/callback/adgem` se rechaza (405), para no caer en la rama sin firma de RevU.

## 2026-12-27 · Avisos push: plan completo con tope de 7 (`push/avisos-app`)

- **Decisión del titular:** 7 avisos al día como máximo (antes 5) y cada uno abre su sección.
- **Una hora por tipo:** el lote se sella de madrugada en América; sin horas, todo saldría junto a las 08:00 en un único aviso que abre la bandeja.
- **Silencio hasta las 08:00, no las 09:00:** en México el 27 % de los partidos empieza antes de las 09:00.
- **Resultados activados de serie, también los malos días:** es lo que da confianza y ya se ven en la app.
- **La app pregunta en Inicio, una vez, y solo con los envíos encendidos:** el permiso estaba escondido en Perfil y nadie lo activó.
- **Los partidos de fútbol se rechazaban** por los `:` de su identificador, en el servidor y en la app. Detalle: `docs/notificaciones_push_20261227.md`.

## 2026-12-27 · Motor de córners por equipo con cuota desde 1,20 (`futbol/motor-corners-equipo`)

- **Decisión del titular:** cuota real de 1,20 o más; probabilidad del 65 al 85 %.
- **Lee el archivo de PropLine, no `odds_snapshots`:** ahí solo entran Pinnacle y las casas admitidas, que casi nunca cotizan estas líneas.
- **La menor entre modelo y mercado, y la cuota mediana:** la misma prudencia de los demás córners, y un precio que se encuentra de verdad.
- **Se muestra desde el 65 % solo en estos mercados:** el mínimo general del 73 % los ocultaría. La regla de acceso no cambia para el resto.
- **Sin ventaja demostrada:** 116 pronósticos simulados, 71,8 % prometido y 80,2 % real. Detalle: `docs/corners_equipo_20261227.md`.

## 2026-12-27 · Historial de 30 días en fútbol, NBA y tenis (`historial/30-dias-todas-las-lineas`)

- **Decisión del titular:** ventana de 30 días y todas las líneas llenas.
- **Lo cuenta el servidor:** la app contaba sobre lo que alcanzaba a descargar (±4 días en NBA, 500 filas en fútbol) y por eso salía vacío.
- **La ventana acaba en el último partido resuelto, no hoy:** en diciembre no hay tenis; se enseñan las fechas para no engañar.
- **«Acertados» en vez de «Publicado»:** las líneas de jugador de NBA no pasan la regla de publicación (aciertan 56-59 % y prometen 71-73 %).
- **Córners por equipo sigue vacío:** no hay sellos y las casas admitidas solo dan líneas cerca del 50 %. No se rellena hacia atrás.
  Se corrigió que el lector horario descartara `team_corners` (`team: null`). Detalle: `docs/historial_30_dias_20261227.md`.

## 2026-12-26 · Destacado sellado de las ligas sin modelo (`futbol/destacado-sin-modelo`)

- **Decisión del titular:** sellar con las cuotas el destacado de Championship, 2. Bundesliga, Suiza y Noruega, sin encender el modelo.
- **Por qué una tabla propia (`db/124`) y no `predictions`:** una fila ahí contaría como pronóstico del motor en métricas, sello por partido y picks.
- **El ancla no va en el lote:** es el precio justo de Pinnacle, que no se publica desde el 3-oct.
- **Orden de despliegue:** `db/124` antes que el worker; sin la tabla fallaría el sello diario. Desplegado el 27-dic a las 02:06 UTC. Detalle: `docs/destacado_sin_modelo_20261226.md`.

## 2026-12-26 — El parley ya no lista los perdidos (`web/parley-solo-ganados`)
- **Petición del titular:** quitar los parleys perdidos de «Últimos 30» y «Día por día» en `/parley-del-dia/`.
- **El total se queda:** la lista va siempre junto a «X de N ganados», y la ganancia y la curva siguen contando los perdidos. Sin esa cifra,
  una lista solo de aciertos haría creer que casi todos se ganan (son 20 de 97).
- **Textos:** se retira la promesa de que los perdidos están a la vista. API, base y cadena de hashes no cambian; los de hoy se ven aunque fallen.

## 2026-12-26 · Championship: segunda medición, sigue sin modelo (`medicion/championship-20261226`)

- **No se activa:** 802 partidos, mejora del 1,25 % sobre la frecuencia de la liga con un intervalo que incluye 0 (C2). Igual que en noviembre.
- **Riesgo para la Premier:** añadirla la empeora 0,0142 de log-loss, IC95 [−0,0007, +0,0290], sobre todo por tres recién ascendidos.
- **Mercados:** las cuatro familias cumplen lo prometido, pero solo córners por equipo y tarjetas altas distinguen partidos; en más/menos goles y ambos marcan no aporta.
- **No repetir cada pocas semanas:** solo había 96 partidos nuevos. Detalle: `docs/backtest_championship_20261226.md`.

## 2026-12-26 — El aviso de «sin cerrar» cubre todos los deportes
- **Petición del titular:** que ningún módulo quede sin vigilar. `health.check_open_settlements` suma las tarjetas; NBA y tenis viven en
  bases que el worker no ve y los vigila `scripts/vigilar_cierres.py` (cron del host, una vez al día, solo lectura).
- **Tenis no se avisa partido a partido:** TML no trae la mayoría de las rondas previas y el 18 % de los sellados nunca tendrá resultado
  (33 de 181 del 22-nov al 13-dic). Se avisa si a los 16-30 días falta más de la mitad: la carga se paró o los nombres no casan.

## 2026-12-26 · Escalera: cobros ×2 a ×9 en 10 días (`escalera/cobros-nuevos-20261226`)

- **Decisión del titular:** cobros ×2 · ×3,50 · ×4,50 · ×6 · ×7 · ×9, la mayor probabilidad posible y hasta 10 días.
- **Regla:** cuotas de 1,30 a 1,40 (decisión del titular el mismo día) y 4 a 7 escalones, salvo ×2, que va en 2 de ≈ 1,42. Se toma el más probable que paga su parte, con precio casi justo. Sin freeroll.
- **Por qué no menos escalones:** con 2-4 de cuota más alta se completa casi igual (24,0 % frente a 23,8 %), pero cada escalón se acierta el 58 % y no el 73 %.
- **No solo destacados:** los de fútbol a 1,30-1,40 acertaron el 78 % (n = 131, sin demostrar) y solo los hubo 28 de 43 días; «el más probable del día», el 67 %.
- **Medido con el código real (54 días):** todos llegan al cobro en plazo; 23,8 % prometido y 27,0 % completado (lo esperable es lo prometido). No sube el 26 %: sube lo que cobran.
- **NBA:** en hándicap y total no se toma un precio mejor que el justo. Es de consenso, y ahí se acertaba de 1 a 7 puntos menos de lo prometido.
- **Tenis:** 36 h de espera antes de anular y solo ATP, WTA y Challenger.
- **App:** se quita el rango 75-97 %, que habría ocultado los escalones nuevos.
- **Desplegado** el 26-dic a las 22:35 UTC (worker y API `522e463f`). Detalle: `docs/escalera_cobros_20261226.md`.

## 2026-12-26 · Auditoría del reto escalera (`auditoria/escalera-20261226`)

- **Medido:** 14 de 54 retos cerrados completados (26 %). Los escalones aciertan lo prometido (≈ 80 %); falla el objetivo: hasta 6 aciertos seguidos.
- **El cobro manda:** ×1,30 ≈ 73 %, ×1,50 ≈ 64 %, ×2 ≈ 47 %. Deporte, mercado y días mueven 1-4 puntos. Valor esperado siempre negativo.
- **Objetivos ×4,5 a ×20 inalcanzables:** 6 pasos a 1,25 pagan ×3,9 y se marcan completados.
- **Tenis:** 77 de 86 escalones anulados a las 6 h; 53 tienen resultado después. Arreglarlo no sube los completados.
- **Decidido después:** los cobros de la entrada anterior. Detalle: `docs/escalera_auditoria_20261226.md`.

## 2026-12-26 · Nada queda abierto: por qué no se cerraban partidos y pronósticos

- **Decisión:** todo módulo tiene ahora un plazo en el que se cierra. Informe: `docs/cierres_auditoria_20261226.md`.
- **Sin resultado no es ganado:** a los 5 días la pata del parley se cierra nula y el boleto entero queda nulo. Tratarla como devuelta (cuota 1) habría dado por ganados boletos de los que no se sabe qué pasó.
- **El marcador de PropLine son juegos, no sets:** el ganador de tenis solo se deduce sin duda; el resto espera a los sets.
- **«No jugado» exige pruebas:** solo el calendario mundial, con todos los nombres de esos días reconocidos. La primera versión confundía Alanyaspor con Antalyaspor; se corrigió antes de escribir.
- **El plazo de 6 h de la escalera no se toca:** depende de lo que el titular decida en el PR #595.

## 2026-12-25 · NBA: un jugador sellado dos veces por identidad partida (`nba/identidad-duplicada`)

- **Qué pasaba:** Ja'Kobi Gillespie salió dos veces en el sello del 20173, y también el 19-dic; Kingston Flemings, el 18 y el 19-dic. SofaScore escribía
  su caja en una canónica y NBA oficial y PropLine en otra. Hay 9 jugadores así; desde el 1-dic solo esos dos se sellaron dobles.
- **Causa:** el parte en PDF ocupa el hueco `nba_oficial` de la canónica con el id `nombre:…`; al llegar el id numérico, `_persona` lo toma por otra persona.
- **Decisión:** se une al leer (`plantilla_pit.unir_identidades`), porque `nba.entidad` es inmutable. El nombre no basta: mismo equipo, partidos en común,
  los mismos minutos en todos y ninguna fuente con los dos ids. En los 9 pares la diferencia medida es 0,00.
- **Medido con los 28 partidos sellados desde el 15-dic:** 24 idénticos; en los otros 4 sale solo el duplicado (4 sellos menos) y sus compañeros recuperan
  minutos (hasta 2,5) y puntos (hasta 1,3 de media). El otro equipo no cambia.
- **Los sellos ya emitidos no se tocan.** La versión pasa a `props-2.4;…;id=huella;parte=nombre` para poder medirla aparte.
- **El pronóstico de equipo no cambia:** idéntico en los 4 partidos del ensayo. Sin tocar: `identidad._persona`, que seguirá creando identidades partidas.

## 2026-12-24 · Parley del día: primero la probabilidad, después la cuota (`parley/auditoria-20261224`)

- **Por qué:** el v2.1 perseguía cuotas fijas y acertó 34 de 160; los objetivos de 8,20 y 12,10, 4 de 79. Las patas estaban bien calculadas: fallaba el objetivo.
- **Decisión técnica (desplegada el 25-dic):** se publica `parley_prob` v3.0. En 54 días repetidos, 111 de 198. La sombra sellada de verdad iba 44 de 70.
- **No es ventaja sobre las casas:** el +6,4 % ± 7,3 de la repetición es compatible con el azar. No anunciar ganancia.
- **Cuarto nivel de 3,10 (decisión del titular, 25-dic):** 17 de 45 en la repetición, 30,5 % prometido. Se llena el último para no quitar partidos a los otros tres. Más patas solo compensan en cuotas altas; con 6 no mejora.
- **Menos patas, no más probables:** cada pata paga su margen; dos de 1,55 aciertan más que cuatro de 1,25.
- **Los modelos propios no intervienen:** recalibrarlos no cambia el parley.
- **No ocultar lo anterior:** los boletos del v2.1 siguen en el historial y en el total.
- Detalle: `docs/parley_auditoria_20261224.md`.

## 2026-12-24 · Córners y tarjetas de la ficha desde el mercado (`futbol/conteos-desde-mercado`)

- **Decisión del titular:** Pinnacle donde cotice, otra casa si falta y el modelo al final. Cambia la del 8-oct solo en ficha y destacado.
- **Una media por casa, no cada línea por su lado:** mejora más (−0,0050 ± 0,0017 en córners, −0,0084 ± 0,0039 en tarjetas) y evita 23 partidos con porcentajes contradictorios.
- **Sin demostrar:** el respaldo en Bovada cuando falta Pinnacle (268 partidos de tarjetas, −0,0039 ± 0,0124).
- **Sin tocar:** alta probabilidad, ampliada, escalera y parley. Córners «menos de 10,5» sigue prometiendo de más ahí.
- Detalle: `docs/ficha_ancla_conteos_20261224.md`. Desplegado el 25-dic 03:11 UTC; se apaga con `FICHA_ANCLA_CONTEOS=0`.

## 2026-12-24 — Nombres nuevos de PropLine: se aprende lo inequívoco y lo demás se avisa con su partido

- **Por qué:** PropLine cambia la grafía de los clubes y el calendario descartaba el partido. El aviso diario solo decía «25 nombres sin emparejar», sin decir qué se perdía.
- **Decisión:** `ingest/nombres_nuevos.py` compara palabras completas solo con los equipos que ya juegan esa liga. Exige los dos equipos identificados y que el club no tenga otro partido a menos de 44 h. Con duda, no asigna y `calendario` avisa por Telegram con fecha y equipos. En copas no aprende.
- **No se bajó el umbral difuso:** empareja clubes distintos, y un partido en el club equivocado es peor que uno que falta.
- **Medido con el archivo de PropLine:** 816 grafías de equipos de la liga: 777 bien, 39 abstenciones y 0 mal. De los 41 nombres añadidos a mano ese día habría resuelto 30, ninguno mal.
- **Límite conocido:** quitando todas las grafías iguales de un club falla 11 de 816 (Milan/Inter Milan, Paris FC/PSG, Zurich/Grasshopper, Estudiantes, LAFC/Galaxy). Esos clubes tienen hoy sus alias; no borrarlos.
- **Fuera de esto:** los rechazos `cruce_ya_existe` y `evento_gemelo` (eliminatorias de MLS y Liga MX, cruces publicados con dos fechas) siguen igual.
- **Los 39 alias:** Swansea, QPR, Norwich, Parma Calcio 1913, Lazio Rome, Bayer 04 Leverkusen, TSG 1899 Hoffenheim, RasenBallsport Leipzig, Stade Rennes, ES Troyes AC, PSV, Feyenoord Rotterdam, Estoril Praia, Sporting Braga, Santa Clara Azores, Grêmio-RS, Gremio Porto Alegre, RCD Mallorca, Mantova 1911, Gaziantep, Amedspor, Galatasaray SK, Odds BK, Bryne FK, Kongsvinger IL Fotball, Kongsvinger IL Toppfotball, Lillestroem SK, Lillestrøm SK, Tromsoe IL, Tromsø, Vaalerenga IF, Sandefjord Fotball, Chivas de Guadalajara, CD Guadalajara Chivas, C.F. Pachuca, Gimnasia LP, Varbergs BoIS, Östersunds FK, Ostersunds FK.

## 2026-12-24 · Recolector de SofaScore del VPS apagado (`docs/apagar-sofascore-vps`)

- **Decisión del titular:** SofaScore se baja solo desde su PC. Desde el VPS el sitio responde con un captcha y no se amplía la evasión ni el gasto en proxies.
- **Consecuencia:** con el PC apagado no entra nada de SofaScore. El xG y las tarjetas que falten los rellena SportsAPIPro a diario.
- **No borrar `~/sofascore-scraper`:** la subida desde el PC y los cargadores de fútbol y NBA usan esa carpeta.

## 2026-12-24 · Tenis v2.3: precio de mercado al corte y partidos largos (`tenis/v2-3-sombra`)

- **Decisión del titular:** el mercado entra en v2 (cambia la regla 7 del plan). El modelo se sigue entrenando sin cuotas; el precio sustituye a π después, porque
  ajustado junto a π propio este recibe peso ≈ 0. Como todos los mercados salen de una conjunta, **también el ganador sellado es el del mercado** cuando hay precio;
  π propio queda en el sello para seguir midiéndolo.
- **La corrección de partidos largos va sobre la conjunta, no sobre cada mercado:** el contrato recalcula los mercados y rechazaría números sueltos. Un solo
  parámetro por circuito, sin tocar la probabilidad de ganar. Solo mejor de 3 con tie-break a 7: los Grand Slam no se midieron.
- **No esperar más aciertos del ganador:** con la cuota del corte, 69,9 % antes y después en 143 sellos; mejora la probabilidad (log-loss −0,057). No bate al mercado.
- **Vigilar:** 24,7 % de terceros sets reales en 146 sellos, contra el sesgo histórico; y WTA sin precio, donde la corrección no fue concluyente.
- **Los precios se guardan solo a menos de 4 h del inicio:** el motor lee la última captura antes de T−60 min; el resto sigue en el archivo de PropLine.

## 2026-12-24 · NBA: 32 partidos sin caja de jugadores (`fix/nba-cajas-sin-jugadores`)

- **Hueco:** 30 partidos del 23 al 28-nov y 2 del 24-oct tienen marcador de ESPN pero ningún jugador: la oficial respondió 403 y el respaldo de
  PropLine se saltaba todo partido que ya tuviera `puntos`. Ahora mira si hay minutos de jugadores, y acepta un tramo de fechas
  (`NBA_PROPLINE_BOX_DESDE`/`_HASTA`). SofaScore no los tiene en el árbol del VPS.
- **Fiabilidad de PropLine:** en 4 partidos con caja oficial, 450 datos iguales de 450. Las 32 cajas suman 240 minutos por equipo y su marcador.
- **Punto en el tiempo:** la recepción es la de la carga; el motor las usa solo desde entonces. No son huecos los 18 eventos fantasma de PropLine
  del 30-oct, 2 suyos del 3-dic ni las 15 fichas duplicadas del 2-nov.
## 2026-12-24 · Ficha y destacado de fútbol desde el mercado, y 19 mercados derivados (`futbol/ficha-ancla-mercado`)

- **Por qué:** en producción el modelo pierde 0,027 ± 0,005 de log-loss en 1X2 frente a Pinnacle y su peso óptimo es 0, pero la ficha y el destacado seguían saliendo de él. Alta probabilidad, ya anclada, cumple (76,5 → 76,6 %).
- **Decisión del titular:** mercado donde haya cuota válida y encaje (residuo ≤ 0,02); modelo de respaldo. Se congela al predecir, no al abrir la página, para que lo publicado no cambie después. No va en el lote ni en `/matches/{id}` (decisión del 3-oct de no publicar el justo de Pinnacle); por lo mismo el 1X2 público sigue con el modelo salvo `FICHA_ANCLA_CABECERA=1`.
- **No esperar más aciertos:** el destacado acertará casi lo mismo; lo que se corrige es el porcentaje prometido.
- **Mercados nuevos:** solo los que pasan histórico y 2026/27, y solo con lambdas del mercado. No compiten por el destacado: ninguna casa los cotiza.
- **Descartado al medir:** aplicar el ajuste por alineación (+0,0006 ± 0,0010, n = 526) y recalibrar la temperatura del 1X2 (no se sostiene fuera de muestra).
- Detalle: `docs/ficha_ancla_mercado_20261224.md`. Desplegado el 24-dic 21:57 UTC (`1797055f`); la primera ancla real se guarda el 26-dic.

## 2026-12-24 · El entrenamiento NBA recupera los partidos sin caja de equipo (`fix/nba-entrenamiento-cajas-jugador`)

- **Por qué:** sin caja oficial de equipo el partido se descartaba. De 2026-27 solo entraban 255 partidos; del 10 al 23-dic, 66 de 111.
- **Decisión:** `exportar_equipo.py` suma la caja de los jugadores de una sola fuente (oficial, SofaScore o PropLine, por prioridad) y solo si los puntos cuadran con el marcador y los minutos con el reloj. No escribe en la base ni mezcla fuentes; el dato oficial de equipo siempre gana. La pretemporada queda fuera.
- **Medido:** 620 partidos recuperados (166 de 2026-27; en los demás, sobre todo playoffs). En los mismos 6.323 partidos el log-loss fuera de muestra pasa de 0,6170 a 0,6159 (−0,0011 ± 0,0005); en los 255 de 2026-27, −0,010 ± 0,008; en los 74 de diciembre, +0,015 ± 0,015 (ruido).
- **Definición de posesiones:** la fórmula da un 1,8 % más que la oficial, igual en cinco temporadas; 2026-27 ya usaba solo la fórmula. Reescalarla no cambia el error (±0,0003): se deja.
- **Sin caja en ninguna fuente:** 32 partidos de 2026-27 (30 del 23 al 28-nov y 2 del 24-oct).

## 2026-12-24 · La renovación de la NBA compara antes de instalar (`fix/nba-evaluacion-renovacion`)

- **Por qué:** la evaluación del cron medía siempre 2025-10 a 2026-04 (mismo 0,5980 en cada pasada) y su resultado no impedía instalar. Un fallo a medias dejaba `exportacion_auto.json`, que hacía fallar también la siguiente renovación.
- **Qué bloquea y qué solo avisa:** se bloquea lo que solo puede ser un artefacto defectuoso. La receta es fija, así que un mal rendimiento lo comparte el modelo activo: bloquear ahí solo lo dejaría caducar (168 h) y pararía los sellos. Por eso se avisa.
- **Umbral de salto (3 puntos de margen, 8 de total):** en 66 renovaciones semanales simuladas (2023-24 a 2025-26) el máximo fue 1,79 y 4,96.
- **Límite:** cada renovación trae 20-30 partidos nuevos; la comparación directa con el activo solo detecta fallos graves.
- **Hallazgo sin corregir:** el entrenamiento descarta los partidos sin estadísticas de equipo. Del 10 al 23-dic usó 66 de 111, y el 24-dic una renovación no aprendería ninguno. PropLine y SofaScore sí traen las de cada jugador, de las que podrían sumarse las de equipo.
- La clave de la base sale de `motor.env` y ya no está escrita en el guion.

## 2026-12-24 · Relleno diario por SportsAPIPro en vez de arreglar el scraper (`ops/relleno-sportsapipro-diario`)

- **Por qué:** SofaScore bloquea el recolector del VPS con un captcha; repararlo sería mejorar la evasión, y se descartó, igual que con el Turnstile de FotMob el 17-dic. `sportsapipro_relleno` ya existía sin cron.
- **Hora:** 23:25 UTC, porque el cupo (100/día, compartido con onces, tenis y cuotas) se renueva a las 00:00: se gasta lo que sobra.
- **Versión del scraper:** la instalada es la 3.1.0 con cambios propios (Scrape.do, ZenRows, Scrapfly, camoufox); la última es la 4.0.0. No se actualiza.

## 2026-12-24 · Respaldo al PC que aguanta cortes de internet (`ops/respaldo-pc-intermitente`)

- **Qué fallaba:** desde el 11-nov solo se completaron 6 copias de la base principal en el PC. La ventana visible moría al cerrarla o apagar el equipo, sin reintento hasta el día siguiente; la de NBA volvía a bajar 2,9 GB desde cero, y un corte dejaba un volcado truncado con nombre definitivo.
- **Decisión:** el PC del titular no tiene internet todos los días, así que no hay hora fija. `scripts/respaldo_vps.ps1` corre oculto cada 2 h, sale si hubo copia buena hace menos de 20 h, reanuda lo parcial y exige SHA-256 antes de dar el nombre final. Baja solo el último volcado de cada base: cada uno es completo.
- **Límite:** el VPS conserva 2 días de la base principal; sin internet en el PC no hay copia fuera del servidor. No borra copias antiguas del PC.

## 2026-12-24 · Archivo de PropLine por meses en el PC (`ops/archivar-propline`)

- **Decisión del titular:** los meses cerrados se guardan en su PC, en `data/propline_archivo/AAAA-MM/` (ignorado por git). `scripts/archivar_propline.py copiar|verificar|quitar`.
- **Qué puede salir del servidor:** solo `/v1/sports/soccer_*/odds` de meses cerrados. La API relee del archivo las cuotas de NBA y tenis de pronósticos ya sellados, y los cierres y resultados sirven para liquidar. `quitar` exige la copia verificada (SHA-256 de cada objeto y ninguno ausente) y `--confirmo`.
- **Trampa:** un contenedor que emite datos por stdout los duplica en `/var/lib/docker/containers`; siempre `--log-driver none`.

## 2026-12-24 · NBA: tasa por minuto cuando falta un anotador (`feat/nba-tasa-ausentes`)

- **Decisión:** la tasa sube según la producción que le falta al equipo frente a la liga y frente a quienes venían jugando, sin constante libre
  (sería calibración general). Criterio fijado antes de medir, cumplido en 2025-26 y con el mismo signo esta temporada, aunque menor.
- **Límite:** los props siguen peor que el mercado (Brier +0,0065) y en triples no se demuestra mejora esta temporada.
- Detalle y cifras: `docs/nba_tasa_ausentes_20261224.md`.

## 2026-12-24 · NBA: reparto de los minutos de los ausentes (`feat/nba-minutos-ausentes`)

- **Decisión:** los minutos esperados suman la falta o el exceso del equipo hasta 240, con coeficientes aprendidos: el suplente absorbe mucho más
  que el titular. El reparto proporcional se descartó porque empeora el error (5,00 → 5,31). Criterio fijado antes de medir y cumplido en 2025-26.
- **Límite:** los props siguen peor que el mercado (Brier +0,0071). Falta el aumento de tiros por minuto de los que quedan.
- Detalle y cifras: `docs/nba_reparto_minutos_20261224.md`.

## 2026-12-24 · NBA: solo se leía uno de cada cuatro partes de lesiones (`fix/nba-parte-cuartos`)

- **Causa:** la NBA publica un parte cada cuarto de hora con nombre `HH_MMPM`; el colector pedía solo en punto (`HHPM`, que da 403) y y media.
  El motor podía sellar con un parte de 45 minutos o más. El 403 se registra como «aún no existe», así que nada avisaba.
- **Decisión:** se piden los cuatro de cada hora, y solo los posteriores al último cargado: como cuenta la hora de recepción, uno atrasado
  entraría como el más reciente y devolvería un estado viejo. Se pierde ese parte intermedio, no el estado vigente.

## 2026-12-24 · NBA: el parte de lesiones no llegaba al motor (`fix/nba-parte-identidad`)

- **Causa:** el PDF no trae id, así que `parte_oficial` crea la entidad `nombre:<normalizado>`; `identidad._persona` no la une porque el
  canónico ya tiene alias de la misma fuente (`nba_oficial`, el id de la caja). `plantilla_pit` cruzaba por id exacto: `estado` salió vacío en
  todos los sellos de jugador desde el 3-nov (773 «Out» sellados con ≈ 82 % de jugar; jugaron 2).
- **Decisión:** se cruza al leer, por nombre normalizado y solo entre los dos equipos del partido; con el nombre en ambos lados no se adivina.
  No se reescriben identidades: `nba.entidad` y `nba.dato` son inmutables. La versión de props añade `parte=nombre` para medir por separado.
- **Límites:** no reparte los minutos de los ausentes entre los compañeros ni cambia el pronóstico de equipo (`impacto_bloqueado`).

## 2026-12-24 · Por qué se paran los pronósticos y la captura (`ops/causas-paradas`)

- **Disco, causa de fondo:** el archivo de PropLine crece ≈ 0,5 GB/día (88 % son cuotas de las ligas del motor y la NBA: no hay nada que dejar de pedir), pero lo que cruzó el límite el 17 y el 18-dic fueron los despliegues: la capa del navegador del worker (3,2 GB) se reconstruyó tras borrar la caché. `deploy.sh construir` parte de la imagen que corre si las dependencias no cambian (≈ 30 MB en vez de varios GB), exige espacio libre y `deploy.sh limpiar` lista o borra imágenes sin uso ni mención.
- **Candado de FotMob:** cinco tareas compartían `flock -n` y arrancaban en el mismo segundo que `previos`; la que perdía se saltaba sin dejar rastro (`referencias`, 2 de 6 días; `resultados`, 10-16 de 24 h). Ahora solo `previos` se salta el turno, las demás esperan. `tests/test_crontab_candados.py` lo exige para cualquier candado compartido.
- **Partidos sin cerrar:** `referencias` miraba 4 días atrás y `resultados` 10; un bloqueo más largo dejaba partidos abiertos para siempre. Ambos miran 30 días (el hub de la liga ya trae la temporada: sin peticiones extra en `referencias`).
- **Consenso caducado:** el lote diario guardó consensos de hasta 108 h. Máximo 12 h (`CONSENSUS_MAX_AGE_HOURS`). No alteró probabilidades: la mezcla con el mercado y el residuo están apagados en el modelo activo, y picks, alta probabilidad y escalera ya exigían ≤ 6 h.
- **Avisos:** `scripts/vigilar_captura.py` (cron del host) avisa a las 3 h sin capturas y dice el motivo; el chequeo diario suma «referencias de FotMob».

## 2026-12-24 · Aviso de disco del VPS por Telegram (`ops/aviso-disco`)

- **Por qué:** el recolector de PropLine se detiene con menos de 5 GiB libres y estuvo parado del 18 al 24-dic. El chequeo diario sí marcó «última captura hace 145 horas», pero nada señalaba al disco ni avisaba antes de llegar al límite.
- **Decisión:** `scripts/vigilar_disco.py` corre en el host por cron, sin Docker ni dependencias, para avisar aunque fallen los contenedores. Umbrales: 15 GiB (aviso, recuerda cada 24 h) y 8 GiB (urgente, cada 6 h). A ≈ 0,5 GB/día de PropLine, el primero da unas tres semanas de margen.
- **Fallos:** si Telegram no responde no se guarda el estado y la hora siguiente reintenta; el registro solo anota el tipo de error porque la URL lleva el token.

## 2026-12-17 · Auditoría de pagos de Whop y Google Play (`pagos/auditoria-whop`)

- **Qué se vio:** el «pago» que llegó era una renovación del sandbox (cuenta de prueba); en la base no hay ningún cobro real. Whop live no se ha ejercitado desde que la clave se movió a `/control/pasarelas` (17-nov) y esa clave no puede leer pagos ni webhooks.
- **Conciliación (`comercial/whop_conciliar.py`, cron cada 30 min en el worker):** el acceso solo salía del webhook, y un pago sin cuenta o con plan desconocido devolvía 200 (Whop no reintenta) con solo una alerta. Ahora se lee `GET /payments` y se aplica con la misma función idempotente. Necesita `payment:basic:read` en la clave de Whop; sin él avisa una vez al día en vez de fallar callada.
- **Reembolsos:** se suman por pago (`whop_ajustes`, db/122). Total → revoca y pide `PATCH /memberships/{id} cancel_at_period_end` (no el corte inmediato: `membership.deactivated` revocaría también periodos ya pagados y legítimos). Parcial → no quita el acceso y avisa una vez; la decisión es del titular.
- **Contracargos:** `dispute.created/updated` formales (`needs_response`, `under_review`, `lost`) revocan y cancelan; `won` solo avisa, porque las suscripciones solo se revocan (db/043) y restaurar es una concesión manual. `warning_*` y `dispute_alert.created` solo avisan. El webhook de pruebas ya no toca pagos de producción ni al revés.
- **Ingresos:** las compras de prueba de Google Play se guardaban con el importe real (42 filas, 16.688 MXN) y el panel las sumaba. Las nuevas se guardan con 0 y `ingresos_30d` excluye cualquier concesión con `store_transactions.environment='sandbox'` (las filas viejas no se pueden corregir: db/043).
- **Pendiente del titular, sin código:** (1) dar `payment:basic:read` (y `member:manage` para cancelar) a la clave de producción de Whop; (2) añadir `dispute.created`, `dispute.updated` y `dispute_alert.created` a los webhooks de producción y sandbox; (3) una compra real de 19,90 y su reembolso para probar el flujo live; (4) la clave `WHOP_API_KEY` del `.env` del VPS está muerta (401), solo vale la del panel.
- **No verificado:** la cancelación contra el sandbox real de Whop y los nombres exactos de `substatus` de disputa (el código busca la palabra `dispute`). Sin desplegar.
## 2026-12-17 · Relleno de xG y tarjetas desde SportsAPIPro, preparado y sin aplicar

- `ingest/sportsapipro_relleno.py`: ensayo por defecto, solo parejas en NULL, exige mismo marcador además de liga, nombres y ±36 h; una tarjeta que SofaScore omite queda NULL, no 0.
- Carpeta de archivo propia para no consumir el tope de `sportsapipro_alineaciones`; la reserva sobre la cuota del proveedor (100/día compartida) protege onces y cuotas.
- Ensayo en el VPS (sin escribir): 220 pendientes desde el 4-dic, 6 peticiones dieron 27 emparejados y 5 con datos (xG y amarillas). Falta el visto bueno del titular para aplicar.

## 2026-12-16 · NBA: la salud de la captura se avisa aparte del motor

ESPN respondió 403 del 2 al 16-dic sin aviso: las alertas salían del resumen del motor, y sin hora de salto no había partido que omitir.
`alertas.salud()` lee `nba.captura` directamente, antes de sellar. Se cuenta desde el primer fallo (no desde el último éxito) para que un
parón sin peticiones no avise; la ventana de resultados es de 7 días para no repetir huecos viejos a diario. Sin desplegar.

## 2026-12-16 · NBA: PropLine como respaldo de resultados

- El titular autorizó usar PropLine `/events/{id}/stats` cuando falta la caja oficial (prioridad 6). Contraste: un partido idéntico a cdn.nba.com.
- El motor solo ve datos anteriores al corte: tras una carga tardía hay que reanudar después del salto de los partidos con corte ya pasado.
- Falta decidir si `propline_box` corre en cron; sin él los resultados nuevos pueden volver a dejar huecos que el motor no detecta.

## 2026-12-16 · NBA desplegado; motor pausado hasta completar la historia

- Se prefiere no publicar a sellar con un hueco del 2 al 12-dic: los sellos no se deshacen (decisión del titular).
- La simulación sellaba todos los partidos con solo 3 días recuperados: la regla de historia atrasada mira la última fecha, no los huecos.
- Scrapfly con ASP cobra a veces 25 créditos por box; con tope 40 la recuperación puede no avanzar. Falta decidir presupuesto o fuente.

## 2026-12-16 · NBA sin hora de salto ni resultados desde el 2-dic: no depender de ESPN

- ESPN responde 403 a `espn_directo` desde el 2-dic 17:45 UTC (100 % de las peticiones). Era la única fuente de `inicio_programado_utc`
  y la única que marcaba un partido como final; sin eso no se pedían los box de cdn.nba.com. Sellos: el último, 4-dic.
- No se intenta saltar el bloqueo de ESPN. La hora sale de PropLine (`commence_time`, archivo compartido, sin peticiones nuevas) y el box
  se pide cuando ya debería haber terminado (salto + 4 h, o la mañana siguiente si no hay hora); si la NBA no lo da por final, se reintenta.
- Sin desplegar. Pendiente del titular: desplegar `nba-captura` y recuperar los box del 2 al 15-dic (≈ 72 partidos, Scrapfly).
- Sigue abierto: nadie avisó en dos semanas de que un colector fallaba en todas las pasadas; SofaScore no carga ningún partido NBA.

## 2026-12-16 · Recorrido guiado integrado con main

- Conflictos resueltos conservando ambos lados; caché de `app.js`, `tour.js` y `conversion.css` a `tour-20261216`. Verificado: web 305/305, Flutter 706/706 y el recorrido en escritorio y móvil contra datos de producción. Las pruebas de Python no arrancan en este equipo (temporales denegados): quedan para el CI.

## 2026-12-16 — Cortes de la cartelera NBA

- Causa de los cortes revisados: el núcleo mata consultas de `nba-db` por su tope de 512 MB (27 veces en los registros; las horas coinciden con los avisos de Sentry).
  Las consultas miden milisegundos y la API abría una conexión por hilo sin límite; que las ráfagas sean lo que llena la memoria es deducción, no está reproducido.
- Medido tras desplegar (18:11–18:14 UTC): hasta ~20 MB por conexión, 146 MB con 7; con 40 no cabía en los 512 MB. Sin caídas en esa ventana.
- Cupo de 8 conexiones en `nba-api` y reintento en `parley_nba_revisor`. El tope de memoria de `nba-db` no se toca sin decisión del usuario.

## 2026-12-16 · Tres errores de Sentry: escalera, índice PropLine `:ro` y destacado con candado

- Escalera: el CHECK de la 103 perdió los mercados de tenis que el motor guarda; db/121 lo amplía (aplicada el 16-dic).
- SQLite WAL en volumen `:ro` sin `-wal` no puede crear `-shm`: se abre `immutable=1` solo en ese caso (con `-wal` presente sigue fallando, para no leer datos viejos).
- Destacado con candado: la app no recibe `destacado_app`, igual que antes pero sin error.

## 19-nov-2026 · Auditoría del parley: errores corregidos y parley por probabilidad en sombra (`fix/parley-auditoria-20261119`)
- **Causa de tantos perdidos:** el diseño, no las probabilidades. Con cuota objetivo fija y p de mercado, el boleto acierta ≈ 1/cuota: 8 de 42 ganados, todos dentro de lo prometido (8,20 y 12,10: 0 de 20, esperado ≈ 2). El artefacto «aprobado» es `metodo: mercado` en las 15 categorías.
- **Decisión del titular: corregir y rediseñar en sombra.** `parley_prob` elige primero la probabilidad (2/3/4 patas, p ≥ 0,60/0,45/0,33) en mercados que cumplen lo prometido. Se sella como otra estrategia (`parley_probabilidad`, ámbitos `sombra*`) y no se publica. Sustituye al v2 solo con 30 días que cumplan (`parley_v2_datos comparar`).
- **Errores:** el CHECK de ámbito impedía sellar `nba_dia` (37 fallos; las pruebas simulan la base, por eso ahora una prueba cruza el código con el SQL). La API ya no enseña el same-game ni la sombra, y la web cuenta solo `publicado`. El tenis ITF/UTR y los dobles quedan fuera porque no se pueden liquidar. Un aplazado pasa a nulo solo si se observó así ≥ 48 h después.
- **Arnés:** en un worktree sin `.venv`, `harness_check.sh` cae en el alias `python3` de Windows y se cuelga; y el Python del `.venv` principal no puede crear temporales (PermissionError). Se corrió con el Python del sistema.
- Detalle: `docs/parley_auditoria_20261119.md`.
## 19-nov-2026 · Límite del ajuste de goles 0,020 en la línea de alta probabilidad (`quantfut-worker:d270094a`)

- **Decisión clave:** el titular aprobó subirlo a 0,020 tras la medición (PR #514). Se aplicó con un límite PROPIO de la alta probabilidad (`MAX_RESIDUO_AJUSTE_ALTA`) y no cambiando la constante global: `ajuste_goles` también lo usan la escalera (y el parley), la primera mitad y las pruebas históricas, que no se midieron con 0,02. Subir lo no medido habría ampliado el cambio más allá de lo aprobado; el parámetro opcional `max_residuo` lo permite sin tocar esas rutas.
- **Pendiente:** (1) verificar la primera selección real del 19-nov (09:00 UTC); (2) medir escalera, parley y primera mitad por separado antes de subirles el límite; (3) repetir la confirmación con producción cuando el incremento llegue a 300 partidos.
## 18-nov-2026 · Medición del límite del ajuste de goles: la regla permite subirlo a 0,020 (rama `medicion/residuo-ajuste-goles`, sin cambio de reglas)

- **Hallazgo:** `MAX_RESIDUO_AJUSTE = 0,01` (5-oct, sin medición) deja sin candidatos de goles al ~34 % de los partidos (football-data 33,9 %, producción 36 %). La prueba histórica original aplicó ese mismo límite, así que validó los mercados de goles solo donde el ajuste encaja: sesgo de selección.
- **Método:** protocolo y criterio fijados y subidos ANTES de calcular (`docs/medicion_residuo_ajuste_20261118.md`, commit `9f7f1913`). 14.216 partidos de football-data (el mismo conjunto de la prueba original), errores por partido (los candidatos de un partido no son independientes), tres condiciones sobre el incremento de cada límite.
- **Resultado:** la calibración NO empeora con el residuo: todos los grupos aciertan más de lo prometido (A +0,84, B +1,15, C +1,24, D +0,85 puntos). Por el criterio fijado, 0,015 y 0,020 se aceptan; 0,03 se rechaza por una sola celda (más de 1,5 goles, 0,67-0,72, −3,38 ± 1,45). **Propuesta: 0,020** (+4.128 partidos, el 29 %, recuperan candidatos). Con el rho de la prueba original (−0,0613) pasan los tres.
- **Producción (1-17 nov), informativa:** incrementos de 63-90 partidos, por debajo del mínimo de 300; el grupo B queda en −1,99 ± 2,27. No contradice (≈1,4 desviaciones), pero tampoco confirma: repetir cuando haya 300 partidos de incremento (unos 2 meses).
- **Decisión pendiente del titular:** cambiar la constante a 0,020 es una regla del motor; no se tocó. Solo afectaría a selecciones futuras. La vigilancia en vivo (`alta_prob.control`) se mantiene.

## 17-nov-2026 · Reto escalera compacto (solo vista, sin tocar datos)

- Petición del titular: menos scroll en `/reto-escalera/` sin perder información. Cada escalón es ahora una fila desplegable (`<details>`): pronóstico, partido y cuota siempre visibles; probabilidad, casa y sello al abrir. El pendiente va abierto y el liquidado plegado; de cada reto se ven los 3 escalones más recientes y el resto bajo «Ver N escalones anteriores». Los retos sin escalón se agrupan en una sola tarjeta (con su barra y su regla).
- Por qué así: con 6 retos de objetivo distinto la lista medía ~4.100 px (escritorio) y ~3.950 px (móvil); ahora ~1.420 y ~1.750. Solo se tocan `conversion-views.js` y clases nuevas en `conversion.css` (hoja ya existente de estas vistas); las hojas protegidas del 27-oct no cambian. Textos y datos idénticos, las 315 pruebas del frontend pasan. Se despliega solo esos dos archivos (regla de DEPLOYS.md).
- Parley del día (misma petición): cada combinada del día es un `<details>` (abierta la que está en juego y la gratis; las liquidadas plegadas con estado, cuota y probabilidad a la vista); en «Día por día» cada parley es una fila desplegable, se ven los 3 días más recientes y el resto bajo «Ver N días anteriores»; patas y tarjetas bloqueadas más compactas. Mismo alcance de archivos y sin cambiar textos ni datos.

## 17-nov-2026 · Recorrido guiado de bienvenida en la web y en la app (`web/tutorial-entrada`)

- **Decisión (pedido del titular):** un recorrido de 8 pasos, propio y no copiado de la referencia, que señala elementos reales y termina en «crear cuenta». Web: `frontend/tour.js` (fuera de `#app` porque `render()` lo reemplaza entero; cada paso busca su elemento por selector y se recoloca al repintar, desplazar o cambiar de tamaño). App: `lib/product/app_tour.dart` con anclas `GlobalKey` en el selector de deporte, barra inferior, monedas, VIP, menú y Perfil.
- **Sin hoja CSS nueva** (regla del 27-oct): tarjeta `cyber-card`, etiquetas `cyber-badge`, progreso `cyber-progress`, botones `primary-button`/`cyber-btn`; solo disposición `.qf-tour-*` dentro de `conversion.css`. `original-css.test.mjs` sigue verde.
- **Cuándo sale:** una vez por navegador/dispositivo (`localStorage qf_tour=v1`; preferencia `app_tour=v1` en la app). Se marca como visto al abrirlo para no insistir si lo cierran a medias. En la web espera al aviso de cookies y a que carguen los pronósticos; solo en páginas en español (el texto no está traducido a en/pt). Se repite desde «Recorrido guiado» en el pie (web) y desde el menú (app). Subir `TOUR_VERSION` / `appTourVersion` lo vuelve a ofrecer a todos.
- **Pasos omitidos, no rotos:** si un elemento no está a la vista (sin pronósticos hoy, barra móvil vs. escritorio) el paso se salta y la numeración se recalcula. En móvil la tarjeta es una hoja que se coloca arriba o abajo para no tapar el elemento.
- **Textos de la app:** 35 claves `tour*` en los 6 idiomas. Se evitó «→» en los textos: la fuente Exo 2 no lo trae y sale un cuadro.
- **Trampa encontrada por las pruebas:** `TweenAnimationBuilder` no admite destino nulo; el paso de bienvenida (sin foco) lo rompía. Y `ButtonStyle.textStyle` sin `fontFamily` pierde la fuente del tema.
- **Verificado:** web 303/303 y recorrido completo en escritorio y móvil (375 px) contra datos reales de producción mediante un proxy local; Flutter 703/703 con capturas de los pasos. **No verificado:** las pruebas de Python (`test_web_console`, ruta `/tour.js` nueva) — el equipo deniega a Python crear temporales; y la app en un dispositivo/emulador. Sin desplegar. App: subir el código de versión al compilar. Al desplegar la web subir `app.js?v=` (ya apunta a `tour-20261117b`).

## 16-nov-2026 · SharpAPI como respaldo interno de cuotas

- El quinto nivel consume las capturas locales. El titular autorizó las consultas necesarias a SharpAPI para ampliar el capturador de fútbol a NBA y tenis. El catálogo y las respuestas prepartido de ambos deportes se comprobaron con la clave del VPS. La disponibilidad depende de las casas incluidas en el plan.
- Las rutas públicas conservan desactivado este nivel para limitar el uso a análisis personal. El archivo está montado en el ejecutor del VPS desde el despliegue de adadef85. [Guía de operación](../docs/sharpapi_captura_20261102.md#respaldo-interno-desde-el-archivo).

## 17-nov-2026 · Destacado de fútbol: casillas según el mercado y resumen redactado con IA (`app/destacado-futbol-recetas`)
- **Decisión (pedido del titular):** la tarjeta del pronóstico destacado deja de mostrar siempre las mismas cuatro casillas. Cada mercado pertenece a una receta (resultado, goles, equipo, general) con una lista de prioridad; el servidor elige las tres primeras casillas con dato tras la probabilidad y una casilla nunca queda vacía (si falta un dato sube la siguiente). `src/qf/api/analisis_futbol.py`; la ficha (`fichas.py`) añade victorias, empates y partidos con gol por equipo y la media de empates de la liga.
- **Por qué faltaba el xG:** el destacado de la app (`pick_de_destacado`) no llevaba el xG proyectado, así que la casilla salía «—». Ahora sale de las lambdas del modelo (`partido_mercados.lambdas_goles`).
- **Resumen redactado:** APIMart redacta los 6 idiomas en una llamada por (partido, mercado, huella de los datos), fuera de la petición (hilo aparte, una sola vez, reintento a la hora si falla) y se guarda en `analisis_resumen` (db/118). Toda cifra del texto debe estar en los datos entregados; si no, se descarta y la app usa su plantilla. Sin clave de APIMart no se genera nada. Abre con la conclusión (gancho) y cierra con precio frente a cuota justa.
- **Textos (pedido del titular):** «Modelo algorítmico» (cabecera y chip) y «Resumen del pronóstico»; sin etiqueta «Redactado con IA». 20 textos nuevos o cambiados en los 6 idiomas.
- **Alcance:** solo fútbol y solo la app. Córners, tarjetas y primera mitad caen en la receta general hasta medir su cobertura; NBA y tenis, la web y el resumen generado al sellar (no al abrir) quedan para siguientes PR. La ficha cacheada trae el bloque `analisis` solo en `mercados.destacado_app`.
- **Despliegue pendiente:** aplicar `db/118_analisis_resumen.sql` y desplegar la API (`DEPLOYS.md`); la app necesita un build nuevo.

## 17-nov-2026 · Destacado de NBA: casillas según el mercado y resumen redactado (`app/destacado-nba-recetas`)
- **Decisión (pedido del titular, mismo criterio que fútbol y tenis):** tarjeta de análisis del destacado de NBA con tres recetas: `ganador` (ganador y hándicap: margen proyectado, forma de los últimos 6, diferencial de puntos), `total` (total proyectado, ritmo, total medio de los cara a cara, ataque) y `equipo` (puntos proyectados del equipo, su ataque contra la defensa del rival, ritmo). Descanso y bajas confirmadas completan cuando falta otro dato. `src/qf/api/analisis_nba.py`.
- **Ritmo sí existe:** el sello del modelo trae `escenarios.posesiones_regulacion` (posesiones proyectadas del partido) y `mu` (puntos proyectados de cada equipo); la medición anterior solo miraba las posesiones capturadas por partido, que esta temporada no hay. Todo sale de lo que `nba-api` ya publica y `nba_datos` ya lee (cartelera sellada, estadísticas de equipo a la fecha, reporte oficial de bajas): no se calcula ninguna probabilidad.
- **Mercados de jugador sin receta:** conservan la tarjeta compacta (falta exponer media, minutos y rival por jugador). Un partido sin sello (el sello es ~1 h antes del inicio) no tiene destacado ni análisis.
- **Entrega:** `GET /web/deportes/nba/analisis/{id}` en la API de QuantFut, no en `nba-api`: Caddy envía `/nba/v1/*` directo a ese contenedor y desplegarlo es otro circuito. La app solo pinta la tarjeta si el `mercado_id` es su destacado.
- **App:** el panel de tenis pasa a ser `SportForecastPanel` (tenis o NBA, `nba: true`). 17 textos nuevos en los 6 idiomas. Resumen con la misma maquinaria que fútbol y tenis (`resumen_para`, `significado` en inglés por reglas, sin hablar de precio).
- **Límites:** «bajas» cuenta jugadores `Out` del reporte oficial, no minutos ni impacto por jugador (`metricas_bajas` llega vacío y el modelo de impacto está bloqueado en el sello: `impacto_bloqueado`). Sin verificar visualmente en la app ni generado un resumen real para NBA.



## 17-nov-2026 · Destacado de tenis: casillas según el mercado y resumen redactado (`app/destacado-tenis-recetas`)
- **Decisión (pedido del titular, mismo criterio que fútbol):** la tarjeta de análisis del pronóstico destacado de tenis, con las casillas que ayudan a ese mercado. Dos recetas: `ganador` (ganador, hándicap de sets y de juegos, ganador del set: saque retenido, ranking, cara a cara, quiebres, forma, victorias en la superficie) y `duracion` (juegos y sets totales, tie-break: saque, partidos a tres sets, quiebres, forma). `src/qf/api/analisis_tenis.py`.
- **Fuente: `tenis-db` (TML), no API-Tennis.** El feed de estadísticas de la app sale de API-Tennis, que vence y que el titular descartó; Hold % y Break % solo existen en TML. Hold % = 100 − (puntos de quiebre afrontados − salvados) / juegos de saque; Break % es lo mismo medido sobre el rival. Ventana de 52 semanas; la superficie del partido solo si ambos tienen ≥ 8 partidos con estadística (si no, todas las superficies, y la casilla lo dice); ≥ 15 partidos para fiarse de un Hold/Break general.
- **Jugadores por nombre exacto y ÚNICO dentro del circuito del torneo** (ATP/WTA). Con duda o sin dato no hay tarjeta: la app conserva la compacta de siempre. Es preferible a mostrar los datos de otra persona.
- **Ranking en la misma semana:** la última fila de cada jugador es de semanas distintas y salía «1 contra 1» (Sinner y Zverev). Se compara en la última semana que tienen los dos y se omite si pasa de 35 días. Lo encontró la prueba real, no las unitarias.
- **Entrega:** `GET /web/deportes/tenis/analisis/{id}` (hermano de `/estadisticas/{id}`), con `mercado_id`: la app solo pinta la tarjeta si su destacado es ese mercado. No se tocó el contrato `/deportes/v1` (la app de tenis lee `/web/deportes/tenis`, no el contrato) ni el modelo `SportEvent`.
- **Resumen redactado:** misma maquinaria que fútbol (`analisis_futbol.resumen_para`, parametrizada por deporte y glosario): una vez por huella de datos, en hilo aparte, tabla `analisis_resumen`, cifras comprobadas, `significado` en inglés por reglas y sin hablar de precio (tenis no publica cuotas).
- **App:** `TennisForecastPanel` (`sport_forecast.dart`) reutiliza `ForecastTile` (antes privada) y el detalle de tenis lo muestra desde `_FeaturedSlot`. 8 textos nuevos en los 6 idiomas.
- **Límites:** TML llega semanal, así que forma y ranking pueden ir una semana por detrás y no incluyen el torneo en curso; la fatiga sigue sin fuente diaria. Sin verificar visualmente en la app. Falta el resumen real con APIMart para tenis (probadas las casillas con datos reales). NBA y la web, en otros PR.



## 16-nov-2026 · Pasarelas de pago en /control con sandbox solo para cuentas de prueba (`feat/pasarelas-pago`)
- **Decisión (pedido del titular):** las claves de Whop (producción y sandbox) se configuran en `/control/pasarelas` en vez de en el `.env`; cifradas con `cifrado.py`, solo se ve la máscara, auditadas. Producción sigue con el entorno si no hay claves guardadas.
- **Por qué NO hay interruptor global real↔sandbox:** con la tarjeta de prueba cualquier visitante obtendría Plus gratis y los planes reales no existen en el sandbox. El sandbox es solo de las cuentas de `pasarela_cuentas_prueba`; el resto siempre paga en producción, y una cuenta de prueba sin claves falla en vez de caer a producción.
- **Webhook propio** `/webhooks/whop-sandbox` con su secreto: concede solo a cuentas de prueba, importe 0, nota `whop-sandbox:`, `modo='sandbox'` y nada hacia Meta. Plan de sandbox en `plans.whop_plan_id_sandbox`.
- Sustituye al PR #465 (`WHOP_API_BASE` + instancia aparte); guía en `docs/pasarelas_pago_20261116.md`.
- **Sin verificar:** contra el sandbox real de Whop (faltan las claves, que las pone el titular en la pantalla) ni la página en un navegador; hay pruebas con base real. db/117 antes que el código.


## 16-nov-2026 · La carga TML de tenis ya no duplica al recargar (`fix/tml-carga-idempotente`)
- **Qué pasó:** al cargar a mano la descarga semanal del 16-nov, `tenis-db` pasó de 495.039 a 668.406 resultados (172.692 partidos con varias filas), 785.722 estadísticas, 631.387 rankings y 61.150 aserciones. `recibido_en` forma parte de las claves únicas (`ON CONFLICT ... recibido_en DO NOTHING`) y cada descarga semanal trae una fecha nueva, así que cada recarga insertaba otra copia de todo. Las tres cargas anteriores no lo mostraron porque cargaron archivos distintos cada vez. Se restauró el respaldo previo (la base duplicada quedó como `tenis_duplicada`, sin borrar).
- **Decisión:** el escritor (`tml_escritor.py`) compara antes de insertar. Resultado y estadística solo añaden una NUEVA VERSIÓN si el contenido cambió (las correcciones del proveedor se conservan, 210 partidos en esa descarga); ranking omite lo ya publicado; las aserciones de jugador omiten un valor ya registrado (se compara como texto). No se toca ninguna restricción ni trigger de la base.
- **Coste aceptado:** una aserción que vuelve a un valor antiguo (A→B→A) no se registra de nuevo; el último por `recibido_en` puede ser entonces B. No se observó en datos reales.
- **Prueba:** `test_carga_tml_recarga_semanal_con_otra_fecha_de_recepcion_no_duplica` y `test_carga_tml_correccion_del_proveedor_anade_solo_una_version`; la antigua de idempotencia usaba la misma fecha de recepción y por eso no lo veía.
- **Ensayo con datos reales (16-nov):** respaldo previo restaurado en `tenis_ensayo` y descarga `20261116` cargada dos veces con el código corregido: 495.714 partidos (+675), 495.924 resultados (+675 y 210 versiones corregidas), 519.332 estadísticas, 463.870 rankings, 47.810 aserciones; la segunda pasada no añadió filas.
- **Pendiente:** desplegar en el VPS (`cargar_tml.sh` corre en la imagen `tenis-motor`) y añadirlo al cron de los lunes después de la descarga. La fatiga sigue necesitando una fuente diaria.



## 16-nov-2026 · El destacado de la app es el de la web (`app/destacado-servidor`)
- **Causa de la diferencia:** la web recibe el destacado ya elegido por el servidor (`aplicar_acceso_web`: de TODOS los mercados, también los VIP y los complementarios, con cuota de casa); la app lo calculaba sola con los pronósticos abiertos que le llegan. En Albacete–Celta II la web destacaba la doble oportunidad (78 %, 1,23) y la app solo tenía abierto «Más de 0,5» (87 %, 1,11 < 1,20), así que mostraba «ningún pronóstico entra en el destacado».
- **Decisión del titular:** igualarlos. `mobile.mercados_partido` añade `mercados.destacado_app` (forma de pick, abierto y gratis) calculado con la regla web; la app lo pinta y solo cae a su regla local si el servidor no lo manda (versión antigua). La lista de mercados y sus candados de la app NO cambian; solo el destacado puede salir de un mercado que en la app sigue con candado.
- Costo: la ficha de la app calcula la lista web una vez más por partido (solo para el destacado).


## 16-nov-2026 · Cupos de gratis por deporte y vista «Ayer» en la app (`control/cupos-gratis-vip`)
- **Decisión (pedido del titular):** el menú `/control/cupos` (db/116, `comercial/acceso_cupos.py`) fija, por deporte (fútbol, NBA, tenis) y por cliente (web / app), cuántos destacados gratis hay al día (los de mayor probabilidad) y cuántos mercados gratis por partido; todo lo demás es VIP con candado. Casilla vacía = sin límite. Los valores de la migración reproducen el comportamiento anterior (fútbol web 3 mercados, fútbol app 0 fuera de sus gratis, NBA y tenis todo abierto), así que desplegar no cambia nada hasta que el titular edite.
- **Por qué los cupos viajan en `/cliente/v1/config` (`acceso.cupos`, aditivo):** NBA y tenis no tienen candado en el servidor; su web y su app los aplican retirando de `markets` lo que es VIP (`conAcceso` en `sports-data.js`, `applyQuota` en `sports_feed.dart`) y dejando solo el recuento. Es presentación sobre datos públicos, no protege contenido; fútbol sí lo aplica en el servidor (`partido_mercados`), sin enviar selección ni cuota de lo bloqueado.
- **Día cerrado = todo abierto:** un partido de un día ya pasado se ve entero en ambos clientes (igual que `ventana.dia_cerrado`); los cupos solo rigen lo que aún no se ha jugado.
- **App, vista «Ayer»:** la tira de días arranca en ayer en fútbol, NBA y tenis, y el selector de fecha admite ayer. `mobile.visible_agenda(rows, hasta)` conserva los terminados anteriores al inicio de hoy del visitante (antes salían siempre de Inicio, decisión del 12-oct que sigue vigente para hoy). Los mercados de un partido jugado se ordenan como en la web: acertados por cuota de mayor a menor, pendientes, fallados al final, con su etiqueta (6 idiomas).
- **Arnés:** `harness_check.sh` corría pytest sin `apps/tenis/src` en el PYTHONPATH y fallaba al recolectar 36 módulos en la rama de trabajo; ahora usa el mismo que CI (separador `;` en Windows).
- **Sin verificar:** la pantalla `/control/cupos` en un navegador y la app en un dispositivo; solo hay pruebas automáticas. Sin desplegar (aplicar db/116 antes que el código).

## 16-nov-2026 · Plan Básico (`plus_1m`) baja de 22,99 a 19,90 USD/mes (decisión del titular)
- **Dónde vive el precio:** la web lee `plans.price_cents` de producción (cambio sin despliegue, vía `suscripciones.update_plan`, auditado como `plan.editar`: 2299 → 1990). El cobro real lo fija el plan de Whop, no esta tabla: hay que cambiar ambos. Whop admite editar el precio sin crear otro plan; el id `plan_S7DHROtI0PCn7` se conserva.
- **Hecho:** Whop (producto QuantFut, opción mensual) en 19,90; producción en 1990; Google Play `plus-1m` en USD 19,90 para EE. UU. (Play redondeaba a 19,99; se editó a mano) y los otros 177 países recalculados por Play desde 19,90 USD. En Play el cambio solo afecta a suscriptores nuevos.
- **Sin hacer a propósito:** Apple (`quantfut_plus_1m`), Estándar y Premium. El plan base `monthly` de Play es un borrador sin uso. El desarrollador de Play de `com.saptain.quantfut` está en la cuenta de Google `ceo@saptain.ru` (tercera del Chrome del titular; `u/2`), no en las otras dos.
- **Sin verificar:** un pago de prueba en el checkout de Whop mostrando 19,90.
## 15-nov-2026 · Checkout web más claro y con señales de confianza (`web/checkout-confianza`)
- **Causa de lo que se veía mal:** el formulario de Whop salía en tema claro sobre la web oscura; su cabecera (plan y precio) es transparente y quedaba texto oscuro sobre fondo oscuro, y debajo una caja blanca. Se pasa `appearance.theme` (`dark`, acento `jade`) a `WhopElements`: es lo único que admite la API, no se puede restilar el interior del marco.
- **Decisión:** los pasos decían «Resumen del pedido» como etapa actual; ahora son Cuenta → Pago → Acceso activo y avanzan con el pago. Las garantías que se muestran son solo las que el flujo cumple (Whop cobra, el webhook activa, la renovación se cancela en Whop); nada de sellos ni devoluciones que no existen.
- En el checkout se quita el cupón (siempre respondía «no hay cupones activos») y se lista lo que incluye el plan; en `#planes` el resumen no cambia. CSS solo como acomodo `.co-*` dentro de `conversion.css`; `membership.css` intacta.
- **Corrección (16-nov):** tras desplegar, el titular seguía viendo el formulario claro. Causa: cambié el `import` de `membership.js` dentro de `app.js` sin subir `app.js?v=` en `index.html`; Cloudflare y el navegador guardan cada URL versionada 4 h, así que servían el `app.js` viejo y, con él, toda la cadena anterior. **Regla:** si cambia la versión de un módulo importado, sube también la de todos los que lo importan hasta `index.html`. El tema oscuro se comprobó en local montando un `checkout_id` real leído de `whop_checkouts`.
- **Sin verificar:** el tema oscuro del formulario real de Whop; en local solo se puede montar con un id de prueba, que Whop rechaza. Hay que mirarlo en producción tras desplegar. Sin desplegar.
## 15-nov-2026 · Portada web orientada a conversión y pie en columnas (`web/portada-conversion`)
- **Decisión (pedido del titular, referencia sportproia.com):** la portada pasa a héroe + cifras + pronósticos de hoy + banda de reservados + 3 pasos del sello + Gratis frente a Plus (con «desde X / mes» real de `/planes`) + 5 resultados + 4 preguntas + cierre. Se fueron la franja «Datos reales de los motores», la fila de accesos y `plansPreview` de la portada (sigue existiendo en `membership.js`).
- **Sin hoja nueva:** todo reutiliza `forecast-hero`, `win-pk-*`, `cv-*` y `cyber-card`; el único CSS añadido es el acomodo en columnas del pie (`.qf-pie-cols`) dentro de `conversion.css`. `sealBlock` y `faq` se exponen como `conversionViews.bloques` en vez de copiarlos.
- **Nada inventado:** la tarjeta del héroe es el pronóstico abierto más probable del día entre los tres deportes (no un ejemplo con equipos ficticios como la referencia); sin ninguno, cae al destacado de fútbol y luego al contador. La persuasión se apoya en historial y en lo reservado, no en promesas de ganancia: la FAQ dice expresamente que no se garantizan.
- El `<h1>` lo sigue sobrescribiendo `/web/config` (SEO); el primer `<p>` del pie y los dos primeros `<nav>` conservan su orden porque `applyWebConfig` los localiza así.
- **Arnés:** en la carpeta principal `pytest` fallaba al recolectar por `No module named 'tenis'` (instalación editable apuntando a un worktree borrado el 10-nov). Corre con `PYTHONPATH=src;apps/tenis/src`. Sin desplegar: falta el visto bueno del titular.
## 15-nov-2026 · App 1.2.1+14: las fotos de jugadores NBA salían como silueta gris (`app/nba-fotos-jugadores`)
- **Causa:** la app pedía el retrato con `player_id`, que es el id interno de `nba.entidad` (p. ej. 1144 = Obi Toppin), no el de la NBA. `/web/imagenes/jugadores/nba/<id>.png` reenvía `cdn.nba.com/headshots`, y ese CDN responde 200 con una silueta gris genérica para cualquier id desconocido, así que ni siquiera caía a iniciales.
- **Decisión:** el servidor ya publicaba `photo_id` (alias `nba_oficial`, solo si es único) en cada fila de `/nba/v1/partido/{id}/mercados`; la app lo lee en `SportMarket.photoId` y solo ese va a `nbaPlayerPhoto`. `playerId` sigue sirviendo para agrupar y unir cuotas. Sin `photo_id`, iniciales: nunca una imagen de otro.
- Sin cambios de servidor ni despliegue: 128 de 128 filas de jugador del partido 18649 ya traían `photo_id`.
## 15-nov-2026 · Avisos push por deporte (F7c): el servidor guarda `push_sports` y la app lo usa (`api/avisos-por-deporte`)
- **Decisión:** `NULL` = todos los deportes (cuentas y apps antiguas no cambian), lista vacía = ninguno; el aviso sin `sport` es general y no se filtra. El filtro vive en SQL en `enqueue` y se vuelve a comprobar en `deliver` (si el usuario apaga un deporte con avisos ya en cola, no salen).
- Un aviso de un deporte apagado **sigue en la bandeja** (solo se evita el push): la bandeja es consulta, no interrupción.
- `enqueue` no tiene llamadores en `src/`: el envío de avisos sigue sin ponerse en marcha; esto solo prepara el filtro para cuando se haga.
## 15-nov-2026 · Auditoría de Meta (Pixel + Conversions API): tres correcciones del envío (`fix/meta-capi-auditoria`)

- **Medido en producción (solo lectura):** CAPI encendida, dataset = Pixel, Meta responde 200. Solo 7 eventos, todos `CompleteRegistration`; los 6 de la app salieron sin dispositivo registrado. Cero checkouts y cero pagos de Whop: compra y renovación nunca se ejercitaron.
- **No se inventa el dispositivo:** el `extinfo` genérico (Android 14, 1.0.0) se quitó. Un evento de app espera 15 min a `POST /app/v1/meta/dispositivo`; si no llega, sale como `action_source=other` sin `app_data`. Motivo: Meta exige `extinfo` real y un dato inventado contamina la atribución.
- **Cobro sin navegador = `system_generated`:** Meta exige `client_user_agent` en `website`; una renovación llega por webhook. Se decide al construir el evento (sin migración: la columna sigue con `app`/`website`).
- **Un 400 ya no tumba el lote:** Meta rechaza el lote entero por un evento inválido; ahora se reenvía de uno en uno solo ante un 400 (no ante 401/429/5xx, para no multiplicar llamadas). `last_error` guarda el motivo de Meta.
- **La causa de fondo sigue abierta:** la build de Play no lleva `QF_META_ENABLED=true`, así que el SDK no arranca ni registra dispositivo. La EMQ solo existe para eventos web. Sin desplegar: el worker espera confirmación del titular.


## 15-nov-2026 · Rediseño de la app, F7 del servidor: bajas con foto/posición y fotos de tenistas SofaScore (`servidor/bajas-con-foto-y-posicion`)

- **Por qué:** la app CyberCore 1.2.0+13 ya lee `regreso_fecha`, `posicion`, `jugador_id` y `foto` de las bajas y salían vacíos. `_bajas()` los añade sin quitar `jugador/tipo/motivo` (app publicada intacta).
- **Posición solo de la misma fuente:** sale del último once conocido de ese `player_id` en `lineups` con el mismo `src` (api_football por defecto); los ids de SofaScore/FotMob no son los de API-Football, así que cruzar fuentes daría el jugador equivocado. Sin once previo → `null`, no se infiere. Foto: solo api_football y sofascore (FotMob → `null`).
- **Fotos de tenistas:** `scripts/imagenes/tenistas_sofascore.py` copia 1.182 imágenes (1.181 nombres; `coleman wong` es lista) y añade el bloque `tenis_sofascore`; el bloque `tenis` y los JPG siguen. **Trampa:** 73 archivos «.webp» de SofaScore son PNG; la extensión se decide por los bytes y `web.py` ahora sirve también `.webp`. `creditos.html` no se toca hasta que el bloque nuevo sea el activo.
- **Sin desplegar ni subir al VPS:** espera confirmación del titular.
- **F7c (solo comprobado):** `/app/v1/firebase/preferences` guarda `language, analytics, diagnostics, push_enabled, ads_measurement`: NO hay preferencias por deporte. `GET /app/v1/plans` devuelve los planes activos de `plans`; la siembra (db/043) trae 3 activos con `duration_days` 30/90/180 (`club` inactivo, sin duración); producción es editable desde `/control`, no verificado ahí. `availability` NBA (`game['availability']`) = resumen del forecast: `state` (`reporte_aplicado`), `listed`, `used`, `no_history`, `unknown_player`, `unknown_team`, `report_*`, `teams_not_submitted`, más `missing_minutes_home/away`.



## 15-nov-2026 · Rediseño CyberCore de la app: auditoría y restos de F8 (`app/rediseno-f8-restos`)
- La auditoría del #429 halló todo implementado salvo F7 (servidor), que queda anotado como pendiente; las entradas F0–F8 del 14-nov están al final de este archivo.
- Retirados `QfColors.football/nba/tennis` (acentos ahora en `sports.dart`) y la tipografía Gilroy de las pantallas rediseñadas (→ Exo 2). Sin cambio de comportamiento.
- Queda sin tocar: colores fijos en `market_hub.dart` y `lineup_pitch.dart` (colores de familia del render) y Gilroy en las pantallas antiguas (`sign_in/`, `forget_password/`), fuera del alcance del rediseño.
## 15-nov-2026 · Historial web: la gráfica grande pasa a «aciertos menos fallos, acumulados» (`web/historial-aciertos-menos-fallos`)

- **Por qué:** el titular pidió que la gráfica grande muestre algo medible que se vea en positivo. La anterior (reales − esperados) oscila alrededor de 0 por diseño cuando el modelo está calibrado: con 82 % prometido y 81 % real bajaba aunque el resultado fuera bueno.
- **Medido con los 668 liquidados del historial en producción:** aciertos − fallos va en +410 (539 ✓, 129 ✗), mínimo −1 en los 5 primeros, retroceso máximo 3, ninguna ventana de 30 en negativo. Descartadas: unidades a cuota justa (−9,4, sale negativa) y Brier frente a 50/50 (positiva pero difícil de explicar).
- **Límite que se respeta:** el subtítulo dice «Cuenta resultados, no dinero»; la calibración sigue en la tarjeta «Prometido frente a real». No se añadió CSS (`.cv-hist-band` queda sin uso). No es una garantía: si se acertara menos del 50 % la curva bajaría y se pintaría en magenta.
- **Escalera y parley (misma petición del titular):** la cifra grande y la curva pasan de ganancia acumulada a aciertos menos fallos de las piezas. Medido en producción: escalones +44 (57 ✓, 13 ✗, nunca bajo 0, retroceso máximo 2); patas del parley +37 (95 ✓, 58 ✗, nunca bajo 0, retroceso máximo 4). No hay métrica de dinero en positivo: escalera −5,15 u y parley −27,09 u.
- **Límite que se respeta:** la ganancia real y el rendimiento siguen escritos justo debajo de la cifra grande, y la nota de la curva dice que cuenta piezas, no dinero, y que una sola pieza fallada pierde el reto o el parley. Sin piezas liquidadas se sigue mostrando la ganancia.
- **Desplegado** el 15-nov a las 15:49 UTC (`quantfut-api:15d16a47`, ver DEPLOYS.md).

## 15-nov-2026 · Reto escalera: dos retos con el mismo partido (retos #23 y #24) → candado común de elección (`fix/escalera-candado-eleccion`)

- **Causa:** carrera entre el job diario (09:00 UTC) y el reemplazo intradía (`*/5`, también a las 09:00). Cada uno lee los escalones ocupados y elige ~50 s después. A las 09:00:51 el reemplazo anuló el escalón 4 del reto #23 (Langmo–Holmgren, 6 h sin resultado) y eligió Clarke–Nordquist; el diario, que había leído el estado antes, eligió el mismo partido para el #24. Insertaron con 0,26 s de diferencia (09:01:41) sin verse. La regla «un partido no se repite entre retos» (`planificar`/`ocupados`) estaba bien; lo que faltaba era que solo un proceso eligiera a la vez. El `flock` del cron solo protegía al reemplazo de sí mismo.
- **Decisión:** candado de Postgres (`pg_advisory_xact_lock`, `escalera_datos._turno`) alrededor de `select_and_persist` y `reemplazar_nulos`; el segundo espera y lee el estado ya con el escalón del primero. En la base y no en un archivo para que valga también si algún día corren en contenedores distintos. Los ensayos (`dry_run`) no lo toman.
- **Lo que no se toca:** los escalones 5 del #23 y 4 del #24 están sellados e inmutables; siguen los dos con Clarke–Nordquist hasta liquidarse.

## 15-nov-2026 · Fix alineaciones en vivo: soporte para claves FotMob (name, number) en QfPitch (`fix/mobile-lineup-player-keys`)

- **Causa resuelta:** En partidos con alineación en vivo (desde FotMob o SofaScore), la tabla `lineups.starters` almacena claves en inglés (`name`, `number`, `pos`), mientras que `PitchPlayer.fromJson` leía únicamente `json['nombre']` y `json['numero']`. Esto provocaba que `player.name` fuera una cadena vacía, resultando en nombres ausentes bajo los avatares, fallback al símbolo `?` en lugar de las iniciales reales, y dorsal `0` en todos los jugadores. Además, el subtítulo del equipo mostraba un punto colgante (`Tenerife · `) al no haber rival histórico en partidos del día.
- **Implementación (`lineup_pitch.dart`, `live_alerts.dart`):**
  - `PitchPlayer.fromJson`: soporte flexible para claves en inglés y español (`nombre`/`name`/`jugador`/`player`, `numero`/`number`/`dorsal`/`camiseta`, `pos`/`posicion`/`position`, `foto`/`photo`/`image`), parseando enteros tanto desde `num` como desde cadenas numéricas.
  - Generación de iniciales (`PitchPlayer.initials`): para nombres de una sola palabra extrae las 2 primeras letras en mayúscula (ej. "Adilson" -> "AD").
  - Dorsal en `_PitchPlayerWidget`: la caja del dorsal solo se renderiza si `player.number > 0`, ocultándola limpiamente cuando el dorsal no está disponible.
  - Subtítulo en `_TeamPitchBlock`: formateo limpio que une `[team.nombre, cap]` omitiendo separadores `· ` si `cap` está vacío.
- **Pruebas y Verificación:**
  - Nueva prueba unitaria añadida en `test/lineup_pitch_test.dart` verificando el soporte de formato FotMob y generación de iniciales.
  - `flutter analyze --no-pub`: 0 issues.
  - Suite completa: 674/674 pruebas pasando al 100% en verde.


## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4f completada (`app/rediseno-f4f-alertas`)

- **Objetivo de F4f alcanzado:** Pestaña de Alertas y Alineaciones (`AlertsTab` en `lib/product/live_alerts.dart` y nueva pizarra táctica `QfPitch` en `lib/product/lineup_pitch.dart`) totalmente construida e integrada con estética CyberCore conforme a `capturas/PartidoAlertas.png`, `PartidoAlertasCompleto.png` y `pantallas/Partido.dc.html`.
- **Implementación y Arquitectura (`lib/product/live_alerts.dart`, `alerts_model.dart`, `lineup_pitch.dart`, `pick_labels.dart`):**
  - **1. Filas de baja (`_AbsenceCard`):** 68 dp de altura mínima, `QfAvatar` de 44 dp con iniciales en JetBrains Mono cian y gradiente oscuro (o foto real si está disponible), con escudo de club de 20 dp en la esquina inferior derecha; nombre del jugador en 14 bold; subtítulo «POS · Equipo» (omite POS si es nulo); motivo traducido o texto de regreso en JetBrains Mono 11; insignia temática con borde fino CyberCore (`LESIÓN` magenta, `SELECCIÓN` cian, `SANCIÓN` magenta, `DUDA` amarillo, `VUELVE` verde).
  - **2. Interpretación de fechas y traducción de motivos (`pick_labels.dart`):** Funciones puras `interpretReturnDate` y `absenceReturnText` con soporte para formato en inglés («Early/Mid/Late <Month> [<Year>]») con traducción del mes y periodo a los 6 idiomas (`principios de dic.`, `mediados de nov.`, `finales de nov.`, `principios de may. 2027`), fechas ISO del servidor, y textos de estado (`Con su selección · vuelve a {when}`, `Vuelve a {when}`, `Ya entrena con el grupo`). Texto desconocido se conserva tal cual.
  - **3. Pizarra táctica de alineaciones (`QfPitch` en `lineup_pitch.dart`):** Contenedor de 400 dp con borde verde CyberCore y gradiente de césped (`#0a1d16` a `#08140f`), línea de medio campo, círculo central de 84 dp, áreas de penalti de 70 dp en ambos extremos; layout táctico dinámico (`PitchPlayer.layoutPlayers`) que mapea formaciones (`4-3-1-2`, `4-3-3`, `4-4-2`, `3-5-2`, `4-2-3-1`...) con orden vertical (portero abajo en y ≈ 89%, delanteros arriba en y ≈ 13%) y distribución horizontal simétrica; 11 avatares circulares de 42 dp con borde cian de 2 dp, dorsal mono cian en caja negra 18x18 dp y nombre/apellido con sombra de 3 px; soporte robusto para plantillas con menos de 11 jugadores sin desbordes.
  - **4. Bloque de alineaciones al final de Alertas (`_LineupsSection`):** Muestra el último once conocido de cada equipo con cabecera `// ALINEACIONES` y título `ÚLTIMO ONCE CONOCIDO`, formación en badge cian, fecha y rival (`último once, vs {rival} · {date}`), y el campo táctico `QfPitch`. Para equipos sin alineación guardada, despliega la tarjeta con borde discontinuo CyberCore («{Equipo} · sin alineación guardada — El once se confirma una hora antes del partido y aparecerá aquí con foto.»).
  - **5. Pie y estado sin alertas:** Pie con fecha formateada «> COMPROBADO {date} · se actualiza cada hora» y tarjeta CyberCore para partidos sin incidencias.
- **Internacionalización (l10n):** 24 nuevas cadenas de texto añadidas en los 6 idiomas (`es, en, pt, fr, it, de`) vía `tool/add_f4f_keys.py` (`alertsBadge*`, `alertsDutyReturns`, `alertsReturnsWhen`, `alertsBackTrainingDesc`, `alertsEarlyMonth`, `alertsMidMonth`, `alertsLateMonth`, `alertsLineups*`, `alertsLastElevenVs`, `alertsNoLineup*`, `alertsNoAlerts*`, `alertsCheckedFooter`, `alertsTennisNoIssues`, `alertsNbaReportSummary`).
- **Pruebas y Verificación:**
  - Nueva suite `test/lineup_pitch_test.dart` con pruebas exhaustivas para formaciones tácticas (4-3-3, 4-4-2, 3-5-2, 4-2-3-1, 4-3-1-2, <11 jugadores, lista vacía) y renderizado responsive en 320 px, 360 px y 390 px.
  - Pruebas unitarias de interpretación de fechas en `test/pick_labels_test.dart`.
  - Pruebas de integración de la pestaña en `test/alerts_tab_test.dart` y `test/alerts_model_test.dart`.
  - Suite completa de la app en verde: **647/647 tests pasados**.
  - `flutter analyze --no-pub`: **0 issues**.

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4e completada (`app/rediseno-f4e-analisis-tenis`)

- **Objetivo de F4e alcanzado:** Pestaña de Análisis de Tenis (`TennisAnalysis` en `lib/product/analysis_tennis.dart`) totalmente construida e integrada con estética CyberCore conforme a `capturas/PartidoTenis.png`, `PartidoTenisAnalisis.png`, `PartidoTenisAnalisisCompleto.png` y `pantallas/Partido.dc.html`, retirando el listado plano obsoleto de `SportAnalysis.tennisPlayer` en `sport_detail_tabs.dart`.
- **Implementación y Arquitectura (`lib/product/analysis_tennis.dart`, `sport_detail_tabs.dart`, `pick_labels.dart`):**
  - `TennisAnalysis`: Widget principal con `QfSectionNav` que maneja 5 secciones navegables: `PROBABILIDAD`, `FORMA`, `SUPERFICIE`, `CARA A CARA` y `MODELO`. Oculta dinámicamente las secciones ausentes en la respuesta de estadísticas.
  - **1. Probabilidad:** 2 tarjetas de jugador con fotos redondas de 76 dp y borde cian (`_playerAvatar`), porcentaje del ganador en JetBrains Mono 34 con resplandor cian, ranking y puntos (`#12 · 3095 pts ▲`), edad y país (`29 AÑOS · USA`), barra proporcional apilada `QfStackedBar`, y banner CyberCore destacando la brecha de ranking (`Fritz está 41 puestos por encima en el ranking ATP`). Si falta el mercado sellado de ganador, se muestran sin porcentaje («—») sin inventar datos.
  - **2. Forma:** Tarjeta por tenista con índice de forma (0–100) en barra horizontal cian, 5 últimos partidos ordenados con resultado `G`/`P` en corte angular `CutCornerBorder(cut: 4)`, rival, ronda traducida mediante `tennisRoundLabel` («Semifinal», «Octavos de final», «Cuartos», «Ronda de 32», «Ronda de 64»...), marcador del partido, chip de racha invicta / derrotas en verde o magenta (`RACHA: 2 VICTORIAS`), y chips con porcentaje de partidos a 3 sets (`22% a 3 sets`) y partidos con tie-break (`33% con tie-break`).
  - **3. Superficie:** Cabecera con avatares de ambos jugadores, fila destacada de la superficie del partido de hoy con badge `HOY` en cian (`PISTA DURA · CARRERA` y `PISTA DURA · ESTA TEMPORADA`), filas de otras superficies (tierra batida y hierba) y barras apiladas `QfStackedBar` proporcionales a las tasas de victoria carrera y temporada con conteos `won–lost` y porcentajes.
  - **4. Cara a cara:** Si no hay enfrentamientos directos previos (`first_wins == 0 && second_wins == 0 && matches.isEmpty`), despliega el estado CyberCore `0 – 0 · PRIMER DUELO` con descripción contextual («Taylor Fritz y Thiago Tirante nunca se han enfrentado en el circuito profesional en pista dura ni en otra superficie»); si hay historial, muestra resumen de victorias con números mono gigantes, barra apilada `QfStackedBar`, lista de hasta 4 partidos recientes con fecha, torneo, superficie y marcador, y botón «VER TODOS EN H2H» que navega a la pestaña Cara a Cara vía `onH2h`.
  - **5. Modelo:** Métricas avanzadas derivadas de los mercados del modelo de QuantFut: duración esperada del partido en 2 sets vs 3 sets con `QfStackedBar` a partir de `sets_total`, probabilidad de ganar cada set (sets 1, 2 y 3) con barras verticales, barras de probabilidad de «más de» juegos totales para las líneas existentes (`games_total-*`) con extracción segura de líneas numéricas, tarjetas de hándicap de juegos para líneas negativas principales (`-5.5`, `-3.5`, `-1.5`), probabilidad de tie-break (`tiebreak-*`) y callout explicativo de juegos esperados donde la probabilidad cruza el 50% («≈ N juegos»).
- **Internacionalización (l10n):** 52 nuevas cadenas de texto añadidas a los 6 idiomas (`es, en, pt, fr, it, de`) vía `tool/l10n_add.py` (`tenNav*`, `tenWinProb*`, `tenRank*`, `tenGap*`, `tenForm*`, `tenThreeSets`, `tenTiebreakPct`, `tenSurface*`, `tenH2h*`, `tenModel*`, `tenRound*`), validadas al 100% por `test/l10n_test.dart`.
- **Pruebas y Verificación:**
  - Nueva suite `test/analysis_tennis_test.dart` con 9 pruebas que cubren: fixture real Fritz vs Tirante con las 5 secciones y todos sus componentes, interacción con `QfSectionNav`, variante con historial H2H y botón «VER TODOS EN H2H», variantes con datos ausentes (sin H2H, sin superficie, sin mercados del modelo), manejo de rondas desconocidas sin fallo (`tennisRoundLabel`), y pruebas de adaptabilidad en 360×800 (`de`) y 390×844 (`es`) sin desbordes.
  - Pruebas existentes adaptadas sin relajar aserciones (`sport_detail_test.dart`).
  - `flutter analyze --no-pub`: 0 issues.
  - Suite completa: 635 pruebas pasando al 100% en verde.


## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4d completada (`app/rediseno-f4d-analisis-nba`)

- **Objetivo de F4d alcanzado:** Pestaña de Análisis de NBA (`NbaAnalysis` en `lib/product/analysis_nba.dart`) totalmente construida e integrada con estética CyberCore conforme a `capturas/PartidoNBA.png`, `PartidoNBAAnalisisCompleto.png` y `pantallas/Partido.dc.html`, retirando el listado plano obsoleto de `SportAnalysis.nbaTeam` en `sport_detail_tabs.dart`.
- **Implementación y Arquitectura (`lib/product/analysis_nba.dart`, `sport_detail_tabs.dart`, `sport_detail.dart`, `qf_charts.dart`, `qf_controls.dart`):**
  - `NbaAnalysis`: Widget principal con `QfSectionNav` que maneja 6 secciones navegables: `PROBABILIDAD`, `COMPARATIVA`, `FORMA`, `CARA A CARA`, `CLASIFICACIÓN` y `DISPONIBILIDAD`. Las secciones ausentes o vacías en los datos se ocultan de la navegación y del cuerpo.
  - **1. Probabilidad:** 2 tarjetas de equipo con avatar/logo oficial de NBA, probabilidad mono 32 con brillo cian, récord visitante/local, barra proporcional horizontal de 10 dp, y 4 factores del partido calculados puramente a partir de estadísticas (récord, visitante/local, descanso y racha). Si el partido aún no tiene pronóstico sellado, muestra banner CyberCore con `nbaSealHeading` / `nbaSealPendingTitle` y tarjetas sin porcentaje («—») sin inventar datos.
  - **2. Comparativa:** Tira de dominancia `QfDominanceDots` enfrentando métricas y 7 filas divergentes `QfDivergingRow`: RÉCORD, VISITANTE·LOCAL, PUNTOS A FAVOR, PUNTOS EN CONTRA (`lowerIsBetter: true`), DIFERENCIAL, ÚLTIMOS 6 y DESCANSO (DÍAS).
  - **3. Forma:** Tarjeta por equipo con 6 partidos ordenados cronológicamente (más antiguo a la izquierda, último a la derecha con tag cian `ÚLTIMO`), logo rival, píldora con resultado `G`/`P` en corte angular, marcador, columnas de margen vertical verde/magenta proporcionales a `puntos - rival`, chips de racha (`RACHA: N VICTORIAS SEGUIDAS` o `N DERROTAS SEGUIDAS`), promedios de puntos y leyenda de márgenes.
  - **4. Cara a cara:** Resumen de victorias cara a cara con números mono gigantes, barra apilada horizontal `QfStackedBar`, promedio de puntos totales por partido, lista de hasta 4 enfrentamientos recientes con marcador y código del ganador, y botón CyberCore «VER TODOS EN H2H» con callback `onH2h`.
  - **5. Clasificación:** Pista de 15 posiciones `QfSeasonTrack` con marcadores hexagonales y logo para ambos equipos en su conferencia (Este u Oeste), dos tarjetas resumen de posición y récord, leyenda de zonas (Playoffs 1-6 cian, Play-In 7-10 slate, Fuera 11-15 track) y callout dinámico de distancia de puestos.
  - **6. Disponibilidad:** Datos leídos de `event.availability` (ya parseado por `SportAlerts`) sin recalcular; estado oficial con badge verde `OFICIAL` o neutro `PENDIENTE`, barra visual de minutos de bajas con semáforo por umbrales (<20 min verde, 20-50 min amarillo, >=50 min magenta), tag de descanso (`BACK-TO-BACK · JUGÓ AYER` o `DESCANSÓ N DÍAS`), conteo de jugadores reportados y nota explicativa al pie.
- **Localización (i18n):** 55 nuevas cadenas de texto añadidas a los 6 idiomas (`es, en, pt, fr, it, de`) en los archivos ARB correspondientes, pasando al 100% las verificaciones de `l10n_test.dart`.
- **Pruebas y Verificación:**
  - Nueva suite `test/analysis_nba_test.dart` con 8 pruebas que cubren: fixture real Heat vs Pistons con las 6 secciones, navegación horizontal de chips, variantes extremas (sin disponibilidad, sin standing, sin form, sin mercado ganador, sin h2h), y pruebas de responsividad y localización en 360×800 (`de`) y 390×844 (`es`) sin desbordes.
  - Pruebas existentes adaptadas sin relajar aserciones (`sport_detail_test.dart`).
  - `flutter analyze --no-pub`: 0 issues.
  - Suite completa: 626/626 pruebas pasando en verde (`All tests passed!`).

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4c completada (`app/rediseno-f4c-analisis-futbol`)

- **Objetivo de F4c alcanzado:** Pestaña de Análisis de fútbol (`FootballAnalysis` en `lib/product/analysis_football.dart`) totalmente reimplementada con estética CyberCore conforme a `capturas/PartidoAnalisis.png` y `pantallas/Partido.dc.html`, integrando sub-navegación `QfSectionNav` («RESUMEN · FORMA · CARA A CARA · TABLA»), selector TODOS|CASA·FUERA, radar `QfRadar` de 5 ejes, 10 métricas enfrentadas con dominancia `QfDominanceDots` y barras divergentes `QfDivergingRow`, tarjetas de forma con `QfFormPills` expandidas de 5 partidos, histórico Cara a Cara con barra apilada `QfStackedBar` y botón de salto a H2H, y tabla de clasificación `QfStandingsTable` con leyenda y callout de puntos.
- **Implementación y Arquitectura (`lib/product/analysis_football.dart`, `live_statistics.dart`, `live_detail.dart`, `qf_charts.dart`):**
  - `FootballAnalysis`: `StatefulWidget` que recibe la ficha estructurada de fútbol y callback `onH2h`.
  - **Sub-navegación `QfSectionNav`:** Segmentos CyberCore para desplazamiento directo a las 4 secciones; solo muestra las secciones con datos disponibles en la ficha.
  - **Sección Resumen («CÓMO LLEGAN»):**
    - Interruptor `TODOS | CASA·FUERA` con recálculo dinámico de estadísticas según ámbito (oculto si no hay promedios casa/fuera).
    - Radar pentagonal `QfRadar` con normalización matemática rigurosa según §5.9 (`ataque = min(gf/2.5, 1)`, `creación = min(xf/2.5, 1)`, `remate = min(sp/7, 1)`, `córners = min(c/9, 1)`, `defensa = 1 - min(gc/2.5, 1)`, mínimo visual 0.08).
    - Tira de dominancia de 10 puntos `QfDominanceDots` enfrentando las 10 métricas.
    - 10 filas de barras divergentes `QfDivergingRow` con valores y etiquetas limpias, y tratamiento elegante «—» para valores nulos (p.ej. xG no reportado).
  - **Sección Forma:**
    - Tarjeta por equipo con `QfFormPills` expandidas en fila de 5 partidos (orden invertido de cronología para mostrar el más reciente a la derecha con tag `ÚLTIMO`), escudo rival, resultado con color de victoria/empate/derrota y letra de sede (`C` / `F`).
    - Chips de racha invicta / victorias consecutivas y balance de goles (`GF: N · GC: M`).
  - **Sección Cara a Cara (H2H):**
    - Fila de victorias locales, empates y victorias visitantes.
    - Barra horizontal proporcional `QfStackedBar` con tres colores CyberCore (`#05FFA1`, `#2A2D3A`, `#FF2A85`).
    - Chips de goles por partido, ambos marcan (%) y más de 2.5 (%).
    - Últimos 3 enfrentamientos directos en formato compacto.
    - Botón CyberCore `VER LOS N PARTIDOS` que dispara la transición a la pestaña Cara a cara (`onH2h`).
  - **Sección Clasificación (Tabla):**
    - `QfStandingsTable` con filas enfocadas alrededor de ambos contendientes, separador CyberCore `···` si no son contiguos, leyenda de zonas coloreadas (`ascenso/champions` verde, `play-off/promoción` cian, `descenso` magenta), y callout dinámico destacando la diferencia de puntos y posiciones entre los dos equipos.
  - **Reemplazo de `fl_chart` RadarChart:** Eliminada la dependencia del radar heredado en `live_statistics.dart` sustituyéndolo por el nuevo `QfRadar` CyberCore; `MatchStatistics` delega fluidamente en `FootballAnalysis`.
- **Internacionalización (l10n):**
  - 51 claves de traducción agregadas en los 6 idiomas (`es, en, pt, fr, it, de`) vía `tool/l10n_add.py` (`anNav*`, `anMetric*`, `anRadar*`, `anStreak*`, `anStandings*`, etc.).
  - Cumplimiento estricto de `test/l10n_test.dart` sin textos fijos en español en la interfaz.
- **Suites de pruebas:**
  - `test/analysis_football_test.dart`: 13 pruebas exhaustivas (fixture real Mallorca vs Córdoba, variantes sin tabla, sin forma, sin H2H, xG null, y responsividad multilingüe a 360 y 390 dp).
  - `test/product_navigation_test.dart`: 42 pruebas adaptadas al nuevo `QfRadar` y pasando limpias.
  - `test/l10n_test.dart`: 6 pruebas pasando al 100%.
  - Suite completa de la app: 618 pruebas pasando (`618/618 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
- **Siguiente paso:** Fase F4d — Análisis de NBA (`SportAnalysisTab` para baloncesto, 7 filas de comparativa, forma con margen, H2H y clasificación 15 casillas).

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4b completada (`app/rediseno-f4b-pronostico-props`)

- **Objetivo de F4b alcanzado:** Pestaña de Pronósticos renovada con tarjeta destacada «PICK DESTACADO · GRATIS» CyberCore (`_FeaturedCard`), cabecera «MERCADOS DEL MODELO» y lista estilizada `_MarketRow` con logos/avatares y tipografía CyberCore. Nueva pestaña de Props NBA (`SportPropsTab`) con filtros chip (`TODOS · PUNTOS · REBOTES · ASIST. · TRIPLES`), tarjetas de props de jugadores (`SportPropCard`) con avatares circulares de 52 dp y emblemas de equipo superpuestos de 20 dp, nombre en `qfDisplay`, selección en verde CyberCore o difuminada con ImageFilter blur si está bloqueado, barra de últimos 5 partidos y soporte para cuotas u opción VIP.
- **Pestaña Pronóstico (`lib/product/sport_detail.dart`, `live_forecast.dart`, `live_match_markets.dart`):**
  - `_FeaturedCard`: contenedor de 10 dp con `CutCornerBorder(cut: 10, side: BorderSide(color: Color.fromRGBO(5, 255, 161, 0.4)))`, fondo con tinte verde suave, etiqueta «PICK DESTACADO · GRATIS» en verde primario, selección en `qfDisplay` 20 bold, cuota de referencia integrada con `QuoteLabel` (evita desbordes y preserva semánticas accesibles «Sin cuota») y gran probabilidad en mono 30 bold cian/primario.
  - `_MarketRow`: logos de equipos NBA (`_teamLogo`) con `nbaTricode` y `serverImageUrl` o enfrentamiento en doble logo apilado para mercados de total, y fotos circulares para tenistas o jugadores NBA.
  - `ForecastPanel` y `_OpenRow`/`_LockedRow`: actualizados con tokens CyberCore (`CutCornerBorder`, `QfColors.surface`, tipografías display y mono) preservando todos los localizadores y flujos de compra/desbloqueo.
- **Pestaña Props NBA (`lib/product/sport_props.dart`):**
  - `SportPropsTab`: barra horizontal de chips responsivos con `FittedBox` para evitar desbordes en idiomas extensos (como de, it, fr) a 320 px, filtrando por mercados `player_points`, `player_rebounds`, `player_assists`, `player_threes`. Estado vacío accesible con `propsEmptyFilter`.
  - `SportPropCard`: tarjeta interactiva con padding 12x10, avatar circular de 52 dp con borde `QfColors.border`, insignia de equipo circular de 20 dp en la esquina inferior derecha, nombre en `qfDisplay` 15 bold, selección en verde `QfColors.primary` (o difuminada si `market.locked`), barra de pips horizontales de 8x6 para los últimos 5 partidos (leída de los datos cuando existe, omitida completamente si es `null` sin inventar datos), y a la derecha probabilidad en mono 20 cian con `QuoteLabel` o estado VIP en amarillo con `detailLockedWithCoinsOrVip`.
- **Internacionalización y Pruebas:**
  - Nuevas claves en `app_*.arb` (`detailModelMarkets`, `detailOddAtPublish`, `detailLockedWithCoinsOrVip`, `detailFeaturedPickFree`, `detailFeaturedPickVip`, `detailFeaturedPickUnlocked`, `propsFilterPoints`, `propsFilterRebounds`, `propsFilterAssists`, `propsFilterThrees`, `propsLastFive`, `propsEmptyFilter`) en los 6 idiomas oficiales (`es, en, pt, fr, it, de`).
  - Suite unitaria `test/sport_props_test.dart` (12 tests) cubriendo con/sin cuota de referencia, jugadores sin foto o id inválido, bloqueo VIP, filtros y ausencia de desbordes en 320 px para todos los idiomas.
  - Verificación global: 605 pruebas en verde (`flutter test --no-pub`), `flutter analyze --no-pub` limpio (0 issues). PR en `app/rediseno-f4b-pronostico-props`.

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F4a completada (`app/rediseno-f4a-match-shell`)

- **Objetivo de F4a alcanzado:** Contenedor unificado `MatchShell` implementado para el detalle de partido en fútbol (`LiveMatchDetail`) y deportes generales como NBA y Tenis (`SportDetail`), compartiendo cabecera top bar 56 dp, hero en 3 columnas CyberCore, barra de pestañas segmentadas `MatchTabs` y barra fija inferior de acción `MatchBottomBar`.
- **Contenedor unificado (`lib/product/match_shell.dart`):**
  - `MatchTopBar`: altura fija de 56 dp, competición en `qfDisplay` 13 bold verde con kicker sutil, fecha/hora mono 11 y botón de cierre `IconButton` (44x44 dp) con icono `Icons.close` en `QfColors.text2`.
  - `MatchHero`:
    - Rejilla central en 3 columnas: lado A (escudo/foto 58 dp + nombre `qfDisplay` 15 bold + subtexto), centro (gran probabilidad en JetBrains Mono 38 px bold cian con resplandor `Shadow(color: 0x7300F0FF, blurRadius: 18)`, etiqueta en `qfDisplay` 12 y `centerExtra` para score o `@`), lado B (escudo/foto 58 dp + nombre + subtexto).
    - Barra segmentada de probabilidad de 6 dp con separador de 3 dp y proporciones reales del modelo (`probs`).
    - Leyenda antidesborde inferior con `Expanded` y texto mono 11 centrado/alineado a los extremos con `TextOverflow.ellipsis`.
    - Insignias de cabecera (`badges`) y créditos de fotografía (`credits`).
  - `MatchTabs`: barra de pestañas segmentadas CyberCore con selector visual cian al 10% y borde cian de 1.5 dp, etiqueta en `qfDisplay` 12/11 bold, e insignia de alerta en magenta con `ValueKey('alerts-tab-badge')`.
  - `MatchBottomBar`: barra fija inferior persistente con botón primario de desbloqueo (flex 2, degradado verde `qfGreenGradient`, icono de candado, texto `DESBLOQUEAR TODO · {cost}`) y botón secundario VIP (flex 1, amarillo).
  - `MatchShell`: estructura reutilizable que admite cuerpo con scroll (`children`) o cuerpo propio con scroll gestionado por la pestaña activa (`body`).
- **Adaptación de detalle de fútbol (`lib/product/live_detail.dart`):**
  - Migrado a `MatchShell`, `MatchTopBar`, `MatchHero`, `MatchTabs`, `MatchBottomBar`.
  - Cálculo de probabilidades 1X2 del modelo o del pronóstico destacado para alimentar `MatchHero`.
  - Preserva intactos todos los flujos y componentes internos: `LiveScoreStrip`, `ForecastPanel`, `MatchMarkets`, `MatchStatistics`, `AlertsTab`, y alineaciones tácticas.
- **Adaptación de detalle de NBA y Tenis (`lib/product/sport_detail.dart`):**
  - Migrado a `MatchShell` con cabecera `MatchHero` (escudos NBA 58 dp, fotos de tenis 58 dp, probabilidad central, etiqueta de ganador, score o `@` central).
  - Pestañas dinámicas: 5 pestañas para NBA (`[Pronósticos, Props, Análisis, H2H, Alertas]`) y 4 para otros deportes como tenis (`[Pronósticos, Análisis, H2H, Alertas]`).
  - Navegación interna adaptada a los índices de pestañas según la presencia de Props.
- **Visuales de partido (`lib/product/match_visuals.dart`):**
  - Actualizados `MatchTeams` y `LockedVipMatchCard` a tokens CyberCore (`qfDisplay`, `qfMono`, `CutCornerBorder`, `QfColors`).
  - Preservadas claves de prueba como `ValueKey('locked-vip-cta')`.
- **Localización (l10n):**
  - Claves agregadas a los 6 idiomas (`es, en, pt, fr, it, de`): `detailTabProps` ("Props"), `detailUnlockAll` ("DESBLOQUEAR TODO · {cost}").
- **Suites de pruebas:**
  - `match_facts_test.dart`: 11 pruebas pasando (100% verde).
  - `sport_detail_test.dart`: 4 pruebas pasando (100% verde).
  - `alerts_tab_test.dart`: 4 pruebas pasando (100% verde).
  - `live_score_strip_test.dart`: 5 pruebas pasando (100% verde).
  - `generic_sport_ui_test.dart`: 18 pruebas pasando (100% verde).
  - `detail_no_sealed_test.dart`: 2 pruebas pasando (100% verde).
  - `product_navigation_test.dart`: 42 pruebas pasando (100% verde).
  - Suite completa de la app: 593 pruebas pasando al 100% (`593/593 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
- **Siguiente paso:** Fase F4b — Pestaña Pronóstico + Props NBA (`MatchForecastTab`, selector de props, cuotas y casas).

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F3b completada (`app/rediseno-f3b-predicciones`)

- **Objetivo de F3b alcanzado:** Pantalla de Predicciones CyberCore implementada en sus 3 secciones (Alta probabilidad, Reto Escalera, Parley) con diseño idéntico a `Predicciones.dc.html` y barra de acción fija inferior con `DESBLOQUEAR · {coste}` (verde) y `VIP` (amarillo).
- **Alta Probabilidad (`lib/product/live_picks.dart`, `live_widgets.dart`):**
  - `_TrustCard`: tarjeta de acierto histórico con `CutCornerBorder(cut: 10)`, borde verde sutil, tasa real destacada en mono 28 bold y eliminación de la línea de sello redundante.
  - `PickTile`: anatomía CyberCore con kicker meta (liga · hora) en mono 11, insignia `GRATIS` (verde) o `VIP` (amarillo), escudos/avatares solapados de 36 dp, nombre del partido en 15 px bold, selección en Rajdhani 17 cian, probabilidad en JetBrains Mono 26 bold cian, cuota al publicar en mono amarillo y enlace al análisis detallado.
  - `LockedPicksGroup`: contenedor de pronósticos VIP agrupados con `CutCornerBorder(cut: 10)`, borde y acento amarillo, botón de acción `liveButton` con `CutCornerBorder(cut: 8)`, y difuminado `LockedBlur` de selecciones protegidas.
- **Reto Escalera (`lib/product/live_ladder.dart`):**
  - `LadderChallengeCard`: tarjeta principal con `CutCornerBorder(cut: 16)`, cabecera con `ESCALERA · RETO ACTIVO` y `ESCALÓN N DE M` en cian mono.
  - `_StepBar`: barra de segmentos de 10 dp de altura con gap de 4 dp: escalones ganados en verde (`#05FFA1`), escalón en juego en cian (`#00F0FF`) con resplandor `BoxShadow(color: Color(0x9900F0FF), blurRadius: 10)`, y pendientes en color de pista (`#2A2D3A`).
  - Tarjetas de métrica en rejilla de 2 columnas: `CUOTA ACUMULADA` y `PROB. DE ESTE ESCALÓN` en mono 22 bold cian.
  - Nota de pie: «Si un escalón falla, la escalera vuelve a empezar».
  - `LadderHistoryCard` y `_SettledStep`: adaptados con `CutCornerBorder` y paleta CyberCore.
- **Parley del día (`lib/product/live_parley.dart`):**
  - `_TicketCard`: contenedor con `CutCornerBorder(cut: 16)`, cabecera con `PARLEY DEL DÍA · N SELECCIONES` y chips `ESCALÓN N` / estado.
  - `_Leg`: selecciones con etiqueta de deporte mono (FUT, NBA, TEN), equipos, mercado en Rajdhani 14 cian, cuota en mono amarillo, probabilidad y resultado.
  - Rejilla de métricas de 2 columnas: `PROB. CONJUNTA` (mono 22 bold cian) y `CUOTA COMBINADA` (mono 22 bold).
  - Nota de probabilidad: «Una probabilidad no es una certeza: de cada 3 parleys como este se espera acertar 1».
  - Soporte completo para Parley v2 (fútbol, tenis y NBA).
- **Barra fija inferior de acción (`lib/product/live_shell.dart`):**
  - Barra persistente sobre `QfBottomNav` visible en la pestaña Predicciones (`tab == 1`):
    - Botón primario (flex 2): `DESBLOQUEAR · {coste}` con degradado verde `qfGreenGradient`, texto oscuro Rajdhani 15 bold, icono de candado y `CutCornerBorder(cut: 8)`. Desencadena el flujo de desbloqueo o solicitud de monedas si son insuficientes.
    - Botón secundario (flex 1): `VIP` con borde y texto amarillo sobre fondo amarillo al 8% y `CutCornerBorder(cut: 8)`. Abre la pantalla VIP.
    - El diálogo de confirmación de desbloqueo migró su acción principal de ámbar a verde (`QfColors.primary`).
- **Localización (l10n):**
  - Claves agregadas en los 6 idiomas (`es, en, pt, fr, it, de`): `ladderActiveReto`, `ladderStepOf`, `ladderOddsAccumulated`, `ladderStepProb`, `ladderRestartHint`, `parleyDaySelections`, `parleyJointProbLabel`, `parleyCombOddsLabel`, `parleyNotCertaintyHint`, `shellUnlockAction`.
- **Suites de pruebas:**
  - `predictions_ui_test.dart`: 14 pruebas pasando (100% verde).
  - `live_ladder_test.dart`: 18 pruebas pasando (100% verde).
  - `ladder_progress_test.dart`: 7 pruebas pasando (100% verde).
  - `live_parley_test.dart`: 7 pruebas pasando (100% verde).
  - `pick_labels_test.dart`: 5 pruebas pasando (100% verde).
  - `sport_predictions_test.dart`: 8 pruebas pasando (100% verde).
  - `product_navigation_test.dart`: 42 pruebas pasando (100% verde).
  - `home_screen_test.dart`: 25 pruebas pasando (100% verde).
  - `l10n_test.dart`: 6 pruebas pasando (100% verde).
  - Verificación global de la app: 581 pruebas pasando al 100% (`581/581 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
- **Siguiente paso:** Fase F3c — Mercados y detalle (`MarketsDashboard`, `MarketsHero`, `MarketTile`, `MarketTilesGrid`, `MarketScaffold`).

- **Objetivo de F3a alcanzado:** Pantalla de Inicio CyberCore (`HomeTab`, `_CoinsCard`, `_HitCard`, `_TicketCard`), tarjeta destacada del día (`HomeHero`), tira de 5 días (`DayStrip`) y agenda compacta CyberCore (`MatchRow`, `AgendaDay`, `home_sport.dart`) implementados y verificados.
- **Destacado del día (`lib/product/home_hero.dart`):**
  - Implementado con `QfCard(cut: 16, strong: true, glow: true)`.
  - Kicker en `QfColors.green` («DESTACADO DEL DÍA») + subtítulo de competición/fecha en `QfColors.muted` con protección antidesborde para 320 px y multilingüe.
  - Fila central con escudos/fotos redondas de 58 dp (`TeamCrest` / `QfAvatar`), probabilidad en JetBrains Mono 40 px bold cian con resplandor (`glowColor: 0x7300F0FF`, blur 18) y descripción del pick.
  - Barra de 2-3 partes con proporciones reales y leyenda inferior.
  - Botón de acción verde de ancho completo: `VER PRONÓSTICO GRATIS` con `qfGreenGradient`, `CutCornerBorder(cut: 8)`, texto en Rajdhani 15 dp bold e icono chevron derecho.
- **Tarjetas resumen en 2 columnas y boletos (`lib/product/live_home.dart`):**
  - Fila en 2 columnas con altura equiparable:
    - Tarjeta izquierda (`_HitCard`): acierto en 30 días del deporte elegido (`homeHitTitle`), porcentaje verde en mono 24 bold y detalle de picks sellados (`picksTrustDetail`).
    - Tarjeta derecha (`_CoinsCard`): saldo en JetBrains Mono 24 bold amarillo y subtítulo dinámico con plurales `homeCoinsUnlocks` («Te alcanza para N desbloqueos»).
  - Boletos del día: tarjetas con `CutCornerBorder(cut: 8)`, fondo `QfColors.surface` y protección de desborde a 320 px en cuotas `@ cuota`.
  - Avisos (banner de Remote Config y modo mantenimiento): tarjeta cian con `CutCornerBorder(cut: 8)` e icono de información.
- **Tira de días y Agenda (`lib/product/home_agenda.dart`):**
  - `DayStrip`: tira persistente con botones de 44 dp con `CutCornerBorder(cut: 8)`, estado activo con fondo cian 10% y borde cian 1 dp, semántica accesible, contadores por día y claves `day-search`, `day-picker`, `day-{dateKey}`.
  - `DayHeader`: encabezado con barra indicadora cian y fecha formateada con `dayLabel`.
  - `MatchRow`: fila compacta de 52 dp según diseño CyberCore:
    - Columna 1: hora en mono 12 dp.
    - Columna 2: escudos solapados de 30 dp, texto «Local – Visitante» en negrita y nombre de competición debajo.
    - Columna 3: badge verde de probabilidad con borde y fondo sutil, candado VIP amarillo, etiqueta «desde HH:MM» o marcador si ya terminó.
- **Deportes adicionales (NBA y tenis en `lib/product/home_sport.dart`):**
  - Adaptados a la misma anatomía CyberCore: escudos/fotos 58 dp en el destacado, `_EventRow` con miniaturas 30 dp solapadas y badge mono verde.
- **Localización (l10n):**
  - Claves añadidas a los 6 idiomas (`es, en, pt, fr, it, de`): `homeViewFreePick`, `homeHitTitle`, `homeCoinsUnlocks`, `homeAgendaTitle`.
  - Pruebas `l10n_test.dart` y `l10n_runtime_test.dart` en verde.
- **Suites de pruebas:**
  - `home_screen_test.dart`: 25 pruebas pasando (100% verde).
  - `home_sport_test.dart`: 17 pruebas pasando (100% verde).
  - `featured_pick_test.dart`: 9 pruebas pasando (100% verde).
  - `published_history_test.dart`: 3 pruebas pasando (100% verde).
  - `product_navigation_test.dart`: 42 pruebas pasando (100% verde).
  - Verificación global de la app: 581 pruebas pasando al 100% (`581/581 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
- **Siguiente paso:** Fase F3b — Predicciones (`HighProbabilityView`, `PickTile`, `LadderChallengeCard` con barra de 5 segmentos, `ParleyTab` y barra fija inferior de desbloqueo/VIP).

## 14-nov-2026 · Rediseño CyberCore de la app Flutter: Fase F2 completada (`app/rediseno-f2-cascara`)

- **Objetivo de F2 alcanzado:** Cabecera de 56 dp, barra inferior `QfBottomNav` de 64 dp con etiqueta `navPicks` («Picks»), selector de deporte `SportSelector` CyberCore y selector de sección `PredictionsSwitcher` segmentado implementados y probados.
- **Cabecera (`lib/product/live_shell.dart`):**
  - Altura 56 dp, fondo `QfColors.bg`, borde inferior de 1 dp en `QfColors.border`.
  - Botón de menú `☰` de 44x44 dp con clave `ValueKey('home-menu')`, icono 22 dp en `QfColors.muted`, conservando la llamada a `showMoreSheet(context, onMySports: openMySports)`.
  - Logomarca tipográfica `QUANT` (blanco/texto) + `FUT` (cian) en Rajdhani 21 dp bold con letterSpacing 2.8.
  - Chip de monedas en miniatura `_CoinsChip`: altura 44 dp con `CutCornerBorder(cut: 8)`, fondo `yellow` 8%, borde `yellow` 40%, icono `Icons.toll` de 16 dp y saldo en JetBrains Mono 13 dp bold; oculto cuando la pestaña activa es Coins (`tab == 3`).
  - Botón de acceso VIP: 44x44 dp con icono `Icons.workspace_premium` en `QfColors.yellow`.
  - Botón de refresco: `Icons.refresh` en `QfColors.primary`.
- **Barra inferior (`QfBottomNav`):**
  - Barra propia de 64 dp de altura con fondo `QfColors.surface` y borde superior de 1 dp en `QfColors.border`.
  - 5 destinos con los mismos índices (0: Inicio, 1: Picks, 2: Mercados, 3: Coins, 4: Perfil) y preservando analítica `services?.screen(...)` y refresco de monedas al salir de Coins.
  - Etiqueta del 2.º destino actualizada a la nueva clave `navPicks` («Picks» en todos los idiomas).
  - Estado activo: subrayado superior de 2 dp en `QfColors.cyan`, fondo `QfColors.cyan` 7%, icono 22 dp cian y texto uppercase en Rajdhani 11 dp bold con letterSpacing 0.88.
  - Estado inactivo: fondo transparente, icono en `QfColors.muted` y texto uppercase en Rajdhani 11 dp semibold.
- **Selector de deporte (`lib/product/sport_selector.dart`):**
  - Chips de 44 dp con `CutCornerBorder(cut: 8)`.
  - Activo: fondo cian, borde cian, icono/texto/marca en `QfColors.onGreen` y contador en JetBrains Mono 11 bold.
  - Inactivo: fondo surface, borde border, texto en `QfColors.text2` y contador en `QfColors.muted`.
  - Conserva `ValueKey('sport-selected-mark')`, fila desplazable + botón «Más» para >4 deportes y sin cambio de pestaña.
- **Selector de tipo (`lib/product/predictions_switcher.dart`):**
  - Segmentado tipo `QfTabs` de 44 dp de altura con `CutCornerBorder(cut: 8)`.
  - Deslizador animado con clave `ValueKey('streams-indicator')` en color cian primario.
  - Segmentos interactivos con claves `ValueKey('streams-$id')`, preservando `order`, `swipe()` y badges numéricos en mono.
- **Localización (l10n):**
  - Añadida clave `navPicks` con traducción a los 6 idiomas (`es: "Picks"`, `en: "Picks"`, `pt: "Picks"`, `fr: "Picks"`, `it: "Picks"`, `de: "Picks"`).
  - Regenerado `AppLocalizations` mediante `flutter gen-l10n`.
- **Suites de pruebas:**
  - `product_navigation_test.dart`: 42 pruebas pasando (incluyendo navegación entre pestañas, persistencia de deporte y pruebas a 360 dp en los 6 idiomas sin desbordes).
  - `l10n_runtime_test.dart`: 8 pruebas pasando en los 6 idiomas.
  - `home_screen_test.dart`: 24 pruebas pasando.
  - Verificación global: 580 pruebas pasando al 100% (`580/580 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
- **Siguiente paso:** Fase F3a — Pantalla Inicio (`HomeTab`, destacado del día fuerte, tarjetas de acierto y monedas, franja 5 días y agenda).

- **Objetivo de F1 alcanzado:** Tokens CyberCore, familias tipográficas Exo 2 / JetBrains Mono / Rajdhani, paleta de colores y componentes visuales reutilizables listos y probados sin romper ninguna de las pantallas heredadas.
- **Fuentes:**
  - Descargadas e incorporadas en `apps/mobile/fonts/`: `Exo2-Regular.ttf`, `Exo2-Medium.ttf`, `Exo2-SemiBold.ttf`, `Exo2-Bold.ttf`, `JetBrainsMono-Bold.ttf`, `OFL-Exo2.txt`.
  - Declaradas en `apps/mobile/pubspec.yaml` manteniendo `Gilroy*` y `Rajdhani` para retrocompatibilidad.
  - Actualizado `adaptive_icon_background: '#07080C'`.
- **Tokens y estilos (`lib/product/qf_theme.dart`):**
  - Implementada la paleta completa CyberCore: `bg` (#07080C), `surface` (#12141D), `surface2` (#181A25), `text` (#F0F1F5), `text2` (#B2B7C7), `muted` (#939AB0), `chrome` (#D1D4DE), `slate` (#747D99), `track` (#2A2D3A), `cyan` (#00F0FF), `green` (#05FFA1), `yellow` (#FCEE0A), `magenta` (#FF2A6D), `magentaText` (#FF7AA3), `onGreen` (#03110F), `onYellow` (#1A1800).
  - Derivados de diseño como constantes ARGB compilables: `border` (cyan 20%), `borderStrong` (cyan 48%), `divider` (slate 22%), `chipActiveBg` (cyan 10%).
  - Escala tipográfica precalculada `QfText` (`brand`, `heroTitle`, `sectionTitle`, `sectionTag`, `tab`, `chip`, `button`, `badge`, `statLarge`, `statMedium`, `statSmall`, `meta`, `body`, `bodyMedium`, `bodySmall`, `teamName`).
  - Espaciados `QfSpace` y gradiente verde de acción `qfGreenGradient`.
- **Componentes base CyberCore implementados y testeados:**
  - `qf_shapes.dart`: `CutCornerBorder`, `BottomSheetCutShape`, `ScanlinesPainter`, `QfCard` (con `cut`, `strong`, `glow`, `accent`), `QfBadge` con `QfBadgeKind` (`free, won, vip, lost, live, review, voided, doubt`), `qfSectionTag`.
  - `qf_controls.dart`: `QfButton` (`primary`, `secondary`, `vip`, `danger`, `google`), `QfSwitch` (52x30 dp), `QfCheckbox` (área táctil 44x44 dp), `QfTabs` (segmentado y chips con scroll), `QfSectionNav`, `QfStepDots`.
  - `qf_charts.dart`: `QfRing` (con gradiente y glow), `QfRadar`, `QfDivergingRow`, `QfDominanceDots`, `QfFormPills`, `QfMarginBars`, `QfStackedBar`, `QfSeasonTrack`, `QfPips`, `QfSegmentedChart`.
  - `qf_sheets.dart`: `QfBottomSheet` (con cabecera, muesca y corte) y `QfDialogCard`.
  - `qf_standings.dart`: `QfStandingsTable` (clasificación con zonas de color CyberCore).
  - `sport_images.dart`: `QfAvatar` soportando `kind: QfAvatarKind.person / QfAvatarKind.logo` (aro cian 2 dp para personas, cuadrado contain para equipos).
  - `live_widgets.dart`: tokens CyberCore mapeados en alias `live*`.
- **Suites de pruebas:**
  - Nuevas pruebas: `qf_theme_test.dart` (contraste WCAG >= 4.5:1), `qf_shapes_test.dart`, `qf_controls_test.dart`, `qf_charts_test.dart`, `qf_sheets_test.dart`, `qf_standings_test.dart`, `qf_gallery_test.dart` (render a 360 y 390 dp, touch targets >= 44 dp).
  - Verificación global: 574 pruebas ejecutadas y pasando al 100% (`574/574 passed`).
  - `flutter analyze --no-pub`: 0 errores / 0 avisos.
  - `l10n_test.dart`: 100% verde (sin textos fijos en español en `lib/`).
- **Siguiente paso:** Fase F2 — Cáscara de navegación (`AppBar` 56 dp, `QfBottomNav` 64 dp con `navPicks`, `SportSelector`, `PredictionsSwitcher`).

## 14-nov-2026 · Inicio del Rediseño CyberCore de la app Flutter (Fase F0 completada)

- **Planes de referencia:** `apps/mobile/docs/PLAN_REDISENO_CYBERCORE_20261114.md` (especificación de diseño, tokens, widgets y contratos) y `apps/mobile/docs/PLAN_REDISENO_FASES_20261114.md` (fases F0 a F8 con criterios de aceptación y dependencias).
- **Referencia visual:** 36 capturas de pantalla aprobadas por el titular en `apps/mobile/docs/render_cybercore_20261114/capturas/` y especificación numérica dp en `pantallas/*.dc.html`.
- **Línea base medida (F0):**
  - Entorno: Flutter 3.47.7 (Dart 3.13.5) en Windows.
  - `flutter analyze --no-pub`: 0 avisos / 0 errores (limpio).
  - `flutter test --no-pub`: 545 pruebas pasando (545/545 passed).
  - Fixtures de datos reales del render copiadas a `apps/mobile/test/fixtures/` para pruebas unitarias de las fichas deportivas (`ficha_futbol_real.json`, `nba_cartelera_real.json`, `nba_estadisticas_real.json`, `tenis_estadisticas_real.json`, `tenis_evento_real.json`).
  - Verificación del script de traducciones `apps/mobile/tool/l10n_add.py` y regla de 6 idiomas (es, en, pt, fr, it, de).
- **Siguiente paso:** Fase F1 (tokens CyberCore, fuentes Exo 2 / JetBrains Mono Bold, widgets base y suite de galería a 360 dp).

## 14-nov-2026 · Respaldo de cuotas: clave gratuita de The Odds API cuando vence la de pago (rama `cuotas/odds-api-clave-gratis`)

- **Decisión del titular:** el plan de 100.000 créditos (NBA) fue de un solo mes y no se renueva; después solo cuenta el plan gratuito (500/mes, sin histórico). `ODDS_API_KEY` del servidor y del `.env` está muerta (401 `DEACTIVATED_KEY`); la de pago vive en `ODDS_API_RESPALDO_KEY`.
- **Qué hace:** `ODDS_API_GRATIS_KEY` (nueva). `cuotas_respaldo.resolver_clave` usa la de pago mientras `/v4/sports` (gratis) responda 200 con saldo >0; si no, pasa a la gratuita con suelo 0 (el de 500 la habría bloqueado desde el primer día) y tope diario propio `CUOTAS_RESPALDO_DIARIO_GRATIS=16` (≈480/mes). Sin la variable nada cambia. Aplica a NBA/tenis y a fútbol (mismo `key`).
- **Por qué no más:** medido el 14-nov, las 7 ligas de fútbol que PropLine deja sin cuota (Allsvenskan, Superliga danesa, Super League suiza, Serie B, LaLiga 2, Eliteserien, MLS) sí tienen `h2h`/`totals` en The Odds API (12-21 casas; 2 créditos por liga y pasada con `h2h,totals`); TheRundown no incluye ninguna salvo MLS. Con 16/día solo caben unas 5 ligas por día: queda por decidir si la cascada de fútbol pide solo `h2h,totals` (2) en vez de `h2h,totals,spreads` (3) y si se rota por ligas.
- **Pendiente de despliegue:** añadir `ODDS_API_GRATIS_KEY` al entorno del worker/API (la clave está en la cuenta del titular; no se guarda en el repo) siguiendo `DEPLOYS.md`.
## 14-nov-2026 · Ingesto de PropLine: doble oportunidad en todos sus formatos y 19 alias que faltaban (`quantfut-worker:8613290c`)

- **Causa:** dos pérdidas silenciosas entre el archivo de PropLine (que sí traía las cuotas, con Pinnacle) y `odds_snapshots`. El ingesto no leía la doble oportunidad de las casas que la nombran «X / Draw» o «Draw Or X», y 19 nombres de clubes no tenían alias. Mi diagnóstico previo («PropLine no cubre esas ligas») era falso: el archivo guarda LaLiga 2, Serie B, Allsvenskan y Suiza cada 6 h desde el 25-oct; la captura cada 6 h es de las ligas no prioritarias (presupuesto de 4.500 peticiones/día).
- **Decisión clave:** el parser lee la estructura del mercado (tres resultados, uno sin empate) y asigna el local por parecido de nombre con el evento, con margen y mínimo; ante la duda no escribe fila. Es preferible perder una fila que invertir 1X y X2: una asignación cruzada publicaría una probabilidad al revés con cuota de otro lado. Se validó con todo el archivo real contra el 1X2 de la misma casa, no solo con ejemplos.
- **Pendiente de decisión (no tocado):** el límite del ajuste de goles (`MAX_RESIDUO_AJUSTE = 0,01`, de 5-oct sin medición documentada) deja sin candidatos de goles al 36 % de los partidos con cuotas; con 0,02 la línea del 80 % pasaría de 65 % a 96 % de partidos con pick. El acierto de los candidatos con residuo 0,01–0,02 fue 76,7 % frente a 79,8 % de los de dentro (prometido 77,6 %/77,7 %), con 12 días de datos y candidatos correlacionados: no concluye. Hace falta la prueba formal (`eval/alta_prob_calibracion.py`) antes de cambiarlo.
- **Sin verificar:** el job diario de las 09:00 UTC del 14-nov con estas filas.

## 13-nov-2026 · Worker reconstruido desde `main` (`quantfut-worker:a54955d2`): escalera y parley fallaban con fútbol

- **Causa:** mezcla de versiones en el worker. Sobre la imagen del 6-nov se habían copiado archivos sueltos; `escalera_datos.py` (nuevo) llamaba a `alta_prob_datos._snapshot()` con un cuarto argumento que el `alta_prob_datos.py` del 31-oct no acepta. Fallaban el reto escalera y el parley del día en el job de las 09:00 y, cada 5 minutos, el reemplazo intradía. Solo con partidos de fútbol en la ventana: la pausa de selecciones lo tapó del 9 al 12.
- **Decisión clave:** imagen completa desde `main`, no otro parche de archivo. Copiar archivos sueltos al worker es exactamente lo que creó el fallo: dos archivos que cambian juntos en un commit quedan desparejados sin que nada avise. Antes de recrear se congeló el contenedor (`quantfut-worker:en-ejecucion-20261113`), porque la imagen vieja a secas ya no reproducía lo que corría.
- **Cómo se ensayó sin tocar producción:** contenedor efímero de la imagen nueva con la red, el entorno y los volúmenes (solo lectura) del worker, llamando a las rutas en seco. Predicciones con la misma huella que el worker anterior; la receta queda en DEPLOYS.md.
- **Leganés–Burgos sin pronóstico (13-nov):** no era un fallo. Único partido de la ventana, 1X2 sin margen 38,6 / 30,7 / 30,8 %, y ningún mercado con cuota de referencia llegó al umbral (80 % la línea normal, 62 % la ampliada). La web solo pinta partidos con pick sellado.
- **Sin verificar:** el job diario de las 09:00 UTC del 14-nov (primera pasada real con fútbol). Pendiente: mover los ejecutores `parley-v2` y `cuotas-cascada` del host a la imagen de `main` y alinear `scripts/crontab` con el del host.

## 13-nov-2026 · /pronosticos/ ocultaba los pronósticos ya iniciados (rama `fix/pronosticos-filtro-iniciados`)

- **Causa:** el filtro por defecto «Próximos» del hub exigía `start > ahora`: el pronóstico sellado de Fritz–Musetti (empezado, `awaiting_result`) desaparecía de `/pronosticos/` mientras el recuadro «Publicados» (que no filtra) decía 2. Las pestañas contaban sobre la lista ya filtrada y mostraban 0. Medido en producción el 13-nov 16:30 UTC con Chrome.
- **Decisión clave:** «Próximos» pasa a significar «pendientes» (todo lo que no está `finished`), la misma regla que ya usa la agenda de Inicio (`visible_agenda`: «por jugarse o en juego»). Un pronóstico no se esconde mientras espera su resultado; solo sale al terminar. Si el día tiene pronósticos pero todos terminaron, el vacío lo dice y manda a «Todos»/«Finalizados».
- **Huella dorada:** `hub:home:proximos` de `paridad-generica.golden.json` cambia a propósito (las fixtures tienen partidos pasados sin terminar, que ahora se muestran). Es la única huella que se movió.
- **Sin confirmar:** por qué el motor no eligió ningún pick de fútbol hoy (`alta_prob_picks`, Leganés–Burgos sin pick); el acceso SSH a producción no se pudo usar en esta sesión.

## 13-nov-2026 · Fase 4.5: pantalla genérica de deporte en la app (rama `claude/f4-app-generica-d02a8c`; `1.1.1+12`, sin publicar)

- **Decisión clave:** la app no gana un widget de deporte nuevo: un deporte del catálogo que no es fútbol, NBA ni tenis llega por `/deportes/v1` convertido al `SportEvent`/`SportMarket` de siempre (`sport_contract.dart`) y pasa por `HomeSport`, `SportMarkets` y `SportPredictions` sin más cambio que ramificar por `isGenericSport`. NBA y tenis conservan sus cargadores; sus 498 pruebas pasan sin tocarse. La ficha es la única pieza nueva (`GenericSportDetail`, en `sport_detail.dart` para reutilizar `_Header` y `_MarketRow` sin hacerlos públicos).
- **Mercado del contrato:** `label` es el texto del pick (`selection` es un código como `over`), `family` es la familia del catálogo (`otros` si falta) y `publishable = eligible`: el contrato solo expone lo que el adaptador publica, así que no se aplica la banda 60–95 % de NBA/tenis a un deporte nuevo. La cuota solo se muestra con `price > 1` Y `reference` (el contrato no trae casa); si no, nada.
- **`pantallas`:** viajan dentro del cuerpo del catálogo (`SportCatalog.screens`), así el disco y la copia anterior las conservan y una respuesta inválida no las borra. Si el servidor deja de publicarlas, se vuelve al orden de hoy. Orden de hoy de la lista: `destacado, dias, resumen, partidos` (la app ya mostraba el destacado en NBA/tenis; la web lo añade solo si la definición lo pide). `resumen` se pinta como el encabezado de cada día; oculto, el encabezado desaparece pero la tira de días sigue saltando. La app envía `build=<compilación>` desde `package_info_plus`.
- **Bloques de contenido:** `tabla` → `Table` con el estilo de `_StatLine` (la app no tenía tabla), `barras` → `valueBars` (misma fila que `probabilityBars`, que solo conoce local/empate/visitante), `pares` → `_StatLine`, `texto` → tarjeta con el estilo de `SportNote`. Texto plano (`Text`), sin HTML.
- **Emulador (release `1.1.1+12`, emulator-5554, servidor simulado):** probados sin red (abre con la copia de fábrica y el error con «Reintentar» del fútbol), `golf` de punta a punta (lista, ficha, familias del catálogo, los 4 bloques y el tipo desconocido ignorado) y `pantallas` publicadas (aviso, VIP, secciones ocultas, orden de la ficha). No probados en el emulador: idiomas distintos de `es`, NBA y tenis (solo por pruebas de widget) y un servidor real.
- **Prueba local:** `QF_API_BASE_URL` apunta la app a otro servidor; con `QF_FIREBASE_ENABLED=false` se llega al shell sin cuenta. El release exige `android/key.properties`: para la prueba se usó una llave desechable propia (no la de publicación, no confirmada). Ver `apps/mobile/docs/PRUEBA_LOCAL_CONTRATO.md` y `tool/servidor_contrato_simulado.py`.

## 13-nov-2026 · Adaptador de demostración `prueba` (rama `claude/adaptador-demo-30d1d9`; sin desplegar)

- **Decisión clave:** gancho mínimo `para(deporte_id)` en `deportes_v1._Ctx`: si el adaptador registrado lo tiene, el router lo liga al id pedido; sin él, todo igual. Así un único `ADAPTADORES['prueba']` sirve datos bajo cualquier deporte del catálogo sin el 503 por `sport` distinto.
- Los datos son sintéticos fijos y se marcan como demostración (liga «Demostración», etiquetas «Demo ·» y bloque de texto en 6 idiomas) para que no se confundan con pronósticos reales. Familias: `demo_resultado`, `demo_totales`, `demo_especiales`.

## 13-nov-2026 · Fase 4.4: pantalla genérica de deporte en la web y definición de pantallas (rama `claude/f4-web-generica-a403e6`; sin desplegar)

- **Decisión clave:** un deporte del catálogo que no sea fútbol, NBA ni tenis se pinta con la MISMA ventana (`sportWindow`) y el MISMO hub, alimentado solo por `/deportes/v1`. Para no tocar el marcado de NBA y tenis, `forecast` se partió en piezas (`pickCard`, `marketLine`, `tablaMercados`, `masMercados`) que devuelven el mismo HTML; la pantalla genérica las reutiliza. `frontend/paridad-generica.test.mjs` fija con huellas SHA-256 (generadas con el código previo) 39 salidas de NBA, tenis y hub y las peticiones de sus cargadores: cambiarlas a propósito exige regenerar el golden.
- **Sin cargador anterior al que volver:** `loadSportWeb` de un deporte genérico va SOLO por el contrato; si falla devuelve `error` (la vista muestra «Volver a consultar»), nunca cae a `/web/deportes/tenis`, que era lo que ocurría por omisión con un id desconocido.
- **Entrada:** `deporteBoot` fallaba con un deporte nuevo porque el catálogo llega DESPUÉS del arranque. Ahora `fijarPaginaDeporte` registra el `data-deporte` que pone el servidor en `/{slug}/` (solo para esa ruta exacta) antes de calcular la ruta inicial; así `/golf/` arranca directo en su pantalla aunque el catálogo no haya llegado. Un deporte `preview` abierto por URL no se resetea a «todos» al llegar el catálogo. Límite que queda: el arranque se calcula una sola vez; el botón «atrás» a `/golf/` tras navegar dentro de la SPA no cambia `state.sport` (igual que NBA hoy).
- **`pantallas` solo en deportes genéricos:** NBA y tenis tienen un orden de zonas propio (jugadores, proyecciones, pestañas) y aplicarles la definición exigía decidir qué es `destacado` o `estadisticas` en ellos; con duda, se dejaron fuera. Sin definición, el genérico usa el orden de hoy (`dias, resumen, partidos` / `cabecera, pronostico, mercados, contenido, sello`); `destacado` solo sale si la definición lo pide. La definición del deporte concreto gana sobre `'*'`; si la del deporte no tiene secciones visibles tras ignorar lo desconocido, cae a `'*'`.
- **Cuota de la casa en deportes nuevos:** el contrato no trae `book`; si el mercado trae `price` > 1 y `reference` no vacío, `reference` se usa como la casa (`marketQuote`); sin origen se muestra la cuota del modelo. Si el servidor quiere otra cosa, hay que añadir el campo al contrato.
- **El hub pide una `cartelera` más por cada deporte genérico en la navegación** (como NBA); con el catálogo de siempre no pide nada más. El historial y los resultados siguen siendo de fútbol, NBA y tenis.
- **Cuidado en Windows:** los scripts de Python que reescriben `frontend/*.js` dejan CRLF (`test_rutas_js_se_publica_como_javascript` lo detecta): normalizar a LF antes de comprobar.

## 13-nov-2026 · Fase 4.2 + 4.3: definición de pantallas por bloques y panel `/control/pantallas` (rama `claude/f4-pantallas-097379`; sin desplegar ni aplicar `db/113`)

- **Decisión clave:** la validación vive SOLO en `comercial/pantallas.py` (el panel muestra su mensaje tal cual, con 422 y el formulario conservado) y la publicación es solo inserción con trigger `deny_mutation`, como `acceso_reglas`. Desplegar no cambia nada visible: sin publicación (o sin la tabla, `UndefinedTable`) `pantallas` ni aparece en `/cliente/v1/config`.
- **`pantallas` se OMITE cuando está vacío, en vez de ir `{}`:** el encargo pedía a la vez `{}` y «mismo `ETag` que hoy si no hay pantallas»; el `ETag` es el hash del cuerpo, así que solo se cumple omitiendo el campo. Los clientes deben leer `config.pantallas ?? {}` (también lo exige hablar con un servidor anterior).
- **`build` entra en el `ETag` por el cuerpo:** el `ETag` ya es el hash del cuerpo servido, de modo que cambia exactamente cuando el filtro por `build` cambia lo entregado (y no cambia si no quita nada). Sin `build` no se quita ningún bloque; las claves que se quedan sin bloques tras el filtro se omiten.
- **Reglas que no estaban literales en la especificación y añadí:** una sección solo puede aparecer una vez por pantalla (pintarla dos veces no tiene sentido); texto de aviso ≤ 300 caracteres; nota ≤ 500; `params` vacío en `seccion` y `vip`, y campos desconocidos rechazados. `enlace` vale para las rutas web fijas de `rutas_web.SECCIONES` más `/<slug>/` de cada deporte del catálogo.
- **La web recibe los avisos solo en es/en/pt** (como los nombres del catálogo); la app, los seis.
- **«Volver a esta versión» no toca el borrador** (publica de nuevo el contenido como versión nueva, con su nota); así no se pierde trabajo en curso. El panel arma las filas en el servidor (sin JavaScript ni CSS nuevo): filas en blanco para añadir, columna «Orden» para ordenar, casilla «Quitar».
- Probado con Postgres real en esquema aislado (`qf_pantallas_test`): trigger, versiones, auditoría, columnas clasificadas y recorrido completo del panel.

## 13-nov-2026 · Bloques de contenido de `partido.bloques` (Fase 4, tarea 4.1; sin desplegar)

- **El adaptador entrega los bloques con un método OPCIONAL `bloques(id)`, fuera del `Protocol`:** así tenis, NBA y fútbol no cambian ni se rompe `isinstance(…, Adaptador)`; sin el método, `bloques: []`. Se llama tras `partido(id)` y solo en ese endpoint (`/mercados` no lleva texto, no recibe `lang`).
- **Texto = clave `@x` de `bloques_textos.TEXTOS`, nunca libre:** lo sin `@` (equipos, jugadores) y las cifras salen tal cual; `titulo` y `cuerpo` SIEMPRE son clave (si no, 503), igual que una clave inexistente o un bloque que no valida. El `@` evita confundir un nombre propio con una clave.
- `lang` usa `cliente_config._idioma` (misma regla que `/cliente/v1/config`); formato `^[a-z]{2}$`, si no 422. Los límites se validan dos veces: con las claves y con el texto ya resuelto.
- Los tres adaptadores reales no rellenan bloques todavía; el de la suite añade uno de cada tipo.

## 13-nov-2026 · Cartelera de NBA completa en el contrato y `CONTRATO_WEB.nba` encendido (la portada pasa de 9 peticiones de NBA a 1; sin desplegar)

- **Decisión clave:** el servidor se adapta a la web, no al revés (regla de igualdad: lo que ve el usuario no cambia). Tres campos aditivos opcionales, sin tocar `contrato: 1`:
  `Evento.team_projection` (`[mu_local, mu_visit]`, el dato que ya sirve `/nba/v1/cartelera` y la web pinta como «Puntos esperados»), `Mercado.principal` y el `destacado` con la regla de la web.
- **`principal` en vez de «el router sabe que NBA quiere el ganador»:** el recorte de la cartelera dejaba solo `id == destacado`; con el ganador en revisión (sello posterior al inicio) no hay destacado
  y el partido llegaba sin mercados, y `sources()` de la web lo saca de la lista. El router conserva ahora destacado + `principal` y no conoce ningún deporte; cada adaptador decide qué es principal.
- **Regla del destacado de NBA en la cartelera:** la de `featuredSportMarket` sobre el ganador del modelo (sin cuota de casa): no revisado, probabilidad >= 75 % y 1 ÷ prob >= 1,20, es decir la franja 75 %–83,3 %
  (se reutiliza `destacado_valor.cumple_filtro`). Antes el adaptador marcaba destacado a todo ganador elegible. Solo cambia en la cartelera: el detalle conserva su `destacado` (el del servicio) porque no entra en esta tarea.
- **La web no usa `destacado` ni `principal` de NBA:** sigue calculando el destacado sobre los mercados que recibe (como antes), así que su salida es idéntica por construcción; la paridad la comprueban
  `frontend/contrato-deportes.test.mjs` (`resumen` completo, sin huecos) y `tests/test_deportes_nba_paridad.py` (mismos casos de borde contra `featuredSportMarket` real con node).
- **Se despliega junto:** `sports-data.js` lo sirve la API desde su imagen; el servidor y el interruptor salen en la misma imagen. Tenis sigue con su endpoint.

## 13-nov-2026 · La web lee NBA y tenis por el contrato `/deportes/v1`, pero con los interruptores apagados (solo `frontend/`; sin desplegar)

- **Decisión clave:** la regla de igualdad manda sobre el ahorro de peticiones. Comparado campo a campo, el contrato 1 no basta para ninguno de los dos deportes sin
  cambiar lo que ve el usuario (lista de huecos en `harness/tareas.md`, «Web lee el contrato»). Por eso el código existe, está probado y cae solo al cargador de siempre si el contrato falla,
  pero `CONTRATO_WEB = {nba: false, tenis: false}`: con ellos apagados la web hace exactamente las mismas peticiones que antes.
- **El hueco que más pesa en NBA:** la cartelera cuesta 9 peticiones (1 por día ET) y bajaría a 1, pero «Puntos esperados» sale de `pronostico.mu` y el contrato no lo lleva. Alternativa
  descartada por cambiar lo que se ve: pedir `/nba/v1/cartelera?fecha=` del día del partido solo al abrirlo (1 petición bajo demanda, con un estado «cargando» que hoy no existe).
- **Tenis no gana peticiones** con el contrato (hoy 1 para toda la lista): solo se justifica cuando la cartelera pueda traer todos los mercados.
- **El código vive en `sports-data.js`, no en un módulo nuevo:** `src/qf/api/web.py` sirve cada `.js` con una ruta propia, y un archivo nuevo exigía tocar Python y reconstruir la API.
- **Trampa evitada:** `id` de NBA debe volver a número (`loadNbaMarkets` compara `partido_id !== event.id` con igualdad estricta); el contrato lo da como texto.

## 13-nov-2026 · Diseño de la Fase 4 del menú «Web y App»: pantallas genéricas y por bloques (rama `docs/fase4-diseno`, solo diseño)

- **Hecho con Opus 5.5** (el titular cambió de modelo para este diseño).
- **Por qué primero la pantalla genérica y no los bloques:** sin ella ningún deporte nuevo se ve en web ni en app, que era el criterio que la Fase 3 no podía cumplir. Y casi existe: NBA y tenis ya se pintan con pantallas comunes (hub y ventana de deporte en la web; `HomeSport`, `SportDetail` y `SportMarkets` en la app) que trabajan sobre la forma de evento del contrato y solo ramifican por deporte para extras. Hacer opcionales esos extras sale mucho más barato que reescribir pantallas.
- **Por qué dos clases de bloque:** lo que una pantalla genérica no puede saber de un deporte desconocido son sus estadísticas, y eso solo puede describirlo el servidor (bloques de contenido dentro del contrato). El orden y la visibilidad de las secciones es otra cosa, la decide el titular desde el panel (bloques de pantalla). Mezclarlos obligaría a publicar datos desde el panel o a configurar pantallas desde un adaptador.
- **Por qué los textos de los bloques salen de un diccionario y no del adaptador:** la regla del titular exige los 6 idiomas en todo texto que muestre la app, incluidos los mensajes del servidor. Un diccionario con prueba de completitud (como `mensajes.py`) lo garantiza; texto libre del adaptador no.
- **Por qué «sin definición publicada, el orden de hoy»:** desplegar la parte de servidor no cambia nada hasta que alguien publique; el riesgo de la fase queda en manos del panel y es reversible publicando la versión anterior (tabla de publicaciones solo de inserción, como `acceso_reglas`).
- **El fútbol queda fuera** de las pantallas genéricas: depende del usuario (VIP, desbloqueos, Escalera, parley) y tiene ficha propia.
- Detalle por partes: `harness/tareas.md`, «Especificación de la Fase 4».

## 12-nov-2026 · Fase 3 parte D: adaptador de fútbol del contrato (`api/deportes_futbol.py`; sin migración, sin desplegar)

- **Solo reutiliza, no extrae nada:** `fichas._agenda`, `fichas.escudo` (vía la agenda), `mobile.high_probability(plus=False)`, `mobile.mercados_partido(..., plus=False, web=True)`, `mobile.pronostico_desde`, `partido_mercados.destacados_resueltos`, `partido_mercados.clave/nombre_casa/CUOTA_REAL`. `mobile.py` y `fichas.py` quedan intactos (por eso `test_mobile_delivery.py` pasa sin tocarse). Lo único nuevo contra la base es `SELECT kickoff_utc FROM matches WHERE match_id` en `partido(id)`, para pedir a la agenda el partido por su hora sin cargar la ficha completa (forma, promedios, cara a cara).
- **`status` de la fuente real:** `matches.status` solo vale `scheduled`, `finished` y `postponed` (`live` existe en el comentario del esquema pero nadie lo escribe; el marcador en vivo vive en `live_*` y la agenda no lo trae). Por eso NO se inventa `live`: `finished`→`finished`, `postponed`→`cancelled` (el enumerado cerrado no tiene «aplazado»; el cliente lo trata como no jugado), `scheduled`→`scheduled`, y `scheduled` con 3 h o más desde el inicio sin resultado→`awaiting_result` (un partido con prórroga y penaltis no pasa de ahí; es el único valor derivado del reloj). Un valor desconocido cae en `scheduled`, que es lo que los clientes ya asumen.
- **Qué mercados son públicos:** (1) las filas gratis de alta probabilidad, con triple guarda: `free is True`, no `locked` y `chain_sha256` sha256 válido (la web solo exigía lo último; la fuente real con `plus=False` ya entrega solo gratis, es defensa en profundidad); (2) el destacado resuelto de un partido terminado, `eligible=True` porque la fuente solo liquida el registrado y sellado antes del inicio, sin `sealed_at` porque no lo devuelve; (3) solo en `partido(id)`, las filas que `mercados_partido` deja abiertas a la web sin sesión: son ANÁLISIS no sellado → `eligible=False`, `sealed_at=None`. Sin repetir: si una fila coincide con un pick gratis o con el destacado (misma `market:selection:line`) manda el pick sellado.
- **Dejado fuera por depender del usuario o ser interno:** VIP y desbloqueos (solo el recuento `bloqueados` de `alta_probabilidad.vip`), Escalera, parley, el tramo «día cerrado → todo abierto» de `/mobile/v1/matches/{id}` (con él el partido de ayer saldría con más mercados que el de hoy; el contrato queda anclado a lo que ve un anónimo en `/mobile/v1/home`), y todo lo del motor (`fit`, xG implícito, `fair_price`, `nota`, `oportunidad`, `nivel`, racha y posición). `price` solo es una cuota que paga una casa o la publicada al sellar; la cuota justa 1 ÷ probabilidad no se inventa (la web la sintetiza en el destacado resuelto; el cliente la calcula de `probability`).
- **`destacado`:** el resuelto si el partido terminado lo tiene; si no, la fila gratis de mayor probabilidad. El destacado «de la web» (`construir(web=True)['destacado']`, probabilidad máxima segura) cuesta consultas por partido y no cabe en una cartelera; la cartelera y el detalle usan la MISMA regla para no contradecirse. Si el titular quiere el destacado de la web también en el contrato, es un cambio aparte (cachear por lote).
- **`sealed_at` es la fecha del lote** (`batch_date` a las 00:00 UTC): la fila pública no trae `created_at` del lote y añadirlo exigiría tocar `mobile.py`. Es laxo, pero la fuente solo decide picks de partidos aún por jugar, así que `eligible` sale bien en la práctica. `planned_seal` = `mobile.pronostico_desde` mientras no haya pronóstico sellado y el partido siga `scheduled`.
- **Cartelera y detalle piden distinto:** la cartelera usa `high_probability(plus=False)` (lo mismo que `/mobile/v1/home`, y por tanto que `football()`); `partido(id)` usa `started=True`, como `/mobile/v1/matches/{id}`, para enseñar lo gratis de un partido ya empezado o terminado. `allocations()` escribe filas de reparto la primera vez que ve un lote, igual que ya hace `/home` de forma anónima: el adaptador no añade ninguna escritura propia.
- **Pruebas:** el catálogo de la suite de contrato usa familias de prueba (`fam_a`, `fam_b`, `fam_oculta`), así que el `Caso` de fútbol envuelve el adaptador real solo para traducir su familia a esas (`ConFamiliasDelCatalogoDePrueba` en `tests/datos_deportes_futbol.py`); la traducción real a las 8 familias de la semilla se prueba aparte, también contra el catálogo real. La paridad ejecuta el `football()` REAL con Node (extrae su texto de `ergonomic-views.js`, sin tocar `frontend/`) y se salta sin Node.

## 12-nov-2026 · Fase 3 parte C: adaptador de NBA del contrato (`api/deportes_nba.py`; sin desplegar)

- **Días ET:** la cartelera de `nba-api` es por fecha del Este. Para la ventana UTC `[inicio, fin)` se piden los días ET de `inicio` a `fin-1µs` con 1 día de margen por lado (como la web), desde el estreno (20-oct-2026, `SEASON_START`; constante duplicada de `NBA_SEASON_START`), se unen por `id` y se filtra por `start`. Una ventana de 7 días UTC son 10 días ET (8 que toca + 2 de margen), todos por la caché de `nba_datos`; la web hacía 9 llamadas por cada pantalla y por cliente.
- **Un día que falla hace fallar todo (503):** a diferencia de `cartelera_ventana` (que omite días), una lista parcial parecería «sin partidos».
- **`status`:** `finished` si hay marcador; `awaiting_result` si pasaron 4 h del inicio; si no `scheduled`. Nunca `live` (la fuente no lo da). `score` imprime 101 y no 101.0, como JS (lo encontró la prueba de paridad).
- **Mercados:** el ganador sale del pronóstico (id `winner-{id}`, regla de `nbaPickMarkets`). En `partido()` se suman los de `/mercados`, salvo los `winner` de la fuente (ya cubiertos por el pronóstico); se descarta lo que la fuente publica con probabilidad 0/1 o sin línea (el modelo exige 0<p<1). `reference` = casa si hay cuota, si no «Probabilidad estadística». `destacado`: el ganador si es elegible; en `partido()` el que eligió el servidor (como la web).
- **`partido(id)` busca el id en los días ET hoy-4…hoy+4** (los que navega la web; sale al encontrarlo) porque la fuente no tiene búsqueda por id; un partido fuera de ese rango da 404. Se añadió `nba_datos.mercados()` para reutilizar su caché.
- **`imagenes=None`:** no hay en Python la correspondencia equipo → logo (`nbaCode` vive solo en `frontend/sports-data.js`).

## 12-nov-2026 · Fase 3 parte B: adaptador de tenis de `/deportes/v1` (`api/deportes_tenis.py`; sin desplegar)

- Decisión clave, `status`: el exportador de tenis emite `scheduled`, `awaiting_result`, `no_result`, `finished`, `cancelled`. `no_result` (36 h sin resultado oficial) no está en el enumerado cerrado del contrato y se publica como `awaiting_result` (sigue sin resultado; la web ya lo trata así). Un estado que no esté en la tabla lanza `ValueError` → 503: no se adivina ni se esconde el evento.
- Fuente caducada o no disponible (`state` ≠ `ok`/`partial`, que `read_public_feed` devuelve como lista vacía sin lanzar) se convierte en `RuntimeError` → 503, para no servir una cartelera vacía que parezca «sin partidos».
- `eligible = sealed_at < start` y, si no es elegible, `outcome = None` (la web/app lo pasan siempre; la fuente real nunca da sellos posteriores, no hay diferencia observable). `imagenes = None`: el feed no trae ids de jugador y las fotos se resuelven en el cliente por nombre. `winner` no es familia del catálogo de tenis (solo las seis de la semilla): cae en `otros` hasta que el titular la añada.
- Paridad: `tests/test_deportes_tenis_paridad.py` ejecuta `tennisEvents` real con `node` sobre los mismos datos. Sin cambios en la base `deportes_v1.py`.

## 12-nov-2026 · Fase 3 parte A: base común del contrato `/deportes/v1/{deporte}/…` (`api/deportes_v1.py`; sin adaptadores, sin desplegar)

- **El router no conoce deportes:** catálogo → campo `adaptador` → `ADAPTADORES[adaptador]` (vacío en la base). Deporte encendido sin adaptador → 503 «Adaptador no disponible», no 500. La interfaz es un `Protocol` (`cartelera(inicio, fin)`, `partido(id)`, `familia_de(market)`); el docstring del módulo y el del archivo de pruebas explican cómo añadir uno.
- **503 por fuente rota o dato fuera de contrato:** las excepciones del adaptador y los `ValidationError` al construir `Evento`/`Mercado` dan 503 con detalle genérico (el texto de la excepción solo va al log, no a la respuesta). El router revalida cada evento, descarta los fuera de ventana, recorta la cartelera al destacado y ordena por `(start, id)`: un adaptador descuidado no rompe el contrato. Un evento de otro deporte es 404 en `partido` y 503 en la cartelera (es un fallo del adaptador).
- **Familias:** se agrupa con `familia_de`; lo que no cae en una familia visible del catálogo va a `otros` (al final). Decisión mía: los mercados de una familia que el catálogo OCULTA a ese cliente no salen en `/mercados` (ni se mandan a `otros`); `partido` sí los lleva todos. Las familias vacías no se emiten.
- **Fechas:** `AwareDatetime` y siempre UTC con `Z`; `desde` de la respuesta es la fecha local de la ventana. `imagenes` solo admite rutas del propio servidor (`/x`, no `//host` ni URL absolutas).
- **Reservados en `catalogo.validar_deporte`:** `RESERVADOS` más cualquier primer segmento literal de las rutas de `qf.api.main` (si ya está cargado; si no, solo la lista fija). Se exceptúa lo que es de ese mismo deporte en la semilla (`futbol`, `nba`, `tenis`), así la semilla sigue validando; el slug `nba` en otro deporte sí se rechaza.
- **La suite es de datos genéricos:** cada `Caso` aporta datos fijos y la suite deduce las expectativas (ventana, orden, `eligible`, familias) de la propia respuesta; así los adaptadores reales solo añaden su `Caso` y su paridad.

## 12-nov-2026 · Diseño de la Fase 3 del menú «Web y App»: contrato común por deporte (rama `docs/fase3-diseno`, solo diseño)

- **Hecho con Sonnet 5.5, no con Fable 5.2 alto como decía el plan:** el titular lo pidió así en la Fase 2 para ahorrar tokens y se mantuvo. El contrato no queda congelado en apps publicadas hasta que un cliente lo consuma, así que el riesgo de equivocarse es menor que en la Fase 2.
- **Por qué la forma común es la que ya usan los clientes y no una nueva:** la web (`nbaV2Events`, `tennisEvents`, `football()`) y la app (`SportEvent`, `SportMarket`) ya convierten los tres deportes a la misma forma de evento, cada una por su lado. Si el servidor emite esa forma, los clientes cambian de fuente sin cambiar de modelo, y el tenis ya sale del servidor casi así.
- **Por qué es público y anónimo (el recuento `bloqueados`, no el contenido):** lo que hay tras VIP, Escalera y parley de fútbol depende del usuario y no puede ir en una respuesta cacheable. Se queda en sus endpoints hasta una fase posterior; el contrato solo dice cuántos mercados de pago tiene un partido.
- **Por qué una ventana de días en el servidor:** la portada de la web hace unas 35 peticiones a la API, 9 de ellas a `/nba/v1/cartelera` (una por día, porque esa cartelera es por fecha del Este) frente a un tope de 60 por minuto y IP. Resolver la ventana en el servidor es la mejora de rendimiento más clara, pero solo se obtiene cuando un cliente lea el contrato.
- **Corrección al criterio de hecho del plan:** «un deporte de prueba visible en web y app sin tocar `frontend/` ni `apps/mobile/`» no lo cumple la Fase 3 sola: ni la web ni la app tienen una pantalla genérica de lista y detalle. Esa pantalla es lo primero de la Fase 4. La Fase 3 cumple: un deporte nuevo se sirve por el contrato con una fila de catálogo y un adaptador, y pasa la misma suite de contrato.
- **Ids y slugs reservados:** sin ellos un deporte futuro con slug `deportes` o `control` pisaría una ruta; la validación del catálogo los rechaza.
- Detalle por partes y límites: `harness/tareas.md`, «Especificación de la Fase 3».

## 12-nov-2026 · Fase 2 parte F: la app lee los deportes del catálogo (sin publicar; versión `1.1.1+11`)

- **`SportKind` → `SportId = String`** con `kFootball/kNba/kTennis` solo donde el código de verdad distingue deporte (parley y Escalera, endpoints de NBA y tenis, ficha de partido, enriquecimiento de NBA, cancha del héroe). Acento, icono, secciones y nombre salen de un `SportCatalog` (`product/sports.dart`); el valor vigente vive en `sportCatalogNotifier` y arranca con `SportCatalog.builtIn` (tres deportes en código, último recurso si el asset no carga; una prueba exige que coincida con la copia de fábrica). El shell y «Mis deportes» escuchan el notificador, así que un catálogo nuevo se aplica sin reiniciar.
- **Orden de preferencia red → disco → fábrica** en `product/sport_catalog_store.dart`. Al arrancar se aplica la fábrica y encima lo guardado (`shared_preferences`: cuerpo, ETag e idioma) ANTES del primer fotograma; la red va en segundo plano (8 s) y solo reemplaza si trae al menos un deporte utilizable. Inválida, vacía, sin `deportes`, 5xx o sin red → se conserva lo anterior y no se guarda nada; nunca un error visible. El ETag solo se envía si lo guardado es del mismo idioma. Reintenta al volver a primer plano, no antes de 10 min.
- **Petición propia, no `api.request`:** `request` no deja leer cabeceras ni mandar `If-None-Match`, y cambiar su firma rompía los ~12 dobles de prueba que la sobrescriben. Se añadió `QuantFutApi.requestConditional` (GET público, 200/304 + ETag), con prueba contra un servidor local real.
- **Decisiones de comportamiento:** (1) `estado` desconocido ⇒ `off` (el deporte no entra al catálogo); (2) un `preview` sale en «Mis deportes» con la etiqueta Beta y NACE oculto: es «oculto por defecto» mientras no esté en el orden guardado, y si es el único deporte se ve (el primero siempre se ve); (3) `SportPrefs.save` conserva al final los ids que el catálogo de hoy no tiene (un deporte apagado o futuro recupera su sitio al volver); (4) sección o icono desconocidos se ignoran o caen a `generico`, color ilegible a `QfColors.text2`, sin secciones válidas ⇒ `high`; (5) un id suelto (aviso antiguo) recibe una especificación genérica, pero la etiqueta de un aviso de Firebase solo sale si el deporte está en el catálogo (antes: si estaba en el enum); (6) la tarjeta de VIP y la carga de feeds de NBA/tenis solo existen si el catálogo los ofrece.
- **Familias (4):** `MarketFamily.localTitle/Subtitle` usan el nombre del catálogo (idioma actual → es) → `switch` → `title`. Con la copia de fábrica el texto es idéntico en los 6 idiomas (prueba). La familia se busca en el deporte `nba` si la evidencia dice «NBA» y en `futbol` si no; el tenis no tiene evidencia empaquetada.
- **Textos:** solo `sportBeta` (6 idiomas, `l10n_add.py`). No hizo falta ningún estado vacío nuevo: un deporte nuevo sin feed reutiliza el aviso con reintento que ya existía.
- **Fuera de alcance, a propósito:** `sportFamilyTitle` (familias de NBA/tenis en Predicciones/Mercados) sigue con su `switch`; no existe un adaptador de datos para un deporte nuevo (Fase 3), así que un deporte nuevo `on` mostraría feed vacío con reintento; la app sigue leyendo versiones y secciones de `/mobile/v1/config`.
- **Verificación en el emulador (APK release firmado con un almacén de claves desechable, no el del titular; Android 37):** (1) SIN RED (modo avión, instalación limpia): abre con la copia de fábrica y muestra FÚTBOL, NBA y TENIS. (2) NBA APAGADA: proxy local (`10.0.2.2` no sirvió: el emulador no conectaba por wifi; se usó `adb reverse` + APK con `QF_API_BASE_URL=http://127.0.0.1:18765` y `usesCleartextTraffic` SOLO en esa compilación de prueba, ya revertida) que sirve el catálogo del asset sin NBA y reenvía lo demás a producción en solo lectura: el release pide `GET /cliente/v1/config?cliente=app&contrato=1&lang=en` y el selector muestra solo FÚTBOL y TENIS. Un segundo arranque envió `If-None-Match: W/"test-nba_off"` y recibió 304. **No probado:** (a) «con red» contra producción llegando al shell: con red Firebase se inicializa y la app exige iniciar sesión con Google (no se hizo; solo se vio que la pantalla de acceso abre bien); (b) `preview` con la etiqueta Beta en el emulador (cubierto solo por pruebas de widget); (c) el reintento al volver a primer plano.

## 12-nov-2026 · Panel de deportes y mercados, parte D de la Fase 2 (`api/catalogo_panel.py`; sin desplegar)

- **El panel no duplica reglas:** captura el `ValueError` de `catalogo.guardar_*` y lo muestra (`m=catalogo_error&err=`). Lo único propio es la lista cerrada de iconos, porque el catálogo solo exige el formato. `deporte_id` y `familia_id` van en la URL, nunca en el formulario; el campo `deporte_id` enviado a mano se ignora.
- **Subir/bajar = intercambio de `orden` con el vecino** (dos guardados, cada uno con su `audit()`); si hay empate, solo se mueve el elegido a `orden` del vecino ±1. No es atómico entre los dos guardados: `orden` no es único, así que un fallo a medias no rompe nada.
- **«Traducir con APIMart» incluido** (≈20 líneas, reutiliza `apimart._chat_completion` y la clave de `web_config`): sobrescribe fr/it/de del nombre con la traducción del español y avisa de que hay que revisarla. Sin clave, muestra el mensaje de APIMart.
- **Sin alta de deportes**, como pide la tarea. Las pruebas usan un catálogo en memoria que aplica las validaciones reales de `catalogo.py`, sin Postgres.

## 12-nov-2026 · Fase 2, parte C: `off` y `preview` gobiernan páginas SSR, `sitemap` y `hreflang` (sin desplegar)

- **Dependencia por router, no por ruta:** `catalogo.exigir_web('<deporte>')` va en `APIRouter(dependencies=...)` de los 12 routers de páginas (`futbol_*`, `nba_*`, `tenis_*`). Las API de los motores viven en otros routers y no se tocan; una prueba lo comprueba.
- **`X-Robots-Tag` en `preview` sale del middleware, no de la dependencia:** las páginas devuelven su propia `HTMLResponse` y FastAPI descarta las cabeceras que una dependencia añade a una respuesta ya construida. `seo.aplicar_cabeceras` ahora también marca `noindex` bajo `/<es>`, `/en/<en>` y `/pt/<pt>` de un deporte en `preview` (con `try/except`: corre en toda respuesta y una caída del catálogo no debe tumbar la API). Sin cambio en `catalogo.py`.
- **`sitemap`/`hreflang`:** `seo.todas_las_paginas` filtra por deporte con `_si_on`; los `hreflang` salen del mapa, así que desaparecen con él. Con todo `on` la lista es idéntica (prueba). La navegación de `rutas_web.marco_inicial` solo enlaza deportes `on`.
- **Ruta genérica `/{slug}/` registrada (última) como `Route` con `matches` propio** (`deporte_generico.py`): un `/{slug}/` ordinario habría convertido todo `/desconocido` en 307 → 404 por la redirección de barra final de Starlette. Solo acepta el slug es de un deporte del catálogo no `off`; siempre `noindex`, fuera del `sitemap`. Los tres actuales tienen SSR antes, nunca la alcanzan.
- **Pendiente:** los enlaces cruzados fijos entre pilares viven en las plantillas `paginas/*.html` (p. ej. `nba_cartelera.html`, `base.html`) y siguen enlazando a un deporte `off`/`preview`; hay que pasarlos a Jinja con el catálogo (afecta HTML de todas las páginas, por eso no se hizo aquí). `indexnow.PILARES` también es fijo.

## 12-nov-2026 · Contrato 1 de `/cliente/v1/config` (Fase 2, parte B; sin desplegar)

- **`lang` de la app no mira el archivo de idiomas:** los 6 idiomas valen siempre (el archivo `activos.txt` solo gobierna la web); un idioma desconocido cae a `es`. La web conserva su regla (es/en/pt, apagado → `es`).
- **`Deporte.estado` es `Literal['preview','on']`:** `deportes_para` ya quita los `off`, y si algún día llegara uno el modelo estricto fallaría en voz alta en vez de publicarlo.
- **`catalogo.py` no se tocó:** `deportes_para` bastó tal cual. `contrato` fuera de 1 → 422 (`Query(1, ge=1, le=1)`).

## 12-nov-2026 · Fase 2 parte E: la web lee los deportes del catálogo (sin desplegar; falta el servidor B)

- **Lógica pura en `rutas.js` (no en `app.js`, no en un archivo nuevo):** el filtrado se prueba en Node sin DOM, y como cada archivo de `frontend/` se sirve con una ruta explícita en Python, un módulo nuevo exigiría tocar `web.py`; así la parte E sigue siendo solo copiar archivos.
- **Copia incrustada = comportamiento de hoy:** slugs `futbol/nba/tenis` iguales en es/en/pt (en `/en/` y `/pt/` la URL de deporte conserva el mismo slug), y la navegación sigue mostrando «Fútbol, NBA, Tenis» en español en todos los idiomas; solo con datos del servidor se usa `nombre[idioma]` (cae a `es`).
- **La estructura de la URL depende del `id`, no del slug:** `nba` (equipos, excluye `v1/v2`), `tenis` (excluye `v2`) y `futbol` conservan la suya aunque cambie el slug; un `id` nuevo usa la genérica `/<slug>/<a>/<b>/`. El catálogo público no trae `adaptador`, así que no hay otra señal.
- **Respuesta inválida o sin `deportes` → se conserva lo anterior:** `normalizarDeportes` devuelve `null` si no queda ninguno válido; entradas sueltas inválidas o repetidas se descartan; `estado` distinto de `on|preview` se ignora; slug en/pt malo cae al `es`. `preview` sale de la navegación (pestañas, filtros de historial, grupos de «Pronósticos de hoy») pero `fijarDeportes` lo recibe, así que su URL sigue funcionando. Si la navegación quedara vacía se conserva el primer deporte.
- **Slug pt de fútbol = `futebol`** (`futbol_pt.py`, `RUTA_PILAR`); `deporteDeUrl` acepta, tras quitar `/en` o `/pt`, el slug de cualquier idioma del deporte. El `href` del menú usa siempre `slug.es` (sin prefijo de idioma), como el `/${id}/` de antes.
- **Límite conocido:** `deporteBoot` se calcula una sola vez al cargar con los slugs que haya entonces; una página SSR de un slug nuevo (solo posible tras el servidor B) arrancaría sin abrir el partido hasta recargar con la caché del navegador caliente. Con los tres slugs actuales no ocurre.
- **Fuera de alcance, sigue fijo:** `historial-views.js` (`DEPORTE`), `sports-window.js` y los datos por deporte; esta parte solo gobierna navegación, pestañas y grupos.
- **Efectos colaterales necesarios:** `index.html` (versiones `catalogo-20261112`), dos aserciones de versión en `tests/test_rutas_web.py` y una de marcado en `tests/test_enlaces.py` (`href="/${slug}/" data-sport="${id}"`). `frontend` pasa de 238 a 250 pruebas.

## 12-nov-2026 · Catálogo de deportes y mercados, parte A de la Fase 2 (db/112, `comercial/catalogo.py`; sin desplegar ni migrar)

- **Semilla fusionada con la parte A:** `ensure_seeded()` la necesita, así que `catalogo_semilla.py` y `scripts/generar_catalogo_defecto.py` salen en el mismo PR. Los textos son copia literal de los `app_*.arb`; todos caben en los 40 caracteres.
- **Tenis sin `winner`:** sus familias son las 6 de `sportFamilyTitle`; no se inventó «ganador» para tenis. Si el titular lo quiere, se añade con `guardar_familia` sin tocar código.
- **Semilla = lo que ve la app hoy, no el contenido de `market_evidence.json`:** de ahí salen solo los 8 ids de fútbol; los `nba_*` de ese archivo son evidencia exploratoria y no son familias. NBA y tenis no llevan subtítulo.
- **Una sola lectura cacheada (30 s) del catálogo completo:** `deportes_para`, `web_estado` y `exigir_web` la proyectan; `_cargar_real` es la lectura de Postgres y `_cargar` el punto que parchean las pruebas. `tests/conftest.py` gana un autouse que sirve la semilla sin base, como el de `acceso_reglas`.
- **Guardas dentro de la transacción:** `guardar_deporte` bloquea las filas (`FOR UPDATE`) y comprueba «cada cliente conserva un deporte `on`» sobre el conjunto resultante; el `CHECK` de SQL cubre «sin adaptador solo `off`». `deporte_id` no se puede editar y `adaptador` sí (es un dato de código, no de URL).
- **`exigir_web(id)` es una fábrica** (`Depends(exigir_web('nba'))`): FastAPI mezcla el `X-Robots-Tag` de la dependencia con cualquier `Response` que devuelva el endpoint. Un id fuera del catálogo cuenta como `off` (404).
- **Pendiente:** aplicar `db/112` en el servidor antes de la API; las pruebas de Postgres (6) no se corrieron en local (sin Postgres) y quedan para CI. Siguen B (endpoint), C (páginas web), D (panel); `pubspec.yaml` aún no declara `cliente_config_defecto.json`.

## 12-nov-2026 · `GET /cliente/v1/config` y su lista blanca (parte B de la Fase 1; sin desplegar)

- **Por qué el cuerpo se arma campo a campo y no desde `configuration()`:** `mobile_updates.configuration()` filtra columnas con su propio `SELECT`; si alguien le añade `*` o una columna, `/mobile/v1/config` la expondría. El endpoint nuevo no depende de eso: los 7 campos de versión se copian por nombre a un modelo Pydantic con `extra='forbid'`.
- **Por qué `/mobile/v1/config` queda fuera de los centinelas de `updated_at`:** su salida actual ya lleva `updated_at` en `features` y no se cambia (límite de la tarea). La prueba de centinelas lo excluye a propósito y lo cubre con Postgres real para `configuration()`.
- **Por qué `lang` solo acepta `^[a-z]{2}$` y un idioma válido pero apagado o no soportado (`fr`) responde como `es`:** así no se multiplican entradas de caché por texto libre y un idioma en `off` nunca se filtra.
- **Las secciones SPA de `web` se recomponen en `cliente_config.py` en vez de extraerlas de `public_web_config()`:** reescribir `/web/config` estaba prohibido; cuando la Fase 2 decida la forma definitiva conviene unificar.
- **Arreglo de la parte A:** `acceso_reglas.validar()` rechaza `inf`/`nan` con `ValueError('…finitos')`; antes `Decimal.quantize` lanzaba `InvalidOperation` y `/control/acceso` daba 500.

## 12-nov-2026 · Diseño de la Fase 2 del menú «Web y App»: catálogo de deportes y mercados (rama `docs/dos-web-confirmadas`, solo diseño)

- **Hecho con Sonnet 5.5, no con Fable 5.2 alto como decía el plan:** el titular eligió Sonnet 5.5 para ahorrar tokens. Es la parte que queda congelada en las apps instaladas; la especificación lo dice y deja abierta una revisión de Fable antes de ejecutar la parte F (app).
- **Por qué el catálogo gobierna presentación y no evidencia:** `market_evidence.json` es dato medido con fecha de corte empaquetado en la app; moverlo al servidor mezclaría presentación con evidencia y obligaría a versionar ambas. La app ya sabe mostrar una familia sin evidencia (`publishedOnly`) y usar el `title` del archivo si no conoce el id, así que el catálogo se apoya en eso.
- **Por qué un deporte nuevo no puede estar `on` en la Fase 2:** cada deporte tiene pantallas propias en código (parley y Escalera solo en fútbol, detalle de partido). Sin adaptador (Fase 3) un deporte `on` sería una pantalla vacía; por eso `adaptador` es obligatorio para encenderlo. Lo que sí se gana ya es apagar o reordenar fútbol, NBA y tenis por cliente sin publicar.
- **Por qué `preview` no lleva llave en el cliente:** el endpoint es público y no puede haber tokens de administración en JavaScript ni Flutter. `preview` promete solo «no indexado» (web) y «oculto por defecto con etiqueta Beta» (app), igual que el inglés.
- **Por qué un contrato versionado por parámetro (`?contrato=`):** lo que se publique en la app no se puede cambiar. Dentro de un contrato solo se añaden campos; romper uno es otro contrato y el anterior sigue servido hasta que `min_build_*` lo jubile.
- **Riesgo señalado:** apagar un deporte en la web afecta a SEO (404 y `sitemap`); se aplica con una dependencia única y una prueba por deporte, y el panel avisa antes de guardar.

## 12-nov-2026 · Diseño de la Fase 1 del menú «Web y App»: reglas de acceso versionadas y lista blanca (rama `plan/menu-web-y-app`, solo diseño)

- **Por qué las reglas van versionadas por fecha de lote y no como un valor editable:** al leer `api/mobile.py` resultó que las constantes actúan hacia atrás. `top_up()` y `cap_free()` recalculan en cada lectura el cupo gratis de los lotes de los últimos 7 días, y `markets_history()` filtra todo el historial con el rango vigente. Con un control en el panel, estrechar el rango ocultaría a posteriori pronósticos sellados que fallaron: justo lo que el producto promete no hacer. La tabla `acceso_reglas` solo se añade y un trigger impide fechar una regla en hoy o antes; como `batch_date` es la fecha UTC de la decisión, ninguna regla puede alcanzar un lote ya sellado.
- **Por qué no se guarda la regla en cada lote:** con inserción solo hacia el futuro, la regla de cualquier lote existente ya es inmutable y se deduce de su fecha; una columna extra en `mobile_allocation_batches` no añadiría garantía.
- **Por qué el endpoint nuevo nace como `contrato: 0` y sin clientes:** la forma definitiva es la decisión de la Fase 2 y queda congelada en la app publicada. En la Fase 1 solo se asienta la maquinaria (lista blanca, `ETag`); `/web/config` y `/mobile/v1/config` no se reescriben.
- **Por qué una prueba de clasificación de columnas:** la fuga probable no es la de hoy, sino una columna privada añadida más adelante a una tabla que el endpoint ya lee. La prueba falla hasta que alguien la declare pública o privada.
- **Decisión del titular (12-nov-2026):** las reglas de acceso gratis serán editables desde el panel. Se aceptó porque la vigencia por lote quita el riesgo que tenía hacerlas editables; orden de ejecución: reglas → endpoint → menú, porque el endpoint informa la regla en vigor y el menú enlaza `/control/acceso`.

## 11-nov-2026 · Plan del menú «Web y App»: configuración compartida para web y Flutter (rama `plan/menu-web-y-app`, solo plan)

- **Por qué un catálogo en el servidor y no más interruptores:** lo que hoy obliga a publicar la app no son los textos ni los avisos (eso ya se edita en `/control`), sino que deportes y mercados están escritos en el código de cada cliente (`enum SportKind` en `sports.dart`, expresiones regulares por deporte en `rutas.js`) y que cada deporte tiene un contrato distinto. Mientras eso siga así, un deporte nuevo exige versión de tienda por mucho panel que haya.
- **Por qué adaptadores y no reescribir los endpoints:** NBA lo sirve un servicio aparte (`apps/nba`) y fútbol y tenis tienen clientes instalados que dependen de la forma actual. El contrato común se monta encima y los endpoints viejos quedan como alias; así las versiones ya instaladas no se rompen y la actualización obligatoria no hace falta para esto.
- **Por qué bloques con tipos cerrados y no interfaz libre desde el servidor:** el CSS anterior es obligatorio y las tiendas no permiten código descargado. Cada tipo de bloque corresponde a un componente que ya existe; el servidor decide cuáles, en qué orden y con qué datos, y un tipo desconocido se ignora.
- **Límite fijado en el plan:** el panel gobierna presentación; no toca el orden `predecir → sellar → publicar` ni asignaciones gratis ya hechas. `fr/it/de` siguen bloqueados en la web (F7); los 6 idiomas solo aplican a textos de la app.
- **Por qué cada tarea lleva modelo y esfuerzo:** el titular pidió ahorrar tokens. Solo piden Fable 5.2 alto las decisiones que quedan congeladas en versiones instaladas de la app (forma del endpoint y catálogo, contrato por deporte, bloques) o que tocan las asignaciones gratis, más la revisión de seguridad del endpoint público. Esas sesiones dejan la especificación escrita en `tareas.md` para que la ejecución, con modelos más baratos, no tenga que explorar ni decidir.
- Detalle por fases y decisiones que esperan al titular: `harness/tareas.md`, sección del 11-nov.

## 12-nov-2026 · Reglas de acceso versionadas y `/control/acceso` (parte A de la Fase 1 del menú «Web y App»; sin aplicar ni desplegar)

- **Decisión del titular:** fracción gratis y rango de «alta probabilidad» editables desde el panel. Para que un cambio no actúe hacia atrás, van en `acceso_reglas` (db/111, solo inserción) y solo valen desde el día UTC siguiente; cada lote usa la regla de su `batch_date` (`choose_free`, `top_up`, `cap_free` y el `JOIN LATERAL` de `high_rows()`/`markets_history()`).
- **Decisiones propias al implementar:** (1) las consultas del historial conservan los dos parámetros de rango (`COALESCE(rg.prob_min, %s)`, `COALESCE(rg.prob_max, %s)`) como rango de reserva si ninguna regla aplica; así `test_mobile_delivery.py` pasa sin tocarse y el comportamiento con solo la fila sembrada es idéntico al de antes. (2) `tests/conftest.py` fija las reglas de código (autouse) para que ninguna prueba sin Postgres consulte la tabla. (3) `dias_agenda` tiene su propia caché de 10 s (no 60) para que el cambio sea casi inmediato; se edita en el mismo panel con `audit()`. (4) Los SQL con `JOIN LATERAL` NO se degradan si la tabla no existe: hay que aplicar db/111 ANTES de desplegar la API (el módulo sí devuelve los valores de hoy ante `UndefinedTable`).
- **Sin verificar localmente:** el trigger y el `JOIN LATERAL` se prueban en `tests/test_acceso_reglas.py` contra Postgres real (se omiten sin `QF_TEST_PG_DSN`; corren en CI). Las pruebas 1, 2, 5 y 6 de la especificación corren sin base.

## 11-nov-2026 · Páginas informativas y legales dentro del shell de la app (rama `web/paginas-info-en-shell`, sin desplegar)

- **Decisión del titular:** Metodología, Juego responsable, Sobre nosotros, Términos y Privacidad (y Eliminar cuenta) tenían maqueta propia (fondo claro u oscuro distinto, otro menú y otro pie). Ahora se sirven con el mismo `index.html` que NBA, fútbol y tenis (`rutas_web.render_pagina`): mismo encabezado, selector de deportes, menú principal y pie global. En ES, EN y PT.
- **Cómo:** el servidor deja el texto en `[data-info-contenido]` y `<html data-pagina="info">`; la app (`frontend/app.js`) guarda ese HTML y lo pinta en su `<main>` con la ruta `info` (`rutas.js` → `INFO_PATHS`, para que atrás/adelante funcionen). Estilos del texto acotados a `.qf-info` en `conversion.css`; las cuatro hojas originales no se tocaron.
- **Costes asumidos:** (1) estas páginas ya no son HTML sin JS: ahora cargan el módulo de la app y, tras el consentimiento, el Pixel, igual que NBA; la CSP pasó de cerrada a solo `frame-ancestors 'none'` (`paginas.CSP_SHELL`, `legal._CSP`); `tests/test_legal.py` ya no exige «sin scripts». (2) Cabecera `og:title` y `<title>` llevan « | QuantFut» (como NBA). (3) Los enlaces de idioma quedan en el HTML inicial para rastreadores; en pantalla los pone el selector del pie.
- **Ampliado el mismo día a Calibración, Cuota justa y Verificación (ES/EN/PT):** `paginas.envolver()` es el único punto que las pasa al shell. La app guarda el NODO del contenido (no su texto) y lo recoloca en cada repintado, así las herramientas conservan escuchas y lo escrito; el servidor deja `data-modulo` y la app importa `/static/cuota-justa.js` o `verificar-cadena.js` una vez pintado el contenido. Sus `<style>` pasaron a `conversion.css` acotados a `.qf-info` (antes `input,select` eran globales).
- **Fallos previos en `main` sin relación: `test_hashchain_*` (5) y `test_partido_final_en_ingles_*` (2).

## 11-nov-2026 · Respaldo SportsAPIPro para liquidación de tenis, cierre inmediato de tickets perdidos y protección anti-void (rama `fix/tenis-respaldo-liquidacion`, sin desplegar)

- **Diagnóstico en producción (`parley-v2`):** PropLine pasaba partidos Challenger/ITF en `/v1/sports/tennis/scores` a `expired` entre lecturas de 3 h sin emitir `/results`, dejando patas pendientes de tenis hasta el margen de 72 h (`parley-v2-liquidacion` además corría cada 3 h y `parley_v2_liquidacion.liquidar_ticket` esperaba a todas las patas incluso con una ya perdida).
- **Respaldo bajo demanda (`src/qf/ingest/tenis_resultados.py`):** consulta `/v2/tennis/schedule/{fecha}` de SportsAPIPro solo si PropLine no calificó y pasaron ≥ 2 h 30 min desde el inicio programado (0 peticiones sin patas vencidas), leyendo primero caché local archivada (`sportsapipro_tenis_resultados` y opcionalmente `TENIS_EQUIVALENCIAS_DIR`) con enfriamiento de 45 min por fecha, tolerancia ±36 h para aplazamientos y tope de 15 req/día. Liquida `Ended` (`h2h`, `total_games`, `handicap_games`, ignorando supertiebreaks a 10 pts > 7 juegos) y `Walkover`/`Canceled` -> `void`, sin adivinar retiradas (`Retired` -> `None`).
- **Parley v2 (`src/qf/publish/parley_v2_liquidacion.py`) y Escalera (`src/qf/publish/escalera_ext.py`, `escalera_datos.py`):** integrados con el respaldo (`fuente='sportsapipro'` en `parley_v2_resultados_pata`; `escalera_ext.sin_filas_de_resultado` ya no alarma falsos missing si el respaldo confirmó `void`). En Parley v2, cualquier pata `loss` cierra de inmediato el ticket como `perdido` (`factor_pago=0.0`), y pasadas 72 h sin calificación en ninguna fuente ya NO anula silenciosamente: deja `None` y alerta por Telegram.
- **Cadencia PropLine (`scripts/propline_shared_config.json`, `scripts/crontab`):** `scores_every_hours` `3 -> 1`, `settlement.min_hours_after_start` `6 -> 3`, y liquidación horaria en `scripts/crontab` (`20 * * * *`). Quedan pendientes los despliegues en VPS y el cierre retroactivo tras visto bueno explícito.

## 11-nov-2026 · Despliegue en producción de `/control/configuracion`, textos web en Postgres e integración APIMart (`quantfut-api:f73f7df2`, `DEPLOYS.md`)

- Construida en el servidor desde `git archive origin/main` (`f73f7df2`) la imagen `quantfut-api:f73f7df2` (`e1fe95deeb03`), ensayada en aislado (`292` rutas, `0` errores de módulo, `tenis.sellado: OK`) y desplegada recreando únicamente `api` a las `21:05:29 UTC` (`compose` anterior respaldado en `releases/compose-antes-20261111-210458.yml`).
- Aplicada `db/110_web_config.sql` en PostgreSQL preservando explícitamente `lang_states = {"en": "preview", "pt": "off"}` en `web_site_settings` para no alterar la visibilidad previa de `activos.txt` (`en=preview`), con `web_page_contents` sembrada (`es=22`, `en=10`, `pt=10`) y textos en UTF-8 comprobados en `/web/config`. `QF_SECRETS_KEY` ya existe en `.env`; la clave compartida en chat no se subió ni se escribió en el VPS pendiente de rotación por el titular.

## 10-nov-2026 · Auditoría de `README.md`, alineación de `Caddyfile`, arnés en worktrees y limpieza de `tareas.md`/`PENDIENTES.md` (rama `seo/f63-calibracion-calculadora`)

- **`Caddyfile` del repo alineado con producción F2.1:** F2.1 quitó `handle @nba { redir * /nba/v2/ 302 }` y añadió `header X-Robots-Tag noindex` en `@nba_v2` directamente en el servidor (`DEPLOYS.md`, 9-nov 01:26 UTC), dejando pendiente alinear el repo (`docs/plan_despliegue_nba_f21_20261108.md` §3). Sin este ajuste, recrear Caddy desde el repositorio devolvería 302 en todas las páginas públicas `/nba/*`.
- **Auditoría de `README.md` (`PENDIENTES.md`):** actualizadas las secciones operativas de cabecera, fases, cron (`scripts/crontab`: `daily` 09:00 UTC, entrenamiento local en vez del cron del VPS, cascada de respaldo y `parley_v2`/`escalera`), pagos (`Whop` + `Google Play`), APIs y estructura (`db/001..109`, `apps/tenis/`, `apps/mobile/`) conservando las secciones históricas fechadas.
- **`scripts/test_local_windows.ps1` en worktrees:** cuando no existe `.venv\Lib\site-packages` en el worktree, resuelve el directorio común de git (`git rev-parse --git-common-dir`) para localizar el `.venv` del repo principal sin copiar ni modificar el entorno, exige `import ctypes, ssl` al probar candidatos de Python 3.12 (evitando caer en un `.venv\Scripts\python.exe` con `_ctypes`/`_ssl` rotos) e incluye `apps/tenis/src` en `sys.path` para que `qf.api.main` resuelva `tenis.sellado`.
- **Limpieza de `harness/tareas.md`:** marcados como `[x]` los hitos de diseño/planificación (F2.2, D5–D8, F3.3 y desglose F2–F8) ya completados en commits posteriores dentro del mismo archivo, dejando intactos los bloqueos reales (revisión legal F7, muestras estadísticas, fechas ~16-nov / ene-2027, 7 worktrees del titular y mejoras de app separadas).

## 10-nov-2026 · Cierre técnico seguro de fases restantes: F5 (`modulepreload`), §7 (`contactPoint`), F8 verificador público y checklist legal F7 (rama `seo/f63-calibracion-calculadora`, sin desplegar)

- Alcance ejecutado: tras F6.3, se completan exclusivamente las entregas de código seguras sin saltar bloqueos de calendario ni requisitos jurídicos:
  - **F5 `modulepreload` (`frontend/index.html`):** se precargan los 15 módulos ES estáticos alcanzables desde `app.js` con sus `?v=` exactos (`rutas_web._RELATIVOS` y `frontend/server.mjs` reescriben `./` a `/` en subrutas) sin tocar ninguna hoja CSS ni `original-css.test.mjs`. Se añade prueba de sincronización 1:1 en `frontend/rutas.test.mjs` y comprobación de rutas absolutas en `tests/test_rutas_web.py`.
  - **§7 `Organization.contactPoint` (`src/qf/api/rutas_web.py`):** se añade `ContactPoint` (`customer support`, `admin@pronosticosdeportivos.pro`) al JSON-LD de portada; no se inventa `sameAs`.
  - **F8 verificador público (`scripts/verificar_cadena_publica.py` + `tests/test_f8_cadena_publica.py`):** script en Python estándar puro que valida `/chain` y directorios de recibos `*.receipt.json` + `.json` revelados con la misma regla `sha256(prev_sha256 + payload_sha256)` que `hashchain.py`.
  - **F8 / §2 página `/verificacion/` (`src/qf/api/verificacion.py`, `static/verificar-cadena.js`, `/en/verification/`, `/pt/verificacao/`):** auditoría SSR desde `prediction_batches` (sin fabricar datos cuando no hay base) más verificador interactivo en navegador con Web Crypto SHA-256 y CSP estricta (`script-src 'self'`, `connect-src 'self'`), enlazada desde navegación y metodologías sin alterar la declaración honesta sobre ausencia de testigo externo (`docs/plan_despliegue_verificacion_f8_20261110.md`).
- Bloqueos respetados sin forzar cambios riesgosos:
  - **F5 CSP coercitiva:** se mantiene `Content-Security-Policy-Report-Only` hasta acumular ≥ 7 días de informes desde el 9-nov (~16-nov-2026) según `docs/plan_despliegue_csp_f5_20261109.md`.
  - **F7 (`fr`, `it`, `de`):** bloqueado por revisión legal previa (`docs/plan_seo_redes_web_20261108.md` §11/§14). Se documenta la lista de decisiones jurídicas en `docs/revision_legal_f7_20261110.md` sin publicar código ni traducir páginas legales no aprobadas.
  - **F5/F6/F8 externos:** regla caché en Cloudflare, revisión humana `en`/`pt-BR` + red de ayuda Brasil, usuarios sociales reales, Search Console y Blogabet/Betstamp dependen del titular.

## 10-nov-2026 · F6.3 calibración y calculadora de cuota/odd justa en inglés y portugués (rama `seo/f63-calibracion-calculadora`, sin desplegar)

- Alcance: cierra todo el código pendiente de F6 añadiendo `/en/calibration/`, `/pt/calibracao/`, `/en/fair-odds-calculator/` y `/pt/calculadora-odd-justa/` (con 301 sin barra, puerta `off`/`preview`/`on`, `hreflang` recíproco `es`/`en`/`pt` + `x-default` en `/sitemap-paginas.xml` y selector de idiomas).
- Decisiones de diseño: se reutiliza un único módulo `static/cuota-justa.js` leyendo `<html lang>` (`document.documentElement.lang`) sin scripts en línea (`paginas.CSP`: `script-src 'self'`, sin `connect-src`) y manteniendo los formatos españoles por defecto al importar desde pruebas o fuera de navegador. En calibración se mantiene la derivación estricta de cifras desde `datos_calibracion` / base de datos y la traducción de `estado_evidencia` (`descriptive`/`descritiva`) y formatos locales (`0.2091` / `3,222` en EN; `0,2091` / `3.222` en PT).
- Navegación y cruce interno: `base_en.html`, `base_pt.html`, `en_methodology.html` y `pt_metodologia.html` enlazan directamente a sus versiones locales de calibración y calculadora; los enlaces a `/historial/` y `/legal/*` conservan `hreflang="es" lang="es"`.
- Bloques que siguen pendientes de aprobación/acción externa: F5 parte 2 (logs CSP hasta ~16-nov, regla Cloudflare y permiso explícito para `modulepreload` en `frontend/index.html`), F7 (`fr`/`it`/`de`, requiere revisión legal por Decreto Dignità / ANJ / GlüStV 2021) y F8 (autoridad externa / cuentas sociales).

## 10-nov-2026 · Reto escalera: anular y reemplazar escalones aplazados/nulos tras 6 h (PR #349 `e4552578`; desplegada 2026-11-11 02:34 UTC)

- Alcance aclarado con el titular: solo aplica a **Reto Escalera** (`/reto-escalera/`), no al Parley del Día. Para no tocar Parley ni
  `tarjetas_seg`, `escalera_datos.MARGEN_APLAZADO` (48 h) permanece intacto y la escalera usa `ESCALERA_MARGEN_APLAZADO = 6 h` (fútbol) y
  `escalera_ext.MARGEN_SIN_RESULTADO = 6 h` (NBA/tenis). Además `escalera_pasos.kickoff_utc` (`db/108_escalera_reemplazo.sql`) congela
  la hora original del partido de fútbol para que una reprogramación en `matches` no eluda el corte de 6 h.
- Inmutabilidad y sellado intradía: las filas `'void'` y los lotes ya sellados nunca se borran ni mutan (`deny_mutation`). Cuando un
  escalón queda `'void'`, `informe_publico()` (y `conversion-views.js` como respaldo en UI) lo ocultan en los retos vivos (`actuales`) y
  lo conservan en `historial`; el reemplazo (`reemplazar_nulos()`, cron cada 5 min en `scripts/crontab`) elige un nuevo partido elegible
  y lo sella al instante con `batch_kind = 'escalera'` y `match_id = paso_id::text` (`hashchain.seal_escalera`).
- Validación y despliegue real: en CI (`arnes`, PostgreSQL 16) se corrigió el tipado explícito del parámetro `$19` (`kickoff_utc`) en
  `escalera_datos._insertar_paso` (`f9a7f198`) pasando los 12 checks. Fusionado a `main` (`e4552578`) y desplegado en producción el
  `2026-11-11 02:34 UTC` (`DEPLOYS.md`); la primera pasada del cron (`02:35 UTC`) reemplazó el paso 2 `'void'` del Reto #21 con `tenis:726965`.

## 10-nov-2026 · Escalera con hándicap y total de NBA y tenis, y sin depender del fútbol (rama `escalera/mercados-nba-tenis-desacoplada`, sin desplegar)

- Decisión del titular: cuenta como cobrable la mejor cuota de TODAS las casas del archivo (ya sin casas de fantasía ni intercambios
  marcados) y la escalera deja de depender del fútbol. Medición que lo respalda: `docs/mercados_nuevos_medicion_20261110.md`.
- Por qué líneas alternativas: la línea principal rara vez llega a p ≥ 0,69; con la foto horaria de hoy el ensayo en el VPS pasó de
  26 candidatos válidos (1 de NBA) a 188 en 46 partidos, 20 de ellos solo por los mercados nuevos. Solo líneas .5 y probabilidad por
  consenso (`referencia.probabilidades`), como el parley v2; el ganador sigue con Pinnacle.
- Tenis se guarda como `total_games`/`handicap_games` (la app ya los traduce) y NBA como `totals`/`spreads`; el texto web sale en puntos o juegos.
  Liquidación por línea exacta y nombre tolerante (casas escriben distinto un equipo); si ni la casa del escalón ni Pinnacle califican y las
  demás coinciden, vale esa. Props de jugador no entran: ninguno llega a p ≥ 0,69.
- Sin predicciones de fútbol (9 y 10-nov), `daily.run` ya no sale antes de la escalera: la elige y, si hay escalón, sella el lote del día
  (`hashchain.seal` admite cero predicciones cuando el lote lleva escalones). Elegir antes de sellar se mantiene. Arreglado de paso
  `_alerta_sin_sellar`, que miraba una clave `paso` que no existe (nunca avisaba).
- No hecho: totales de equipo de NBA (cumplen en la medición, pero el archivo compartido solo los entrega por otro camino) ni calibración
  (Beta/Venn-Abers no mejoran al mercado).

## 9-nov-2026 · Ligas nuevas de SofaScore: carga, entrenamiento y backtest (rama `futbol/ligas-nuevas`, sin desplegar)

- Subidas al VPS 54.399 partidos (6 conexiones) y cargadas en `futbol.dato` las 11 competiciones nuevas. Las copas necesitan el
  snapshot con los equipos de todas las ligas y el calendario `last_*` (MLS y copas no tienen `round_*`).
- Decisión: criterios de aprobación fijados antes de medir (docstring de `backtest_ligas_nuevas.py`) y decide la variante `pit`
  (xG solo desde su recepción real). Aprueban Turquía, LaLiga 2, Serie B y Allsvenskan; Noruega y Suiza quedan en observación
  (C3 por 0,003); Championship y 2. Bundesliga no mejoran a la frecuencia. El hueco permanente de xG de Serie B/LaLiga 2 no daña.
- Hallazgo ajeno a las ligas nuevas: el Dixon-Coles crudo subestima goles (−0,10 a −0,29 por partido en 11 de 21 competiciones),
  y `over`/`ambos marcan` salen 3-9 puntos bajos. Pendiente de tarea propia antes de mostrarlos como alta probabilidad.
- Publicadas el mismo día, con el visto bueno del titular: db/105, db/106 y db/107 (alias de PropLine que faltaban: sin ellos el
  Fenerbahçe y el Malmö no tenían partidos), modelo `2026.11.09-063559` activo. Registro y vuelta atrás en DEPLOYS.md. Primeros
  pronósticos: job diario de 09:00 UTC del MISMO día de cada partido (LaLiga 2 desde el 13-nov; Turquía, Allsvenskan y Suiza desde el 21-nov; corregido el 9-nov: antes decía 10-nov). Pendiente: scraper SofaScore del VPS para las 4 ligas.
- Backtest de mercados completado para las 21 competiciones y con «Gana a cero» (`backtest_mercados regenerar`): no cambia ninguna conclusión; hallazgo nuevo,
  la primera mitad sobrepromete 5-6 puntos en alta probabilidad en Liga MX y Champions (hoy publicadas) y 3 en LaLiga 2 y 2. Bundesliga. El titular
  (9-nov) aplicó el tope del 85 % (PR #324, desplegado) y, sobre Liga MX y Champions, decidió SOLO INFORMAR: no se excluye la 1ª mitad en ellas. Su exceso
  está entre 0,75 y 0,85 (Liga MX +8,5 en 0,80-0,85; Champions +9,6 en esa franja y +5,5 en 0,75-0,80), la proporción de goles del 1T no cambió
  (44,3 % en 2019-22, 44,5 % desde 2025-07), así que la causa no es esa. Si se reabre: probar recalibración por liga o el exceso de 0-0 en el 1T.
- Sesgo de goles del Dixon-Coles: DECISIÓN DEL TITULAR (9-nov): dejar la corrección APAGADA. Se midieron dos candidatos con criterios fijados antes
  (A en muestra, B fuera de muestra) y ninguno cumple N1; el beneficio en Brier es ≈ 0 y la causa dominante es un cambio de régimen (arranque
  2026/27: +0,3 goles por partido), no un sesgo estructural. `DC_NIVEL_HALFLIFE_DAYS = 0`. Para no reabrirlo sin datos nuevos: si el sesgo
  ago-nov se normaliza solo, el problema desaparece; si persiste meses, reevaluar con otra ventana. Detalle: docs/correccion_nivel_goles_20261109.md.

﻿# Registro de decisiones â€” QuantFut

## 2026-11-06 Â· Parley v2.1: tope por mercado, cuatro targets a la vez y Â«solo referenciaÂ» sin calibraciÃ³n

El usuario pidiÃ³ un selector de parleys por targets (2.10, 3.10, 8.20, 12.10), mÃ­nimo de patas y sin +EV. Lo que
decide el diseÃ±o no es el prompt sino lo medido (`docs/parley_topes_medicion_20261106.md`): a cuota total fija
la probabilidad conjunta es casi la misma con 3 o 4 patas (P â‰ˆ (1 âˆ’ margen) / cuota), asÃ­ que menos patas compra
cobertura y menos margen acumulado, no acierto; el salto Ãºtil es de tope 2.0 a 2.5 y 3.0 aÃ±ade poco, mientras
que por encima de 2.1 los goles y los props de jugador se calibran peor y cuestan 3-4 puntos mÃ¡s por pata. Por eso
2.50 solo para ganador, 2.10 para lÃ­neas, 1.80 para lo no medido y el 1T 1X2 fuera (margen 9-11 %). Los cuatro
tickets se resuelven a la vez: con el orden secuencial, el 12.10 se quedaba con lo que dejaban los demÃ¡s.

`publicado` exige probabilidad calibrada con incertidumbre en cada pata; sin artefacto de calibraciÃ³n (fase 2) todo
sale `solo_referencia`, y un same-game solo es ejecutable con cuota real del paquete y modelo conjunto (la
correlaciÃ³n medida llega a 1,45-1,59 sobre el producto de marginales). El mÃ³dulo no estÃ¡ enganchado al sellado:
el lote propio de las 03:35 invierte predecir â†’ seleccionar â†’ sellar y exige confirmaciÃ³n expresa. Lecciones: la
prueba contra bÃºsqueda exhaustiva cazÃ³ un fallo real (dos opciones de un mismo conjunto de eventos se pisaban
al deduplicar), y el BOM de football-data dejaba sin id al 19 % de los partidos, lo que subestimÃ³ la cobertura del
fÃºtbol en la primera mediciÃ³n (corregido y documentado).

Mismo dÃ­a, a pedido del usuario: Pinnacle deja de ser obligatorio para la probabilidad de referencia en todos los
deportes y mercados del parley. `publish/referencia.py` usa el consenso de las casas que cotizan el contrato
completo (Pinnacle conserva su peso si cotiza; mÃ­nimo 2 casas). Se aplicÃ³ a tenis/NBA (`parley_ext.py`) y al
fÃºtbol mediante un parÃ¡metro `consenso` que solo activa `PARLEY_STRATEGY_VERSION=v2`, para no mover alta
probabilidad, escalera ni el parley legado, cuyos controles se midieron con Pinnacle. El efecto sobre las
probabilidades sin Pinnacle no estÃ¡ medido todavÃ­a: va antes de activar v2.

DespuÃ©s, a pedido de Â«termina los pendientesÂ»: fase 2 (calibraciÃ³n y backtest), fase 3 (lote propio con cadena de hashes, barrera
y reintentos, apagado) y fase 4 (parley NBA por partido, lÃ³gica pura). La decisiÃ³n clave de la fase 2 es negativa: en fÃºtbol y tenis
el mercado sin margen ya estÃ¡ calibrado, Platt e isotÃ³nica no lo mejoran con claridad y por eso B1/B2 no se promueven; lo que
sÃ­ aporta el artefacto es la abstenciÃ³n (NBA se abstuvo en las categorÃ­as de cuota alta de props) y la incertidumbre por pata. La
fase 3 se diseÃ±Ã³ para NO tocar `seal()` ni el cron diario: cadena propia que guarda el hash del lote diario como prueba de
orden, y todo apagado hasta confirmar. Un fallo real saliÃ³ del cierre: dos jugadores con el mismo prop y lÃ­nea se fundÃ­an en un
contrato al consolidar; el jugador ahora forma parte de la clave de la pata.

Cierre de pendientes: liquidaciÃ³n de patas v2 (fÃºtbol, tenis, NBA) y orquestaciÃ³n del parley NBA por partido. La prueba de la
liquidaciÃ³n destapÃ³ otro fallo: el id de evento de fÃºtbol (`liga:temporada:equipos:fecha`) se cortaba en el primer `:` al sellar,
lo que habrÃ­a impedido unir la pata con `matches`; ahora fÃºtbol conserva el `match_id` completo y tenis/NBA quitan su prefijo.
Lo que queda no es cÃ³digo: aprobaciÃ³n del artefacto, aplicar la migraciÃ³n 098, desplegar, el sellado diario NBA v1.3 con su
revisor y la disponibilidad en vivo.

## 5-nov-2026 (noche) Â· CalibraciÃ³n del destacado de fÃºtbol por mercado y banda; quÃ© regla cumple el 80 %

MediciÃ³n con 390 partidos terminados que tenÃ­an predicciÃ³n previa al saque (base local `entreno`, copia de producciÃ³n al 25-oct; del 27-sep al 25-oct), reconstruyendo las filas de la lista web (goles, equipo, hÃ¡ndicap, doble oportunidad, empate no acciÃ³n, 1Âª mitad, cÃ³rners y tarjetas) y liquidÃ¡ndolas con el resultado real (los empates devueltos no cuentan). 97 de esos partidos tienen cuota de casa (PropLine, desde el 23-oct). NBA y tenis NO se calibraron aquÃ­ (pendiente).

- **Valor esperado con cuota de casa** (cuota â‰¥ 1,20, prob â‰¥ 55 %, mayor prob Ã— cuota): **56,5 % de acierto** (n = 85, IC95 46â€“66 %), cuota media 1,80; con cuota del modelo es idÃ©ntico a la regla nueva. La cifra Â«31 %Â» del encargo no se pudo reproducir con este historial (su muestra viva fueron pocas horas).
- **Regla desplegada (â‰¥ 75 %, mayor prob., cuota â‰¥ 1,20):** 80,1 % (IC95 75,8â€“83,7 %, n = 386) con cuota del modelo y 78,0 % (IC95 68,5â€“85,3 %, n = 91) con cuota de casa; cuota media 1,23 / 1,29. EstÃ¡ calibrada (probabilidad predicha media 81,6 %), pero el techo de 83,3 % que impone la cuota â‰¥ 1,20 deja el 80 % justo en el borde: no lo garantiza.
- **La cuota mÃ­nima manda mÃ¡s que cualquier lista de mercados:** con â‰¥ 1,15 el acierto medido es 84,8 % (IC95 80,9â€“88,1 %, cuota media 1,18) y 83,2 % con casas; con â‰¥ 1,10, 84,9 % (cuota 1,14) y 85,6 % con casas. El 80 % se cumple con holgura bajando el mÃ­nimo de 1,20 a 1,15 (a costa de ~4 % de pago). Las casas pagan MENOS que la cuota justa en estas selecciones (media 1,205 frente a 1,233 justa; la mitad de los candidatos de â‰¥ 75 % paga < 1,20): Â«80 % de aciertoÂ» y Â«cuota competitivaÂ» chocan por construcciÃ³n (80 % â‰ˆ cuota justa 1,25).
- **Por mercado (franja 75â€“83,3 %, toda la muestra):** calibrados dentro del error: goles de equipo 79,1 %, hÃ¡ndicap 78,8 %, tarjetas 78,7 %, cÃ³rners 78,2 %, goles 77,4 %, 1Âª mitad 76,3 %, doble oportunidad 75,8 %, empate no acciÃ³n 82,2 % (n = 45). Por selecciÃ³n, los Â«menos deÂ»/Â«noÂ» estÃ¡n sobreestimados (totals:under âˆ’6,1 pts, ht_btts:no âˆ’6,1, team_totals_away:under âˆ’8,7; la lÃ­nea 3,5: 70,9 % real contra 78,9 % predicho) y los Â«mÃ¡s deÂ» subestimados (+2 a +7): el modelo subestima los goles de este periodo.
- **Lo que NO funcionÃ³ fuera de muestra:** listas blancas, probabilidad corregida por la brecha de su clave y excluir under/no. Las claves Â«segurasÂ» cambian de un tramo a otro (ruido con n de 25â€“100), y excluir under/no mejora con cuota del modelo (+3 pts) pero empeora con casas (âˆ’3 pts). No se aÃ±adiÃ³ ninguna lista de mercados.
- **RecomendaciÃ³n:** bajar `CUOTA_MIN` a 1,15 (constante en `destacado_valor.py`, su copia de NBA y `featured_rule.dart` / `bestBySafety` de web y app) si el 80 % es el objetivo duro; el siguiente paso de fondo es recalibrar el modelo de goles (under/no sobreestimados), no filtrar mercados.

## 5-nov-2026 (tarde) Â· Destacado: de valor esperado a Â«probabilidad mÃ¡xima seguraÂ»

DecisiÃ³n del titular, horas despuÃ©s de desplegar el valor esperado (PR #262): el destacado es un producto de retenciÃ³n, no de ROI; el objetivo es que el usuario vea >= 80 % de aciertos. Regla vigente en fÃºtbol, NBA, tenis, web y app: candidato = cuota de referencia >= 1,20 y probabilidad >= 75 %; gana la MAYOR probabilidad (la cuota ya no multiplica nada y `score_destacado` desaparece); empate -> mayor cuota; sin candidatos -> `null`. Sin cuota de casa la de referencia es 1 Ã· prob., asÃ­ que el destacado sale de la franja 75 %-83,3 %. Se conserva la regla de que, con cuotas de casa en el partido, solo compiten los mercados que una casa cotiza, y que el destacado es siempre uno de los 3 mercados gratis de la web.

AmbigÃ¼edad del encargo resuelta: el punto 1 pedÃ­a cuota >= 1,20 y el punto 4 decÃ­a Â«pagando 1.10Â»; se aplicÃ³ 1,20 (aparece dos veces y el propio encargo habla del tope de 83,3 %). Si se querÃ­a 1,10, el tope de la franja sube a 90,9 % sin cuota de casa: es un cambio de una constante (`CUOTA_MIN`).

QuÃ© NO estÃ¡ demostrado: la cifra Â«31 % de acierto empÃ­ricoÂ» del valor esperado y que la nueva regla llegue a 80 % se citaron sin mediciÃ³n propia. Un destacado sale de una franja estrecha (75 %-83,3 %), asÃ­ que 80 % real exige un modelo calibrado justo ahÃ­; la calibraciÃ³n por mercado e historial se mide aparte (ver la entrada de calibraciÃ³n).

## 5-nov-2026 Â· PronÃ³stico destacado por valor esperado en fÃºtbol, NBA y tenis (servidor)

DecisiÃ³n del titular: el destacado deja de ser Â«la mayor probabilidad con cuota â‰¥ 1,40Â» y pasa a ser el mercado de mayor `probabilidad Ã— cuota de referencia` entre los que tienen cuota â‰¥ 1,20 y probabilidad â‰¥ 55 %; empate por mayor probabilidad; sin candidatos, `null`. Lo implementa `src/qf/api/destacado_valor.py` (puro, sin dependencias), usado por `partido_mercados.aplicar_acceso_web` (fÃºtbol), `tenis_publico.read_public_feed` (campo `destacado` por evento) y la copia `apps/nba/src/nba/api/destacado_valor.py` en `/nba/v1/partido/{id}/mercados` (campo `destacado`). Pruebas: `tests/test_destacado_valor.py` y `apps/nba/tests/v2/test_destacado_valor_nba.py`, con el dilema 1,20/75 % contra 1,80/70 % (gana 1,80: 1,26 > 0,90).

Por quÃ© importa saberlo: con cuota del modelo (1 Ã· prob) el score vale 1 en todos los mercados, asÃ­ que sin cuota de casa la regla equivale a Â«la mayor probabilidad que aÃºn paga 1,20Â» (â‰¤ 83,3 %); el valor esperado solo discrimina con cuota real. Se compara con redondeo a 9 decimales para que el ruido de coma flotante no decida empates. Se conservÃ³ la regla del 2-nov de que, con cuotas de casa en el partido, solo cuentan los mercados cotizados por una casa. El destacado es siempre uno de los 3 mercados gratis de la web. `RANGO_DESTACADO` pasa a (1,20, null).

Web adaptada en la misma rama: `featuredSportMarket` (NBA y tenis) ya no calcula, solo localiza el mercado que manda el servidor en `destacado` (si es una revisiÃ³n posterior al inicio, queda sin destacado en vez de sustituirse); `loadNbaMarkets`/`withNbaMarkets` conservan su id; el cliente aplica la misma regla (`bestByValue`) solo si el servidor no manda el campo (fuente antigua o mercados aÃºn sin cargar). El Â«destacado del dÃ­aÂ» (`ergonomic-views`) usa tambiÃ©n `bestByValue`. Textos Â«cuota de 1,40â€¦Â» sustituidos por la regla nueva y versiones `?v=destacado-valor-20261105` para saltar la cachÃ© de Cloudflare. El historial de NBA/tenis se calcula en vivo con el destacado vigente, asÃ­ que la regla nueva tambiÃ©n cambia lo que enseÃ±a de partidos pasados (ya ocurrÃ­a con el cambio del 2-nov). App Flutter adaptada (misma rama, base `origin/main`, app 1.1.0+7): `featured_rule.dart` (`bestByValue`) sustituye la banda 74â€“85 % / cuota 1,20â€“1,60 de `featuredPick` (detalle del partido), el Â«Destacado del dÃ­aÂ» de fÃºtbol (`live_home`, ahora solo entre pronÃ³sticos abiertos y sin tarjeta si nadie cumple la regla) y `featuredMarket` de NBA/tenis, que respeta el campo `destacado` del servidor (`SportEvent.serverFeatured/featuredId`) y, sin Ã©l, aplica la regla con la cuota del modelo. Texto `detailNoFeatured` actualizado en los 6 idiomas. Ojo con las ramas: la regla Â«cuota â‰¥ 1,40, sin tope de probabilidadÂ» (commit f8c9ffd1, app 1.0.0+3, 25-oct) vive solo en `nba/v13-disponibilidad` y NUNCA llegÃ³ a `main`, que conserva la banda 74â€“85 %; esta rama parte de `main`, asÃ­ que sustituye la banda y deja sin efecto esa rama en este punto. No se subiÃ³ el cÃ³digo de versiÃ³n ni se compilÃ³ un AAB (hacerlo al publicar). Pendiente: los destacados ya congelados en `web_destacado` (hashchain) no cambian; sin desplegar (ver DEPLOYS.md) ni probado en navegador contra la API real. Base: `origin/main` 0097b767, rama `futbol/destacado-valor-esperado`.

## 5-nov-2026 Â· PronÃ³sticos de jugador NBA en Â«PendienteÂ»: faltaba el id de la NBA, no los crÃ©ditos

Los 14 partidos del 4-nov liquidaban los mercados de equipo y ninguno de jugador. La razÃ³n no era de crÃ©ditos ni de la
web: el marcador de cdn de las 10:00 ET trajo `games: []` con la fecha anterior, el colector lo dio por hecho durante
20 h y solo buscaba ids de hoy, asÃ­ que sin id de la NBA no sabÃ­a quÃ© box score pedir. DecisiÃ³n: reintentar el marcador
cada 55 min (tope 4 por ventana) mientras falten ids de ayer u hoy, en vez de fiarse de una sola lectura. El mismo dÃ­a
se aÃ±adiÃ³ SofaScore como respaldo automÃ¡tico de los box scores de jugador (fuente `sofascore` del colector, solo
partidos recientes, solo aÃ±ade filas, la caja oficial manda), pero depende de que el scraper del VPS pase el bloqueo
de SofaScore, que hoy no lo hace con la NBA (403 en la lista de temporadas): el cdn sigue siendo la vÃ­a principal.
Pendiente de decisiÃ³n: 66 mercados de 5 jugadores ausentes del box score (Jalen Johnson, Josh Hart, Jayson Tatum,
Trey Murphy, Jaylin Williams) siguen sin resultado; `resolver()` deja pendiente lo que no ve y no lo marca nulo.

## 4-nov-2026 Â· Publicadas las correcciones NBA; acreditaciÃ³n prospectiva condicionada a datos reales

Orden expresa de publicar. PR #255 integrado con arnÃ©s remoto verde (NBA con PostgreSQL, fÃºtbol/API, frontend y tenis), main `a491f225`. API concurrente de mercados preservada desde `61ff260`; sus probabilidades/Ãºltimas cuotas por lado se integraron con los contratos corregidos. CI detectÃ³ fixtures con fechas UTC en lugar de ET al cruzar medianoche y una ruta temporal sin permisos; se corrigieron las pruebas sin debilitar la lÃ³gica de producciÃ³n.

Publicados Ãºnicamente `nba-motor:auditoria-a491f225` y `nba-api:auditoria-a491f225`, con respaldo, migraciÃ³n 0009, ensayo lector y rollback. Un ensayo previo detectÃ³ directorios Docker sin lectura; se reconstruyÃ³ sin cachÃ© antes de sustituir. Cuatro rutas pÃºblicas 200, 153 archivos de API iguales a main, cadena de 1.541 sellos Ã­ntegra. Cron 00:30 UTC: 2.2, cero errores y primer pronÃ³stico de equipo sellado.

La cohorte y tolerancias se registraron antes de activar. No se acredita calibraciÃ³n con cero resultados ni se mezclan los de 2.0/2.1. Seguimiento por versiÃ³n activo; la candidata hÃ­brida permanece bloqueada. El artefacto actual vence el 7-nov-2026 13:18 CDMX y debe renovarse en local. Registro/rollback: DEPLOYS.md; evidencia y lÃ­mites: docs/nba_auditoria_correcciones.md.

## 4-nov-2026 Â· AuditorÃ­a NBA: correcciones y evidencia, promociÃ³n pendiente

La autorizaciÃ³n posterior del titular permite corregir el cÃ³digo auditado. Rama `codex/nba-auditoria-20261104`, sobre main vigente, preservando el checkout antiguo y la evidencia original. Las guardias temporales incluyen la recepciÃ³n del original: publicar un PDF antes del corte no prueba que el sistema lo hubiera recibido entonces. No se alteran filas inmutables para fingir esa disponibilidad.

El candidato 2.2 proyecta posesiones e infiere desde ratings congelados; no aprende resultados en el VPS. La ley separa regulaciÃ³n y OT y usa una CDF comÃºn para masas y cuantiles. Artefactos futuros/del dÃ­a objetivo/caducados se rechazan: publicar exige renovaciÃ³n local versionada, no entrenamiento en producciÃ³n. La web ya no afirma calibraciÃ³n sin evidencia y presenta versiÃ³n y log-loss en seis idiomas.

ValidaciÃ³n: 1.224 pruebas NBA aprobadas, 18 omitidas (17 de entrega legacy sin DSN especÃ­fico y un privilegio Windows); 94 regresiones finales y 4 pruebas nuevas de entrenamiento aprobadas. EvaluaciÃ³n retrospectiva de equipo: 1.235 partidos, Brier 0,20550, log-loss 0,59795, sin acreditar al hÃ­brido ni disponibilidad histÃ³rica original. SerializaciÃ³n 14,418 â†’ 0,0751 s. CI NBA incorpora PostgreSQL.

Se autorizÃ³ expresamente exportar cajas de jugadores mediante SELECT. La candidata de impacto de regulaciÃ³n sin RAPM empeorÃ³ Brier (0,21061 vs 0,20568; IC95 Î” positivo) y no se activa. Tampoco se traslada el impacto antiguo de finales a regulaciÃ³n sin validaciÃ³n. El motor conserva el nÃºcleo y exige evidencia para habilitar una mezcla. La confirmaciÃ³n posterior en 43 partidos de playoffs (Brier 0,20506) es descriptiva y no sirviÃ³ para elegir variante. 359 pruebas v2 con PostgreSQL aprobadas tras la puerta.

Ãšltima revalidaciÃ³n: 55/55 aprobadas, cero omitidas, incluyendo estrÃ©s completo, SQL PIT con equipos/fechas filtrados antes de resolver versiones, artefactos y API que identifica automÃ¡ticamente la versiÃ³n. El PostgreSQL desechable se detiene al terminar.

Sin despliegue, migraciones ni entrenamiento en VPS. PublicaciÃ³n del nÃºcleo, renovaciÃ³n local y certificaciÃ³n prospectiva pendientes. Detalle y vuelta atrÃ¡s: `docs/nba_auditoria_correcciones.md`; auditorÃ­a original conservada en `docs/nba_auditoria_reporte.md`.

## 3-nov-2026 Â· Las estadÃ­sticas de equipos de NBA las publica el servidor (API v2), no el navegador
La web resumÃ­a rÃ©cord, forma, cara a cara y clasificaciÃ³n en el navegador con ~26 peticiones de cartelera; solo veÃ­a desde el 20-oct (sin temporada pasada, cara a cara de dos semanas). **DecisiÃ³n:** `GET /nba/v1/partido/{id}/estadisticas` (`apps/nba/src/nba/api/estadisticas.py`, funciÃ³n pura + una consulta de solo lectura) devuelve el mismo contrato que ya consumÃ­a la web, calculado desde `nba.dato` (`puntos`, periodo 0, fase `final`, fuente por prioridad). **Reglas:** solo temporada regular (tabla `REGULAR` por temporada; sin pretemporada, play-in ni playoffs; una temporada sin fila usa 15-oct â†’ 13-abr y hay que aÃ±adirla antes de que empiece) y solo marcadores de fechas ANTERIORES a la del partido (un equipo no juega dos veces el mismo dÃ­a, asÃ­ que la fecha ET basta y no depende de la hora de inicio, que las temporadas viejas no tienen). Incluye `last_season` (temporada anterior completa) y un cara a cara de hasta 10 partidos de varias temporadas. Un partido de pretemporada responde 404 `sin_estadisticas` (traducido a los 6 idiomas en `static/i18n.json`). **Web:** `loadNba` pide solo 9 dÃ­as de cartelera (âˆ’4â€¦+4) y `loadNbaStats` pide el endpoint al abrir una pestaÃ±a de estadÃ­sticas; se borrÃ³ el cÃ¡lculo local. **Verificado contra la base real** (contenedor temporal de solo lectura con el rol `nba_api`): 52 partidos de 4 dÃ­as, todos 200, 0,11 s de media; cada equipo con 82 partidos de la temporada pasada (dedupe y filtro de regular correctos); estreno del 20-oct sin marcadores previos. **No desplegado:** exige reconstruir `nba-api` y la imagen del frontend (ver DEPLOYS.md); la ficha mostrarÃ¡ Â«TodavÃ­a no hay estadÃ­sticasÂ» hasta que el contenedor `nba-api` lleve el endpoint.

## 3-nov-2026 Â· La cartelera de NBA de la web lee la API v2 y explica cuÃ¡ndo llega el pronÃ³stico
Al retirarse la v1 de NBA (3-nov, 18:05 UTC) `/nba/api/data` pasÃ³ a redirigir (302) a `/nba/v2/` y la web (`sports-data.js`) y la app (`sports_feed.dart`) se quedaron sin fuente: Â«No se pudo cargar la fuenteÂ» y Â«Sin eventos este dÃ­aÂ». **DecisiÃ³n del titular:** solo v2; los pronÃ³sticos que la v1 ya habÃ­a publicado (hasta el 2-nov) no se recuperan en la web. `loadSport('nba')` pide `/nba/v1/cartelera?fecha=` desde el estreno de la temporada (20-oct, tope de 21 dÃ­as atrÃ¡s) hasta 4 dÃ­as adelante, y conserva los partidos sin pronÃ³stico: el pronÃ³stico ganador solo se muestra si viene sellado antes del inicio. Las estadÃ­sticas (rÃ©cord, forma, cara a cara, clasificaciÃ³n, descanso) se resumen en el navegador con los marcadores finales de la propia API, sin pretemporada y sin temporada pasada; el feed `nba_stats.json` no sirve porque se genera de las cohortes v1 congeladas. Tarjeta Â«CuÃ¡ndo se agrega el pronÃ³sticoÂ» en la ficha (hora de `sello_previsto`, 60 min antes del saque; distingue pendiente, sellado y sin pronÃ³stico previo, y nunca presenta uno a posteriori). **Pendiente:** la app mÃ³vil sigue leyendo `/nba/api/data`; el feed de estadÃ­sticas v2 en servidor; todavÃ­a no se despliega (rama `web/nba-cartelera-v2`, sin commit).


## 3-nov-2026 Â· Correcciones de auditorÃ­a: la evidencia previa decide el historial

Se guarda el destacado en la predicciÃ³n inmutable y se incluye en su sello; una fila reconstruida despuÃ©s del resultado deja de contar como pronÃ³stico publicado. Los lotes anteriores omiten el campo nuevo para conservar su forma. La migraciÃ³n 102 propaga capturas previas dentro de su transacciÃ³n, conserva su recepciÃ³n y aparta tiros incoherentes con copia Ã­ntegra en cuarentena; ensayo en Postgres aislado aprobado.

La nueva comparaciÃ³n A0/DC con la misma admisiÃ³n de xG reduce la diferencia a âˆ’0,001246 de log-loss en 5.541 partidos (IC95 cruza cero); en 475 de seguimiento A0 empeora +0,000304. No se promueve. Conteos sin simultÃ¡neos mantienen su orden frente a la media de liga. El nuevo A4 construyÃ³ 49.933 tramos de 7.138 partidos; sigue condicionado al once reconstruido y no demuestra mejora de acierto. La ausencia de evidencia no se convierte en parÃ¡metros de producciÃ³n. Suite corregida: 1.756 aprobadas, 122 omitidas. Detalle: `docs/correcciones_futbol_20261103.md`.

## 2-nov-2026 Â· Los escudos de una tarjeta terminada los manda el servidor, no la agenda
Al ver las tarjetas de fÃºtbol terminadas (PR #237) salÃ­an las iniciales en vez del escudo. **Causa:** los partidos terminados no estÃ¡n en la agenda del dÃ­a, que es de donde las tarjetas prÃ³ximas toman el escudo. **DecisiÃ³n:** que `destacados_resueltos` devuelva el escudo de cada equipo con la misma funciÃ³n que usa la agenda (`fichas.escudo`) en vez de buscar la ficha de cada partido desde el navegador (una peticiÃ³n por tarjeta) o de derivar la URL en el frontend (duplicarÃ­a la regla de dÃ³nde estÃ¡ cada imagen). Sin escudo descargado queda `None` y se mantienen las iniciales: no se inventa ninguna imagen.

## 2-nov-2026 Â· El destacado de la web se elige con la cuota de una casa, no con 1 Ã· probabilidad
El titular preguntÃ³ por quÃ© la tabla decÃ­a Â«Del modeloÂ» y pidiÃ³ dos cosas: que cada cuota diga de quÃ© casa es y que el destacado se elija con la cuota real. **DecisiÃ³n:** `partido_mercados.cuotas_casas` toma, de `odds_snapshots` (PropLine), la mejor cuota entre las casas de los suscriptores (`settings.soft_books`; Pinnacle y exchanges no son casas donde apostar) hasta el saque y con menos de 6 h, la misma regla de la escalera. **Por quÃ© Â«solo lo que cotiza una casaÂ» cuando el partido tiene cuotas:** el precio del modelo es una cuota justa sin margen; dejarlo competir con precios de casa (siempre algo menores) favorecÃ­a justo los mercados que ninguna casa cotiza (gana a cero, 1.Âª mitad). Sin ninguna cuota de casa en el partido (antes del 23-oct, liga sin PropLine) se conserva la del modelo y se etiqueta Â«Del modeloÂ». **Historial reproducible:** la cuota del partido terminado es la Ãºltima anterior al saque, asÃ­ que no cambia con el tiempo; `ref_price`/`ref_book` solo se rellenan si la cuota es de una casa. Medido en producciÃ³n (solo lectura): 213 destacados desde el 26-oct, 209 con casa (Bovada 115, Heritage 39, Jazz Sports 14â€¦), 70,4 % de acierto con la probabilidad media del modelo en 71,6 %; 2,8 s en recalcular todo (cachÃ© de 10 min). **A vigilar:** Bovada gana casi siempre por precio y es una casa que muchos suscriptores no pueden usar; si el titular quiere restringir las casas del destacado, es `settings.soft_books`.

## 2-nov-2026 Â· Los partidos de fÃºtbol terminados salen como tarjeta: el motivo era la fuente de la lista, no los datos
El titular preguntÃ³ por quÃ© no aparecÃ­an ni los terminados de hoy. **Causa:** la lista de tarjetas de fÃºtbol solo salÃ­a de los picks Â«prÃ³ximosÂ» (y de pago) de la portada; el servidor manda como prÃ³ximos Ãºnicamente los que no han empezado, asÃ­ que al empezar el partido su tarjeta desaparecÃ­a y quedaba solo en el panel de resultados (NBA y tenis salen de otra fuente que sÃ­ incluye terminados). **DecisiÃ³n:** construir las tarjetas terminadas desde el destacado resuelto de cada partido (`/markets/destacados`, ya cargado para el historial) en vez de pedir la ficha de cada uno o ampliar el payload de la portada; el destacado trae marcador y resultado, y no suma a Â«PublicadosÂ» porque no es un pick sellado. Probado con la respuesta real de producciÃ³n antes de desplegar.

## 2-nov-2026 Â· El destacado de la web sale de todas las opciones y `main` vuelve a ser el frontend de producciÃ³n
Orden del titular: resolver el aviso de que `main` no coincidÃ­a con producciÃ³n y que la tarjeta de fÃºtbol use todos los mercados y diga en la fecha si acertÃ³ o fallÃ³. **Por quÃ© la causa era una rama sin fusionar:** `web/destacado-en-tarjeta` se desplegÃ³ el 30-oct pero nunca se subiÃ³ a GitHub; fusionarla recuperÃ³ el frontend real y, de paso, el pie de pÃ¡gina y el estado AcertÃ³/FallÃ³ bajo el destacado que `main` tenÃ­a y producciÃ³n no. **Por quÃ© opciones complementarias solo en la web:** `filas_goles` listaba el lado mÃ¡s probable de cada mercado (la lista de la app), de modo que Â«Menos de 1,5Â» o los otros resultados del 1X2 no podÃ­an ser nunca el destacado; aÃ±adirlas en `construir(web=True)` cumple Â«todos los mercadosÂ» sin cambiar la lista ni los conteos de la app. CÃ³rners, tarjetas y 1.Âª mitad siguen con sus lÃ­neas validadas histÃ³ricamente. Efecto colateral: los destacados del historial pÃºblico se recalculan.

## 2-nov-2026 Â· Destacado de la web sin tope: se aplicÃ³ sobre el frontend real de producciÃ³n, no sobre el de main
Orden del titular: cuota mÃ­nima 1,40 y sin tope (antes 1,40-1,80). **Por quÃ© un parche archivo a archivo:** la comparaciÃ³n con el contenedor mostrÃ³ que el frontend en producciÃ³n lleva cambios del 30-oct (`app.js`, `ergonomic-views.js`) que `main` no tiene; copiar los archivos de `main` los habrÃ­a revertido. Se aplicÃ³ el diff del PR sobre las copias del contenedor (sin ambigÃ¼edad: una coincidencia por reemplazo) y se verificÃ³ por hash en el dominio real. El tope pasa a `None` (viaja como `null` en `rango`) en vez de infinito porque JSON no admite infinito.

## 2-nov-2026 Â· SharpAPI se captura como archivos y hacia adelante, no se carga en la base
El titular autorizÃ³ capturar SharpAPI para los mercados que PropLine no trae. **Por quÃ© asÃ­:** el plan gratuito no da histÃ³rico ni cierres y solo DraftKings y FanDuel con 60 s de retraso, de modo que solo sirve capturar a momentos fijos antes del saque (24 h, 6 h, 2 h, 60 min, 15 min); se guarda todo el catÃ¡logo prepartido del partido (â‰ˆ 1.500 filas, 58 mercados, 16 KB) porque cuesta lo mismo que filtrar y no se sabe aÃºn quÃ© mercados valdrÃ¡n. Siguen las convenciones del proyecto: originales como archivos, script con biblioteca estÃ¡ndar y cron del host (como `propline_captura.py`), sin tocar imÃ¡genes, base ni picks. Cargarlos en la base espera a tener semanas de datos y a ampliar el CHECK de `futbol.cuota_historica`.

## 2-nov-2026 Â· Cierre del rediseÃ±o de fÃºtbol: cuota 1,40, el once no mueve el 1X2 y producciÃ³n ya estaba alineada
Decisiones del titular: cuota mÃ­nima 1,40 hacia arriba y se acepta lo medido sobre A0 frente a Dixon-Coles (se queda Dixon-Coles). **Por quÃ© no hay cambios de cÃ³digo en los picks:** el mÃ³dulo de alta probabilidad ya toma el porcentaje de Pinnacle sin margen (desde el 5-oct) y es justo lo que 10.000 partidos con cuotas reales confirman como la fuente honesta; el motor propio promete 5-9 puntos de mÃ¡s y sustituirlo exigirÃ­a repetir la prueba histÃ³rica de `alta_prob_calibracion` sin ganancia esperable. F5 (A3-A7) se midiÃ³ con el once real: rotaciÃ³n y habituales ausentes tienen el signo esperado (âˆ’1,4 % de goles por titular cambiado; +1,9 % por cada habitual ausente del rival) pero el log-loss mejora â‰¤ 0,0012, y la fuerza del once no aporta. Con cuota â‰¥ 1,40 el techo honesto es â‰ˆ 65 % con una lÃ­nea y â‰ˆ 72-75 % eligiendo entre la escalera de lÃ­neas. Queda la mediciÃ³n semanal (`remedir_semana.py`) y dos decisiones del titular (tope de 1,80 del destacado web; capturar SharpAPI). Informe Â§14.

## 2-nov-2026 Â· Las cuotas histÃ³ricas se cargan en `futbol.cuota_historica`, no en `odds_snapshots`
El titular autorizÃ³ cargar el archivo de BetsAPI y el respaldo de API-Football. **Por quÃ© una tabla aparte:** `odds_snapshots` es inmutable y varias lecturas no filtran por fuente (`api/main.py`, `daily.py`, `clv._closing_prices`, `quote_coverage`); cuotas retroactivas con `captured_at` ficticio habrÃ­an alterado CLV y pantallas ya medidos, y un error de carga no se puede deshacer allÃ­. La tabla nueva es igual de inmutable, guarda solo apertura/T-60/cierre (1,03 M filas, 351 MB; los 17 M de cambios de precio siguen en el VPS) y marca `retroactiva`. Ensayada en un esquema aislado, cargada en una transacciÃ³n, `odds_snapshots` intacta. De paso, la mezcla casa + motor se validÃ³ fuera de muestra y se redujo a hÃ¡ndicap y goles de la 1.Âª parte: en cÃ³rners y hÃ¡ndicap total no aporta.

## 1-nov-2026 Â· Con 10.000 partidos de cuotas de bet365 la casa sigue siendo la fuente honesta y el motor solo ayuda en hÃ¡ndicap, cÃ³rners y 1.Âª parte
Se analizÃ³ en local (sin tocar la base) el archivo de BetsAPI del VPS: 9 ligas, 6.944 partidos con modelo, cuotas a T-60 y al cierre. **Por quÃ©:** con una muestra 50 veces mayor que la de PropLine (150 partidos) el resultado se confirma: bet365 sin margen cumple o es conservador (mejor 10 % del dÃ­a 70â€“72 %) y el motor propio promete 8 puntos de mÃ¡s; su aporte Ãºtil es una mezcla de â‰ˆ 30 % solo en mercados con menos liquidez (hÃ¡ndicap, cÃ³rners, 1.Âª parte), con ganancias de Brier de 0,0003â€“0,003. Un error mÃ­o (el Â«pierdeÂ» del hÃ¡ndicap del motor estaba mal calculado) se encontrÃ³ porque el motor salÃ­a 20 puntos por encima de la realidad en hÃ¡ndicap; se corrigiÃ³ y se aÃ±adiÃ³ prueba. Las lecturas en vivo hicieron medibles los cÃ³rners en el minuto 65-70 (â‰ˆ 53 %, la casa ya precia que el favorito pierda) y la carrera a X cÃ³rners. Las fichas de bet365 NO traen todos los mercados de las listas (faltan descanso/final, goleadores, primer equipo en marcar, pases, faltas). Informe Â§13.

## 1-nov-2026 Â· Donde Pinnacle no cotiza, la mediana de las demÃ¡s casas
DecisiÃ³n del titular: usar las demÃ¡s casas de PropLine en los mercados que Pinnacle no cotiza. **Por quÃ© la mediana y no una casa:** en estas ligas, a una o dos horas del saque, cada casa comÃºn tiene el mismo Brier que Pinnacle en las opciones compartidas (diferencia < 0,0007) y cumple lo anunciado en el tramo 60â€“80 %; la mediana no depende de que una casa concreta cotice o se equivoque. Sube la cobertura del mercado del 78â€“80 % al 99â€“99,5 % de las opciones con cuota â‰¥ 1,28 sin perder honestidad (cierre: anuncia 74,8 %, acierta 74,7 %). El motor queda para el â‰ˆ 1 % que no cotiza nadie. De paso se corrigiÃ³ el emparejamiento del hÃ¡ndicap de Pinnacle (local L con visitante âˆ’L). Informe Â§12.

## 1-nov-2026 Â· Con cuota real â‰¥ 1,28 la probabilidad publicada debe ser la de Pinnacle, no la del motor
Medido con las cuotas reales de PropLine (23-oct â†’ 1-nov, 128 partidos a T-60, 150 al cierre). **Por quÃ©:** exigir cuota â‰¥ 1,28 a una opciÃ³n que el motor ve por encima de 74 % selecciona justo los casos en que el motor discrepa del mercado, y en ellos acierta lo que dice Pinnacle (motor 54 %, Pinnacle 46 %, real 46â€“47 %). Elegir entre muchas lÃ­neas con el motor infla lo anunciado 5â€“8 puntos; Pinnacle sin margen cumple lo anunciado (cierre 74,7 % frente a 74,4 %). El motor queda para mercados que Pinnacle no cotiza, con el tope de 74,4 %. Muestra corta (Â±8 puntos): remedir cada semana. Informe Â§12.

## 1-nov-2026 Â· Mercados del titular: la probabilidad alta honesta estÃ¡ en mercados Â«aburridosÂ», no en los populares
Se modelaron y midieron los 37 mercados de las dos listas del titular con las mismas distribuciones del rediseÃ±o (matriz de A0 o del mercado invertido, mitades por f1 de liga, Yip, Dawson, props por jugador) y la cuota mÃ­nima 1,28. **Por quÃ© importa:** por encima de â‰ˆ 74 % de probabilidad la cuota cae bajo 1,28, asÃ­ que el techo honesto con cuota publicable es â‰ˆ 75â€“80 %, y lo alcanzan favorito marca, 2.Âª parte mÃ¡s de 0,5, mÃ¡s de 1,5, doble del favorito, primer equipo en marcar y cÃ³rners mÃ¡s de 7,5; los mercados populares (Lista 2) casi todos quedan bajo 60 %. Tres afirmaciones de la Lista 1 no se sostienen (2.Âª mitad con mÃ¡s goles 45 %, ambos marcan NO 46 %, AH de cÃ³rners 63 %). Los props de jugador crudos prometen de mÃ¡s y se recalibran con temporadas anteriores; los pases son la excepciÃ³n (deriva). Informe Â§10â€“11.

## 1-nov-2026 Â· Retirada completa de las fuentes antiguas en un solo PR (`retirar/fuentes-todo`)

DecisiÃ³n del titular: hacerlo todo de una vez en un PR nuevo, y fusionar y desplegar al final. Lo que se aÃ±ade a las fases 1-2c: las tres piezas que quedaban enganchadas, separando siempre lo vivo de lo retirable. `sofascore_alineaciones` y `sofascore_partidos` mezclaban la lectura del archivo de Apify con las funciones que escriben bajas y once (`emparejar`, `aplicar`, `titulares`, `bajas`) y que sigue usando SportsAPIPro: esas pasan a `sofascore_carga.py` y el resto se borra. `history_fd.py` mezclaba el cargador de CSV de football-data con `insertar_cierre` (lo usa `cierres_odds_api`) y `_parse_date` (lo usa `early_vs_close`): se extraen y el cargador se borra. El chequeo de frescura del xG ya no lee los assets de worldfootballR.

Descanso: `db/093` hace que `v_descanso_equipo` use `calendario_equipo` hasta su Ãºltima carga y los partidos terminados de `matches` despuÃ©s; antes la vista sobrestimaba el descanso 8,2 dÃ­as de media. Verificado en un esquema aislado con partidos antes y despuÃ©s del corte. LÃ­mite declarado: copas domÃ©sticas y selecciones posteriores al 22-oct no estÃ¡n.

AdemÃ¡s, la prueba de tenis `test_shadow_paid_path_uses_post_receipt_time_and_preseals` dependÃ­a del mes real (parcheaba `shadow.now`, pero `Capture` usa su propio reloj): desde el 1-nov fallaba en `main` limpio. Se fija el reloj de `Capture` (mismo criterio que #64).

## 1-nov-2026 Â· Las fuentes retiradas se quitan del cÃ³digo por fases, no de golpe

DecisiÃ³n del titular: retirar API-Football, Apify, PitchAPI, BetsAPI, worldfootballR/FBref, football-data y soccerway/365scores conservando los datos ya cargados. Por quÃ© por fases: el grafo de imports mostrÃ³ que `api_football.py` no es solo un cliente, tambiÃ©n aloja `record_health`, que usan 20 mÃ³dulos (PropLine, FotMob y SportsAPIPro incluidos), y que football-data sostiene la base estadÃ­stica, los cierres de 1X2 y 24 archivos de `src`. Borrarlos de golpe habrÃ­a roto jobs activos sin avisar.

Fase 1 (esta rama): solo lo que no tiene importadores ni cron activo: PitchAPI completo con su panel, `calendario_equipos`, `injuries`, los dos puentes AFâ†”FotMob, el descargador de BetsAPI y 6 pruebas. Las bajas siguen entrando por FotMob y SportsAPIPro. Los datos y migraciones no se tocan; el panel `/control/respaldo` desaparece y la clave de PitchAPI ya estaba vacÃ­a en `pitchapi_settings`. Vuelta atrÃ¡s: `git revert` del commit de la rama (el cÃ³digo vive tambiÃ©n en `e097691`). Lo que queda y por quÃ© estÃ¡ en `harness/tareas.md`.

## 2026-11-02 â€” RediseÃ±o NBA, Sprint 0 (base `nba_datos`)

- DecisiÃ³n: `nba.dato_a_las(corte)` es el Ãºnico camino de lectura del motor y cada mÃ©trica declara su `resolucion`: `prioridad` (hechos Ãºnicos; gana la mejor fuente) o `por_fuente` (disponibilidad y proyecciones, que cambian cada hora; una fila por fuente, la mÃ¡s reciente visible). Sin esto, un parte oficial viejo taparÃ­a a un dato mÃ¡s nuevo de otra fuente.
- DecisiÃ³n: las tablas de evidencia rechazan UPDATE/DELETE/TRUNCATE con disparadores por sentencia (fallan incluso con `WHERE false` y con `TRUNCATE ... CASCADE`), para que ningÃºn "arreglo rÃ¡pido" pase por filas vacÃ­as.
- DecisiÃ³n: la huella de cada migraciÃ³n ignora CRLF/LF; en Windows y en el VPS el mismo archivo debe dar la misma huella.
- DecisiÃ³n: el margen de las cuotas no se guarda (vista `nba.cuota_margen`) y el mÃ©todo de quitado de margen queda en `nba.pronostico.version_modelo`.
- Pendiente: desplegar `nba-db` en el VPS con confirmaciÃ³n; el compose no se probÃ³ con Docker (no hay Docker en este PC).

## 2026-11-02 â€” RediseÃ±o NBA, Sprint 1a (carga y adaptadores)

- DecisiÃ³n: `guardar_datos(..., solo_cambios=True)` no repite una fila si el Ãºltimo valor visible de esa fuente y clave es idÃ©ntico; `nba.dato_a_las` ya devuelve ese valor hasta que cambie, asÃ­ que guardar cada hora lo mismo solo gastarÃ­a espacio.
- DecisiÃ³n: la identidad nunca fusiona por duda. Un nombre normalizado igual solo crea alias si hay UN candidato canÃ³nico que aÃºn no tiene fila de esa fuente; un segundo id de la misma fuente con el mismo nombre es otra persona.
- DecisiÃ³n: de ESPN lesiones solo existe la lista de quienes figuran; quien deja de figurar recibe `sin_reporte` (no Â«disponibleÂ»), porque la ausencia de reporte no prueba que juegue.
- DecisiÃ³n: los adaptadores no hacen red; reciben `obtener(url)`. Un error o un 403 deja una captura `ok = false` y ningÃºn dato imputado; los minutos nulos de Rotowire no se rellenan.
- Hallazgo: ESPN omite `athlete.id` en las lesiones; el id se saca del enlace pÃºblico del jugador. Rotowire usa los tricodes oficiales; ESPN usa GS/NO/NY/SA/UTAH/WSH.
- Pendiente: S1b y S1c; nada de S1 estÃ¡ desplegado todavÃ­a.

## 2026-11-02 â€” Rotowire/ESPN a `nba_datos` (Sprint 1c)

- DecisiÃ³n: Rotowire entrega gratis los minutos proyectados solo del visitante; el endpoint del local responde Â«debes ser suscriptorÂ». No se paga ni se rodea: se piden solo los visitantes y el aviso de pago queda como captura fallida con su texto.
- DecisiÃ³n: el colector prueba siempre la peticiÃ³n directa (gratis) y usa ZenRows solo ante 403/429/503 y con tope diario (30 crÃ©ditos); hoy ni Rotowire desde el VPS ni la prueba local necesitaron pago.
- DecisiÃ³n: ESPN se procesa en lotes de 200 recibos y el estado (`estado_espn.json`) avanza tras confirmar cada lote; un fallo a mitad no pierde el avance ni repite lo ya cargado.
- Hallazgo: en pretemporada ESPN trae rivales que no son de la NBA (p. ej. Â«LONÂ»); esos partidos se omiten en lugar de abortar la carga.
- Hallazgo: `docker exec` sin `-i` no pasa la entrada estÃ¡ndar, y un `pg_restore -l` asÃ­ falla con Â«input file is too shortÂ»; la prueba de restauraciÃ³n usa `-i`.
- Pendiente: ninguna captura es de pago salvo el respaldo; falta programar la copia fuera del VPS en el PC del titular y S1b.

## 2026-11-02 â€” Parte oficial y final del partido (Sprint 1b-A)

- DecisiÃ³n: un juego es Ãºnico por (fecha ET, local, visitante). Una misma fuente puede traer ids distintos del mismo juego (el PDF no trae id y se usa uno sintÃ©tico; cdn trae el real), asÃ­ que el alias se decide por esa tupla y los datos siempre se escriben bajo el canÃ³nico mÃ¡s antiguo.
- DecisiÃ³n: el id real de la NBA se reconoce por su forma (10 dÃ­gitos); los ids sintÃ©ticos del PDF no cuentan.
- DecisiÃ³n: el presupuesto de Scrapfly se mide por dÃ­a UTC con tope 25, y un archivo se reintenta como mucho dos veces (en la prueba real 14 de 30 peticiones a cdn fallaron y se cobraron).
- Hallazgo: el CDN de los PDF responde 403 (no 404) cuando el PDF de esa hora aÃºn no existe; desde el VPS responde igual que desde el PC, asÃ­ que no hace falta proxy.
- Error mÃ­o: probÃ© la identidad con fixtures donde el PDF no existÃ­a y no vi el choque entre ids sintÃ©tico y real hasta el despliegue; quedaron 15 canÃ³nicos duplicados inertes (la evidencia no se borra).

## 2026-11-02 â€” Cuotas de PropLine (Sprint 1b-B)

- DecisiÃ³n: el contrato de una lÃ­nea principal NO lleva el punto (la lÃ­nea se mueve y es un valor); el de una alternativa SÃ (cada punto es otro contrato). AsÃ­ `cuota_cierre` da la lÃ­nea principal al cierre.
- DecisiÃ³n: solo se guarda una cuota cuando cambia el precio o la lÃ­nea (compara contra el Ãºltimo valor de la misma fase), pero la primera de cada fase se guarda siempre; asÃ­ el primer precio dentro de la Ãºltima hora (el cierre) existe aunque no se haya movido.
- DecisiÃ³n: casas = Pinnacle (referencia afilada), DraftKings, FanDuel y BetMGM; los Â«milestoneÂ» se omiten porque derivan de las alternativas y multiplican las filas.
- Hallazgo: en PropLine los totales de equipo vienen como mercado `totals` con el campo `team`; se guardan como `team_totals` con el equipo como entidad.
- Hallazgo: el id de jugador de PropLine (`nba:NNNN`) coincide con el `personId` de cdn.nba.com, asÃ­ que las cuotas se unen a box scores sin cruzar nombres.
- VerificaciÃ³n: mÃ¡rgenes de Pinnacle 2,6-3,8 % en mercados de equipo y â‰ˆ 7 % en props, coherentes con la literatura (fichas 21-23).

## 2026-11-02 â€” Cuotas histÃ³ricas (Sprint 1b-C)

- DecisiÃ³n: se reutilizan los archivos de cuotas que ya existÃ­an (bet365 de BetsAPI, props y moneyline de The Odds API) en lugar de comprar un backfill; el instante de cada fila es el de la casa y la adquisiciÃ³n va en la captura `historico`.
- DecisiÃ³n: el margen se calcula por contrato, no por lÃ­nea (en un hÃ¡ndicap los dos lados tienen lÃ­neas opuestas).
- DecisiÃ³n: en el histÃ³rico de props la lÃ­nea forma parte del contrato porque un mismo jugador, casa y foto trae varias lÃ­neas.
- Error mÃ­o: la vista `cuota_margen` de la migraciÃ³n 0004 estaba mal para hÃ¡ndicaps y solo se vio con datos reales; la corrige la 0007. LecciÃ³n: probar las vistas con datos reales de cada mercado antes de dar un sprint por cerrado.
- Medida: 3,25 M de filas histÃ³ricas cargadas en â‰ˆ 7 min; la base ocupa â‰ˆ 290 bytes por cuota con Ã­ndices.

## 2026-11-02 â€” Cajas y partes histÃ³ricos (Sprint 1b-D)

- DecisiÃ³n: las cajas histÃ³ricas se cargan en bloque (`guardar_datos_lote`, sin comparar con otras fuentes ni con el valor anterior) porque no hay solape en el tiempo con las capturas hacia adelante; los partes sÃ­ van con Â«solo cambiosÂ» y en orden cronolÃ³gico.
- DecisiÃ³n: `recibido_en` de la caja final es la adquisiciÃ³n del archivo y `pit = reconstruido`; las consultas histÃ³ricas filtran por fecha de juego. Los partes usan la hora del parte.
- Medida: 2,7 M de filas de caja en â‰ˆ 6 min y 657 mil filas de partes en â‰ˆ 8 min (con Â«solo cambiosÂ» quedan 150 mil); â‰ˆ 300 bytes por fila con Ã­ndices.
- Pendiente: 113 jugadores ambiguos (nombre repetido sin equipo como pista) y la uniÃ³n entre ids de ESPN/Rotowire y los de la NBA depende de ello.

## 2026-11-02 â€” Sprint 2: disponibilidad y minutos

- DecisiÃ³n: la probabilidad de jugar sale de medir los partes contra quiÃ©n jugÃ³ (no de una convenciÃ³n). Mi convenciÃ³n inicial era peor (Brier 0,0289 frente a 0,0266 de la tabla medida) y los partes cambian de significado con los aÃ±os (Probable pasÃ³ de 93 % a 71 %), asÃ­ que la tabla se vuelve a medir cada temporada.
- DecisiÃ³n: el decaimiento de los minutos se eligiÃ³ con 2023-24 y 2024-25 (0,70); con el 0,90 que puse al principio el modelo solo igualaba a la media de 5 partidos. La incertidumbre sale de residuos por tramo de minutos esperados, no de las muestras del historial (daban 74,7 % de cobertura en el intervalo del 80 %).
- Hallazgo: quien no figura en la caja cuenta como que no jugÃ³; si se excluyen esos casos Â«QuestionableÂ» parece jugar el 80 %, cuando en realidad es â‰ˆ 43 %. Sesgo de selecciÃ³n que hay que evitar en cualquier evaluaciÃ³n de disponibilidad.
- LÃ­mite: Available (84 %) y Â«sin parteÂ» (84 %) mezclan titulares y fondo de plantilla; falta condicionar al rol.

## 2026-11-02 â€” Sprint 3: nÃºcleo del marcador y mercados de equipo

- Resultado honesto: un nÃºcleo solo de ratings de equipo queda calibrado pero NO aporta informaciÃ³n al cierre de bet365 (peso de mezcla 0,03 contra 1,03 de la lÃ­nea; RMSE 14,49 frente a 14,04). Coincide con lo que ya decÃ­a la calibraciÃ³n de la v1.5; no se intentÃ³ forzar la mÃ©trica con ajustes sobre la prueba.
- DecisiÃ³n: el nivel de liga se actualiza mÃ¡s rÃ¡pido (0,01) porque la anotaciÃ³n sube cada temporada; con 0,002 el total iba retrasado.
- Hallazgo: jugar en la noche siguiente cuesta â‰ˆ 2,8 puntos de margen por equipo (3,5 errores estÃ¡ndar) y no mueve el total. Se mide en el ajuste y se fija antes de mirar la prueba.
- DecisiÃ³n: coherencia entre mercados por construcciÃ³n (una sola muestra simulada por partido), no por reconciliaciÃ³n posterior.
- Siguiente palanca: jugadores esperados dentro del rating de equipo (lo que mueve una lÃ­nea es quiÃ©n juega).

## 2026-11-02 â€” Sprint 3b: jugadores dentro del nÃºcleo

- DecisiÃ³n: el nÃºcleo v2 promedia el rating de equipo con el de jugadores (margen y total); solo jugadores empeora el total (19,46 frente a 19,12).
- Hallazgo: el tope no son los minutos esperados. Con los minutos reales del partido el error del margen solo baja a 14,30 (mercado 14,04); lo que falta es saber mÃ¡s de cada jugador, no adivinar quiÃ©n juega.
- DecisiÃ³n: la probabilidad de jugar sin parte se condiciona al rol (53 % bajo 15 minutos esperados, 88 % entre 15 y 25, 98 % con 25 o mÃ¡s); el 84 % global mezclaba titulares seguros con fondo de plantilla.
- DecisiÃ³n: el equipo de cada jugador en cada partido es un dato propio (`equipo_del_jugador`, migraciÃ³n 0008); no se deduce de forma fiable despuÃ©s.

## 2026-11-02 â€” Sprint 4: props de jugador

- DecisiÃ³n: los props se valoran condicionados a jugar (las casas anulan la apuesta si no juega); la incertidumbre de minutos entra como mezcla sobre muestras de minutos, no como una cola aparte.
- Hallazgo: la cobertura de conteos bajos no se mide con el PIT de punto medio (88 % falso en triples); se usa el PIT aleatorizado, que es uniforme si la distribuciÃ³n estÃ¡ calibrada.
- Hallazgo: la cobertura del 80 % pasÃ³ de 73 % (v1.5) a â‰ˆ 81 % en las cuatro estadÃ­sticas sin reajustar nada contra el mercado.
- LÃ­mite: sin contexto del partido, la probabilidad de superar la lÃ­nea apenas discrimina (pendientes 0,09-0,61).

## 2026-11-02 â€” Sprint 5: referencia, evaluaciÃ³n Ãºnica, sellado y G-fuga

- DecisiÃ³n: el mÃ©todo de quitado de margen es proporcional; Shin y potencia ganan unas diezmilÃ©simas en favoritos fuertes pero no significativas, y el mÃ©todo queda escrito en `version_modelo` (no en la cuota).
- Hallazgo: la implementaciÃ³n independiente de G-fuga hallÃ³ un error real del motor (no aplicaba el arrastre de temporada al primer partido de una temporada nueva, â‰ˆ 2,3 puntos de diferencia). Una compuerta de reproducibilidad sola no lo habrÃ­a visto; hace falta compararla con un cÃ¡lculo hecho por otro camino.
- DecisiÃ³n: las cajas histÃ³ricas se aceptan por fecha del partido (su `recibido_en` es la fecha de adquisiciÃ³n del archivo), supuesto escrito en `pit.py`; el motor y el sellado exigen que el corte ya haya pasado.
- LÃ­mite: G-fuga cubre solo el motor de equipo; jugadores y props se enlazan en el Sprint 6.

## 2026-11-03 â€” Sprint 6: API de lectura y web NBA

- DecisiÃ³n: la distribuciÃ³n sellada guarda 199 cuantiles (pasos de 0,5 %) para que la API calcule la probabilidad de cualquier lÃ­nea sin resimular; es la misma informaciÃ³n que ya se sellaba, solo mÃ¡s fina (aÃºn no habÃ­a nada sellado en producciÃ³n).
- DecisiÃ³n: la API no manda texto visible, solo cÃ³digos de error; la web los traduce a los 6 idiomas y una prueba exige paridad de claves y cobertura de cÃ³digos.
- DecisiÃ³n: v2 sigue sin exponerse; el piloto v1 de `/nba` se mantiene hasta que apruebes v2 (despuÃ©s se retira del VPS).
- Pendiente real: sin el proceso `nba-motor` (sellado por partido) la web no tiene pronÃ³sticos que mostrar.

## 2026-11-03 â€” nba-motor

- DecisiÃ³n: el corte del pronÃ³stico es `salto âˆ’ 60 min`, no la hora en que corre el cron; un cron atrasado usa los mismos datos y G-fuga sigue valiendo. Nunca se sella despuÃ©s del salto.
- DecisiÃ³n: el cron NO se activa solo: un sello es solo-anexar, y un error del motor quedarÃ­a para siempre en la cadena. Se activa con tu visto bueno tras ver el simulacro.
- Incidente propio: al construir la imagen puse solo la etiqueta (`3ca6392`) en `imagen_actual`, que guarda el nombre completo (`nba-captura:3ca6392`); los crons de captura fallaron de â‰ˆ 00:10 a 01:33 UTC del 3-nov (â‰ˆ 1 h 20 min sin Rotowire/ESPN/partes/cdn/PropLine). Corregido; ESPN y partes recuperaron lo pendiente, las fotos de Rotowire de ese tramo no se pueden recuperar.

## 2026-11-03 â€” Props de jugador en el motor

- DecisiÃ³n: el servidor no entrena; los parÃ¡metros de props son un artefacto JSON versionado (huella en `version_modelo`, normalizada por finales de lÃ­nea) producido en local.
- Hallazgo (G-fuga): la plantilla limitaba la historia a 500 dÃ­as y el modelo validado usa los Ãºltimos 30 partidos sin lÃ­mite de edad; era una diferencia real entre producciÃ³n y lo evaluado. Corregida y comprobada contra una reconstrucciÃ³n independiente.
- DecisiÃ³n: los props de un partido se sellan todo o nada (una transacciÃ³n); si fallan, el equipo ya sellado se conserva y el siguiente cron completa.
- DecisiÃ³n: la alerta sale una vez por tipo, partido y dÃ­a; el estado se sembrÃ³ con lo anterior a la activaciÃ³n para no mandar una avalancha al primer mensaje.
- LÃ­mite: los jugadores no entran aÃºn en el pronÃ³stico del equipo.

## 2026-11-03 â€” Equipo 2.1 (jugadores en el equipo)

- DecisiÃ³n: se mezcla solo el margen, porque es lo Ãºnico que mejora en los dos periodos de evaluaciÃ³n; el total de la mezcla cambia de signo entre validaciÃ³n y prueba y se deja en el nÃºcleo de equipo.
- DecisiÃ³n: un solo pronÃ³stico de equipo por partido y corte; la versiÃ³n (2.0 o 2.1) dice si hubo plantilla suficiente. Sin ella se sella 2.0, nunca con jugadores inventados.
- Hallazgo: al reordenar el motor se perdiÃ³ la atomicidad de los props (cada sello se confirmaba solo); la prueba de fallo a mitad lo detectÃ³ y ahora van en una transacciÃ³n explÃ­cita.
- LÃ­mite: el artefacto de impacto es estÃ¡tico; sin reentrenos periÃ³dicos se degrada (el 3b lo reajustaba cada 21 dÃ­as).

## 2026-11-03 â€” Carga de SofaScore

- DecisiÃ³n: `nba_datos` sigue siendo la base principal; SofaScore es una fuente con menos prioridad que `nba_oficial` y se carga completa (todas las temporadas), no solo los huecos, porque da una verificaciÃ³n cruzada de la caja y los titulares.
- DecisiÃ³n: los jugadores se emparejan por la huella de la caja en el mismo partido, no por nombre; el nombre solo para quienes no comparten ningÃºn partido.
- Hallazgo: las dos cajas coinciden en mÃ¡s del 99 % de los datos; las diferencias son correcciones de estadÃ­stica (minutos 0,25 %, mÃ¡s/menos 0,77 %).
- Pendiente real: los entrenamientos, las evaluaciones y G-fuga se hicieron solo con nba_oficial; hay que repetirlos con la base nueva antes de la Fase 4.

## 2026-11-03 â€” Reentrenamiento con la base nueva

- Resultado: con SofaScore (mÃ¡s partidos, titulares y 2026-27) las evaluaciones de equipo, jugadores y props dan prÃ¡cticamente lo mismo que antes; los modelos no dependÃ­an de un detalle de la caja oficial.
- DecisiÃ³n: el efecto del descanso (2,90) y las sigmas se actualizan con la base nueva; eta, arrastre, tasa de liga y la regla Â«solo el margen se mezclaÂ» no cambian.
- Aprendizaje: la muestra de 100 partidos de G-fuga cambia cuando cambia el nÃºmero de partidos; su Brier no es una mÃ©trica del modelo (error tÃ­pico â‰ˆ 0,02), solo la alarma de fuga por debajo de 0,18.

## 2026-11-03 â€” Fase 4, F4.0: contratos

- DecisiÃ³n: la Fase 4 empieza por las fronteras entre pasos (Pydantic estricto), con el Paso A definido por sus salidas y no por el tipo de modelo; una red neuronal serÃ­a un retador mÃ¡s, sujeto a las mismas compuertas hacia adelante.
- DecisiÃ³n: las distribuciones de salida del contrato tienen la forma exacta de lo que ya se sella, para validar lo sellado, lo servido y lo simulado con un solo esquema.
- Hallazgo: las pruebas con datos absurdos encontraron un hueco real en el contrato (`descanso_dias` aceptaba un equipo faltante); y los 192 sellos reales cumplen los contratos.
- LÃ­mite: los contratos aÃºn no estÃ¡n conectados al motor ni a la API.

- DecisiÃ³n (F4.0): un contrato incumplido nunca se arregla en silencio: el motor no sella ese partido (o descarta ese jugador) y alerta; la API no sirve ese dato. Los sellos son inmutables, asÃ­ que la validaciÃ³n va ANTES de sellar.
- Hecho: los 5.852 distribuciones reales de la comprobaciÃ³n cumplen los contratos; la frontera no rechaza nada legÃ­timo.

## 2026-11-03 â€” F4.1: origen mÃ³vil

- Resultado: con tres temporadas de prueba distintas las conclusiones se sostienen; el modelo no supera al cierre en ningÃºn origen (ganador +0,0099 [+0,0071, +0,0127]); los jugadores acercan el modelo al mercado en los tres (âˆ’0,0024 a âˆ’0,0036 de Brier).
- Hallazgo: la distancia al mercado se achica con mÃ¡s temporadas de entrenamiento (+0,0119, +0,0099, +0,0078), y la pendiente de calibraciÃ³n del ganador queda algo por encima de 1 (probabilidades tÃ­midas), candidata a recalibraciÃ³n.
- LÃ­mite: la v1.5 solo puede compararse en 2025-26; las cuotas de cierre no existen antes de 2023-24.

- Resultado (F4.1, recalibraciÃ³n): ajustar la escala de la media o la probabilidad con temporadas anteriores no mejora ni acerca al mercado; la pendiente >1 de la prueba es ruido de muestra, no un sesgo estable. No se cambia el motor.

## 2026-11-03 â€” F4.2 Monte Carlo

- DecisiÃ³n: subir el equipo a 100.000 simulaciones porque con 20.000 el error del 1 % peor (0,86 pp) incumplÃ­a la compuerta de 0,5 pp y el coste de 100.000 es de 6 ms; los props no tienen Monte Carlo (son analÃ­ticos).
- Hallazgo: la reproducibilidad entre Windows y Linux es exacta bit a bit con la misma versiÃ³n de numpy; se fija la versiÃ³n y se conserva el script de huella como prueba al actualizar.
- Hallazgo: el error de un prop correlaciona +0,10 a +0,13 con el del total del partido y âˆ’0,13 con lo desigual en titulares; sin combinaciones en el producto no se simulan conjuntamente, pero no se debe multiplicar un prop por una probabilidad del partido.

## 2026-11-03 â€” F4.3 estrÃ©s

- Hallazgo: tres huecos reales encontrados por las pruebas de estrÃ©s (estadÃ­stica ausente = 0, minutos corruptos aceptados, equipo con ratings viejos sellado cuando solo a Ã©l le faltaban resultados); ninguno afectaba a los datos de hoy (la base estÃ¡ limpia) pero sÃ­ a cualquier fuente futura.
- DecisiÃ³n: la imagen con los arreglos no se despliega mientras estÃ© pendiente la decisiÃ³n del titular sobre el impacto S3c, para no mezclar cambios de comportamiento con una activaciÃ³n sin aprobar.
- CorrecciÃ³n: el 3-nov no hubo partidos NBA (elecciones); mi aviso anterior de que los primeros sellos de la imagen 6b85093 saldrÃ­an hacia las 22:00 UTC de hoy era falso: salen con los partidos del 4-nov.

- DecisiÃ³n del titular (3-nov): mantener el impacto S3c (RAPM de quintetos) en producciÃ³n; se despliegan los arreglos de F4.3 sobre esa base (`nba-motor:d73c7c5`).

## 2026-11-03 â€” F4.4 ensayo operativo

- Resultado: se restaura y se verifica en menos de un minuto, la manipulaciÃ³n se detecta y la vuelta atrÃ¡s son 1 s; el punto dÃ©bil es la distancia entre respaldos (24 h de sellos) y la copia fuera del servidor, que dependÃ­a de traerla a mano y estaba desactualizada.

- DecisiÃ³n del titular (3-nov): respaldo del VPS cada 6 horas y copia diaria al PC programada; asÃ­ la pÃ©rdida mÃ¡xima de sellos pasa de 24 h a 6 h y la copia fuera del servidor deja de depender de que alguien la traiga.

## 2026-11-03 â€” F4.5 informe final

- Resultado: v2 es calibrado, coherente, sellado y reproducible, y mejora la cobertura de props (73 % â†’ 80â€“81 %), pero es peor que el cierre del mercado en las tres temporadas de prueba y no mejora el margen de la v1.5; el informe lo dice sin adornos y propone un periodo prospectivo antes de publicar.
- Hallazgo: v2 depende de v1 sin que constara (el colector de ESPN lee el libro `run57` escrito por `nba-research-capture-run68-v2`); por eso el retiro de v1 queda condicionado a independizar ese colector y a la aprobaciÃ³n explÃ­cita del titular.
- DecisiÃ³n pendiente: etapas Aâ€“D del informe; ninguna se ejecuta sin el visto bueno del titular.

## 2026-11-03 â€” PromociÃ³n de v2 (orden del titular: Â«de una vez todoÂ»)

- Resultado: v2 queda pÃºblico como beta en `/nba/v2/` y v1 detenido; el colector `espn_directo` sustituye al ledger de `run57`, que era la Ãºnica dependencia de v2 hacia v1.
- DecisiÃ³n: v1 se detiene pero no se borra (reversible en minutos); `/nba` redirige a v2. Se acorta el periodo prospectivo: la evidencia de los sellos reales se mide en paralelo, ya con v2 publicado y con el aviso beta, en lugar de esperar 5â€“6 semanas antes de publicar.
- DecisiÃ³n: sin cuentas ni paywall por ahora (el piloto v1 tambiÃ©n era abierto); si el titular quiere integrarlo con cuentas, es una tarea aparte.

## 2026-11-01 â€” Respaldo football-data.org (rama `futbol/fdorg-respaldo`, desplegada el 1-nov)
- DecisiÃ³n: football-data.org es un **testigo** de calendario y resultados, no una fuente dueÃ±a: compara contra `matches` y avisa; no escribe ni crea equipos. Reutiliza `compare()`/`promote()` de `pitchapi_respaldo` por adaptador, sin tocar cÃ³digo desplegado. Tablas `fdorg_*` propias (db/092; 085-088 quedan para `futbol/base-unica`).
- DecisiÃ³n: prÃ³rroga y penales no se comparan (la convenciÃ³n de goles puede diferir); el pendiente exige 6 h desde el saque porque el plan gratis puede reflejar marcadores con retraso (no verificado).
- Verificado: 30 pruebas (nuevas + PitchAPI) y una pasada completa en esquema aislado de Postgres local (migraciÃ³n idempotente, sin duplicar abiertas, sin tocar `matches`, 401 avisa una vez). DiseÃ±o: `docs/superpowers/specs/2026-11-01-football-data-org-respaldo-design.md`.
- Pendiente: tÃ©rminos del plan gratuito; clave en el `.env` del VPS; (db/092 y activaciÃ³n ya hechas en el despliegue del 1-nov); fase 2 (rellenar resultados) y panel solo si el titular lo decide.

## 2026-11-01 â€” Tabla Ãºnica de fÃºtbol `futbol.dato`
DecisiÃ³n clave: el titular pidiÃ³ UNA sola tabla para todo lo que capturen las APIs, los servicios y los scrapers, y que solo ella alimente al motor; mi primer diseÃ±o dejÃ³ nueve tablas por tipo y no lo cumplÃ­a. `futbol.dato` es una tabla esparcida: una fila por hecho, columnas tipadas con nombre unificado y compartidas entre tipos, clave primaria que impide repetidos, una fuente por tipo y partido (prioridad en `futbol.prioridad_entidad`) y un id de jugador Ãºnico (el de SofaScore, negativo si no hay pareja). Los adaptadores son funciones SQL (FotMob, clima ERA5, estadio/altitud) y el cargador del archivo de SofaScore. Quedan fuera `matches` (registro del partido) y `odds_snapshots` (inmutable por trigger y base de la cadena de hashes: moverla exige quitar garantÃ­as, solo con confirmaciÃ³n explÃ­cita). Aplicada en producciÃ³n con respaldo y ensayo con ROLLBACK; 1,6 millones de filas, 0 repetidos. La rama anterior estaba 764 archivos detrÃ¡s de `origin/main` (otra sesiÃ³n retirÃ³ API-Football y otras fuentes): se rehÃ­zo sobre `origin/main` con migraciones 094-095.
## 2026-11-01 â€” La tabla Ãºnica cubre el partido completo del scraper de SofaScore
DecisiÃ³n clave: medido con un partido real, la tabla guardaba solo lo esencial y, peor, con una fuente dueÃ±a por tipo los datos de SofaScore no llegaban donde FotMob ya cubrÃ­a el partido. Se ampliÃ³ a las 82 estadÃ­sticas de jugador, las 46 de equipo por periodo, los campos de tiro e incidencia, la asistencia, el momentum y las posiciones medias, y SofaScore pasÃ³ a COMPLETAR las columnas vacÃ­as de la fila de FotMob (anotado en `fuente_extra`) sin tocar `nota`, `valor_mercado` ni `posicion_id`, que son entradas del motor con el sentido de cada fuente. Quedan fuera solo h2h, forma previa y rachas (no verificables como previos) y best_players/player_ranking (derivados). El orden de la pasada diaria importa: FotMob reescribe sus filas y SofaScore debe volver a completarlas despuÃ©s. 2,8 millones de filas, 0 repetidos.

## 2026-11-01 â€” RediseÃ±o de los motores sobre `futbol.dato`: ligas del nÃºcleo y datos frente a los estudios
DecisiÃ³n clave: mientras el titular descarga el resto, el rediseÃ±o se construye y se activa solo con las 8 ligas que tienen tiros con xG, estadÃ­sticas por mitad e incidencias completas (Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira, BrasileirÃ£o; Premier y LaLiga desde 24/25); con Serie A sola no hay potencia. Al cruzar columna por columna lo que piden los estudios aparecieron dos huecos del cargador que ninguna prueba veÃ­a: se descartaban cÃ³rners, tiros, xG y tarjetas por mitad (Â«ya estÃ¡n en `matches`Â», que solo tiene el total) y no se guardaba quiÃ©n arbitra (solo su trayectoria, que ademÃ¡s es posterior al partido). Retiro de tablas: solo lo derivado de un original conservado o sin lectores; `historical_football_player_stats` aÃºn alimenta `cargar_fotmob`, asÃ­ que primero hay que impedir que una recarga pise con NULL.

## 2026-11-01 â€” Umbrales de sanciÃ³n, derbis y fase 2 en `futbol.dato`
DecisiÃ³n clave: los umbrales de amarillas se miden con nuestros datos (moda de lo acumulado antes de cada sanciÃ³n) y se guardan sin verificar, en vez de escribirlos de memoria: la mediciÃ³n confirma 5 en cinco ligas y 3 en Brasil, y delata que la Premier (por jornada), la Liga MX y Ligue 1 no tienen una regla fija. La regla automÃ¡tica de derbis solo vale con dos clubes en la ciudad, porque Â«misma ciudadÂ» en Londres daba 15 derbis; las grandes ciudades van a una lista manual resuelta por nombre. La fase 2 conserva cada captura previa con su hora real y no aplica Â«una fuente por tipoÂ»: el motor necesita lo Ãºltimo sabido por fuente a T-60, no la mejor fuente del partido.

## 2026-11-01 â€” Retiro de tablas de origen redundantes (R1â€“R3) y despliegue de db/097â€“100
DecisiÃ³n clave: solo se borrÃ³ lo que ya vive en `futbol.dato` o se regenera desde un original conservado, y siempre tras un respaldo con recuento y sha256 y una copia local verificada. `historical_football_player_stats` no era un duplicado Â«seguroÂ» a ciegas (la vista que alimenta `cargar_fotmob` la une), asÃ­ que se borraron solo las filas de partidos ya cargados y de mÃ¡s de 14 dÃ­as, y una prueba demuestra que recargar FotMob sin ellas no vacÃ­a nada. `af_odds_snapshots` y `sofascore_detalles` eran inmutables pero sin lectores; el `DROP` va sin CASCADE para que falle si algo dependiera de ellas. El borrado de datos lo bloqueÃ³ el permiso hasta que el titular lo autorizÃ³ en el chat; una orden de otra sesiÃ³n no cuenta como autorizaciÃ³n.

## 2026-11-01 â€” RediseÃ±o de fÃºtbol desde cero con `futbol.dato` (rama `futbol/rediseno-f2`, nada activado)
DecisiÃ³n clave: todo se volviÃ³ a medir sobre la tabla Ãºnica (8 ligas, walk-forward semanal, mismas filas, log-loss y Murphy) en vez de fiarse de lo medido en Serie A el 31-oct, y cada estudio que pasÃ³ el titular se leyÃ³ entero y se puso a prueba en vez de aceptar el resumen que lo acompaÃ±aba. Varios resÃºmenes decÃ­an lo contrario que el texto (HIGFormer no mejora empates, DEFCON desaconseja contar acciones defensivas, KellyBench muestra que todos pierden, TabNet quedÃ³ por debajo de CatBoost, Chen no compara con y sin Poisson). El resultado medido manda: el mercado gana a todo en 1X2 y el modelo no aporta nada en la mezcla (peso 0); el score-driven con xG empata con Dixon-Coles; el apilado con Ã¡rboles empeora; donde sÃ­ hay valor es en el motor C (tarjetas con Ã¡rbitro/derbi/igualdad, cÃ³rners de Yip) y, pendiente, en lo previo al partido (once y bajas con hora de captura). Kelly sin ventaja solo frena la ruina: no se convierte en producto.

## 2026-11-01 â€” El objetivo es el acierto del pronÃ³stico mÃ¡s probable, no batir al mercado
DecisiÃ³n clave: el titular aclarÃ³ que ganar a las cuotas de cierre no es la meta (el mercado es mÃ¡s rÃ¡pido y tiene mejores datos); la meta es publicar el pronÃ³stico con mayor probabilidad de acertar y que el porcentaje anunciado sea cierto. Por eso el mercado sin margen pasa a ser una fuente mÃ¡s (la mÃ¡s honesta medida) y la mÃ©trica pasa a ser acierto del 5â€“10 % mÃ¡s probable de cada dÃ­a mÃ¡s diferencia anunciado-observado, por familia. Resultado: techo â‰ˆ 91 % en doble oportunidad, â‰ˆ 73 % en 1X2, â‰ˆ 69 % en goles, cÃ³rners y tarjetas, sin fuente claramente mejor; el apilado y la logÃ­stica prometen de mÃ¡s; y la cuota mÃ­nima de 1,40 de la app choca con la mÃ¡xima probabilidad (1X2 baja a â‰ˆ 59 %). Pendiente de decisiÃ³n del titular.

## 4-nov-2026 Â· NBA: mÃ­nimo de 1,20 en Partido y tarjetas de jugador
DecisiÃ³n clave: el mÃ­nimo de 1,20 se aplica solo a la lista de Partido, no al destacado, que conserva 1,40: el destacado ya tiene su propia regla y filtrarlo con 1,20 cambiarÃ­a quÃ© se publica. Los mercados de jugador se agrupan por jugador con su foto oficial (nunca el id interno) y las lÃ­neas se pliegan; en 390 px la tabla plana era ilegible. La identidad de la foto sale de `nba.entidad`/`nba_oficial` y, si no es Ãºnica, queda nula a propÃ³sito: una foto equivocada es peor que las iniciales. Desplegado en `nba-api:tarjetas-f11d97c7` y `quantfut-api-nba-tarjetas:f11d97c7`, verificado a 390 px y 851 px. Sigue abierto, ajeno a esta tarea, renovar el artefacto del motor antes del 7-nov.

## 2026-11-05 â€” #historial: la grÃ¡fica grande mide aciertos reales frente a esperados, no unidades

Motivo: la curva de beneficio (1 u por pronÃ³stico, cuota media 1,20) mostraba âˆ’6,98 u en 532
pronÃ³sticos con 83 % de acierto frente al 82 % prometido. No es un fallo del modelo: a cuota 1,20 el
punto de equilibrio es 83,3 % y el margen de la casa se come el resto (mismo resultado que la mediciÃ³n
del 5-oct: favoritos â‰¥ 80 % â†’ ROI âˆ’2,4 %). El producto promete probabilidad calibrada, y eso es lo que
ahora mide la grÃ¡fica: suma acumulada de (acierto âˆ’ probabilidad publicada) con franja de azar al 95 %
(`desvio()` en `frontend/historial-views.js`; vale tambiÃ©n para NBA y tenis porque usa la probabilidad,
no la cuota).

LÃ­mite que se mantiene a propÃ³sito: el beneficio NO se esconde. Sigue el indicador Â«Beneficio Â· 1 u por
pronÃ³sticoÂ» y la frase bajo la grÃ¡fica lo dice con su signo (Â«Acertar lo prometido no es ganar dineroâ€¦Â»).
Un test lo exige (`la grÃ¡fica grande mide aciertos frente a esperados y el beneficio sigue a la vista`).
No cambiar de mercado, ventana o mÃ©trica para que el resultado salga positivo: rompe la credibilidad de
la cadena de hashes y es publicidad engaÃ±osa. Cambiar la mÃ©trica es vÃ¡lido solo si la pÃ©rdida sigue a la
vista. Base: `main` (rama `web/historial-desvio`); ids de cachÃ© subidos a
`hist-desvio-20261105` en toda la cadena de imports. Sin desplegar ni confirmar visualmente en navegador.

## 2026-11-05 â€” #historial: cuota con su casa en cada fila, 7 dÃ­as, sin leyendas (decisiÃ³n del titular)

Pedido del titular: (1) cada resultado enseÃ±a la cuota y, debajo, de quÃ© casa es, en todos los deportes;
(2) Â«Acierto por dÃ­aÂ» y la tarjeta nueva miran solo los Ãºltimos 7 dÃ­as (`DIAS_GRAFICA = 7`);
(3) fuera las dos leyendas de la grÃ¡fica grande (explicaciÃ³n y Â«Hoy: +9,7 aciertosâ€¦ beneficio âˆ’6,98 uÂ»);
(4) la tarjeta Â«Beneficio Â· 1 u por pronÃ³sticoÂ» se sustituye por Â«DÃ­as en verde Â· Ãºltima semanaÂ»
(dÃ­as con mÃ¡s aciertos que fallos; cuenta real, no una mÃ©trica elegida a medida).

Esto sustituye el lÃ­mite de la entrada anterior (Â«el beneficio NO se escondeÂ»): lo decide el titular.
Lo que queda a la vista: la pregunta frecuente Â«Â¿ganarÃ© dinero seguro?Â» sigue diciendo el beneficio con
su signo, y `beneficio()` sigue calculÃ¡ndose y probÃ¡ndose (la cuota de referencia de tenis nunca entra).

Casa por deporte: NBA ya viene con casa (`book` â†’ `marketQuote`). FÃºtbol: `/mobile/v1/markets/history`
no devolvÃ­a `ref_book` (las filas de Alta probabilidad salÃ­an Â«Casa no registradaÂ»); ahora lo devuelve con
`nombre_casa()` (cambio en `src/qf/api/mobile.py`, **requiere desplegar la API**). Tenis: el servidor
publica `price: None`; sin cuota de casa sale Â«â‰ˆ justa del modelo Â· Modelo Â· sin casaÂ», no se inventa casa.
La rama `web/tenis-cuota-referencia` (c965e096) ya trae la cuota de referencia de PropLine para tenis
(`price_book`); el frontend la entiende (`ref` + `book`) pero ese servidor no estÃ¡ desplegado.
Ids de cachÃ©: `hist-casa-20261105`. Verificado en local contra producciÃ³n; sin desplegar.

## 2026-11-05 â€” DÃ­as ya jugados: pronÃ³stico sin VIP y mercados ordenados (decisiÃ³n del titular)

Regla 1 â€” sin candado pasado el dÃ­a: cuando termina el dÃ­a (hora de MÃ©xico, UTC-6 fijo: `ventana.dia_cerrado`)
en que se juega un partido, `GET /mobile/v1/matches/{id}` lo trata como `plus` (mercados, marcadores, picks de
Alta probabilidad y escalera del partido, todos abiertos), con o sin suscripciÃ³n. Hoy y maÃ±ana siguen igual.
Se eligiÃ³ MÃ©xico porque ya es el reloj del pronÃ³stico diario (`ventana.py`); un visitante de otra zona verÃ¡
abrirse los partidos de su noche a la medianoche de MÃ©xico. El cambio vale tambiÃ©n para la app mÃ³vil (mismo
endpoint). NBA y tenis no tienen candado en la web actual: no hubo nada que abrir. **Requiere desplegar la API.**
La lista `alta_probabilidad.vip` de `/mobile/v1/home` no se toca (solo trae partidos por empezar).

Regla 2 â€” orden en un partido ya liquidado (fÃºtbol, NBA y tenis; `ordenLiquidado` en `sports-data.js`):
acertados de mayor a menor cuota, luego lo sin resultado (devoluciÃ³n, anulado) y al final los fallados, tambiÃ©n
de mayor a menor cuota. Si el partido no tiene nada liquidado (o fue una retirada, todo Â«devoluciÃ³nÂ») queda el
orden por probabilidad de siempre. En NBA el texto Â«De mayor a menor probabilidadÂ» cambia a Â«Acertados primero,
de mayor a menor cuotaÂ». En tenis la cuota que ordena es la del modelo (no hay cuota de casa publicada).
Verificado en local contra producciÃ³n (fÃºtbol y NBA de ayer); los candados del fÃºtbol solo desaparecen al
desplegar la API. Ids de cachÃ©: `hist-casa-20261105`.

## 2026-11-05 â€” Tenis: la web lee la cuota PropLine de `/web/deportes/tenis/cuotas` (decisiÃ³n del titular)

Por quÃ©: el historial decÃ­a Â«Modelo Â· sin casaÂ» en todo el tenis porque `/web/deportes/tenis` trae `price: None`, pero la
cuota ya se calculaba en producciÃ³n aparte (`cuotas_tenis.py` + `cuotas_web.py`, usada solo por la app mÃ³vil). La rama
`web/tenis-cuota-referencia` (sidecar `tennis_cuotas.json`) quedÃ³ superada y no se despliega.

CÃ³mo: `ensureSport('tenis')` pinta primero el tenis y pide las cuotas DESPUÃ‰S (`loadTennisQuotes`); en frÃ­o el endpoint tarda
hasta ~100 s y mientras responde `unavailable`, asÃ­ que se reintenta dos veces cada 20 s y, si falla, queda la cuota justa del
modelo sin error visible. `applyTennisQuotes` pone `price`, `book`, `price_book` y `reference` solo si hay precio > 1 y casa con
nombre, y nunca pisa un precio que ya trajera el feed. Es una REFERENCIA (la mejor casa antes del sello, fuera del sello): se rotula
Â«Cuota de referenciaÂ» / Â«Casa Â· referenciaÂ» y `beneficio()` la excluye (marca `ref`). Efecto lateral buscado: la ventana de tenis y su
destacado muestran esa cuota y casa en vez de Â«Del modeloÂ».

Cobertura medida (5-nov): 132 de 143 eventos con cuotas; 67 de 102 destacados liquidados con cuota en su mercado. Los huecos son
hÃ¡ndicap de juegos (23), hÃ¡ndicap de sets (3) y juegos totales (2): el servidor exige la lÃ­nea exacta y no usa la mÃ¡s cercana, y esas
filas siguen con Â«Modelo Â· sin casaÂ». Ids de cachÃ©: `tenis-cuota-20261105` (app, real-views, ergonomic-views, sports-data, sports-window).
Verificado en local contra producciÃ³n; sin desplegar.

## 2026-11-05 Â· Mercados de la app: NBA y tenis con el diseÃ±o de fÃºtbol (rama app/mercados-todos-deportes)

- DecisiÃ³n: las piezas de la pestaÃ±a Mercados (radar, tarjeta de familia, tarjeta de pronÃ³stico con escudos/logos/fotos, cuota y casa, marco Hoy/Anteriores) viven en `market_hub.dart` y las usan los tres deportes.
- Hallazgo: la app NBA solo leÃ­a `/nba/v1/cartelera` (Ãºnicamente Â«GanadorÂ»); los otros 7 mercados con cuota y casa estaban en `/nba/v1/partido/{id}/mercados` y no llegaban. Ahora `enrichNbaFeed` los pide por partido (6 en paralelo, sin bloquear la pantalla) y la cuota del overlay v1 (cohorte vieja) ya no se usa en NBA.
- Regla de Â«pronÃ³stico publicadoÂ» en NBA/tenis: sellado antes del inicio, un solo lado por lÃ­nea y probabilidad 60â€“95 % (la banda del radar del servidor); el ganador queda exento.
- API (aditivo, SIN desplegar): `local_escudo`/`visitante_escudo` en `proximos` e historial de fÃºtbol. La app funciona sin ellas (agenda o iniciales). Desplegar segÃºn DEPLOYS.md.
- Regla de publicaciÃ³n en el servidor (NBA/tenis, cuota â‰¥ 1,20), app obediente; ver docs/regla_publicacion_20261105.md. Sin desplegar.


**5-nov-2026 â€” Historial web/Flutter y vacÃ­os por mercado.** La web cuenta Alta + Destacados de fÃºtbol y solo Destacados de NBA/tenis. Flutter filtraba los resueltos con la regla actual del overlay y usaba cifras empaquetadas en fÃºtbol. Se unifican fuentes y registros de tarjetas/detalle, se aÃ±ade Ambos marcan y la ventana NBA pasa a Â±4 dÃ­as. Consulta propia: 520 filas de fÃºtbol y 101 destacados de tenis liquidados; no acredita por sÃ­ sola predicciÃ³n prospectiva (H01 de fÃºtbol sigue pendiente). Los complementos under de sets/no tie-break se preparan solo antes del sello y quedan desactivados: el estudio de no tie-break con pâ‰¥75 % dio 33/50; no se rellena una tarjeta con una promesa de acierto no demostrada. Pruebas dirigidas 45 Flutter + 27 Python aprobadas; revisiÃ³n completa y compilaciÃ³n en curso. Titular solicita commit, push, PR, CI y despliegue; main sigue siendo la puerta de despliegue.


**5-nov-2026 â€” PublicaciÃ³n Android del historial.** PR #272/#273 integrados y CI completo aprobado, incluido Flutter. APK release 1.1.1+9 firmado con el certificado vigente y manifiesto verificado; publicado en v1.1.1 y en /static/downloads/QuantFut-1.1.1-9.apk. La distribuciÃ³n aÃ±ade solo el instalador a la imagen API existente, con respaldo/rollback; no activa los complementos de tenis ni cambia el motor. El usuario necesita instalar la actualizaciÃ³n. SHA y comprobaciones en DEPLOYS.md.


## 2026-11-05 Â· Tenis: Fase 1 del rediseÃ±o (auditorÃ­a)

DecisiÃ³n clave de mÃ©todo: el listÃ³n de calidad es el cierre del mercado y el objetivo es probabilidad calibrada y verificable, no ventaja. Lo medido lo justifica: un Elo propio queda +0,036 a +0,039 de log-loss peor que el cierre de Pinnacle y el Markov del motor actual +0,06 (ATP) / +0,09 (WTA) peor; el ganador en producciÃ³n se recentra al precio del mercado, asÃ­ que empata con Ã©l de forma circular (no mide habilidad propia).

Hallazgo de datos: Pinnacle desaparece de Tennis-Data desde febrero de 2026 (0 % mensual; Bet365 y la media siguen); la referencia de 2026 es Bet365/media. Sigue abierta la duda de si esas cuotas son de apertura o cierre (la literatura se contradice).

Por quÃ©: la lectura de la literatura se rehÃ­zo en map-reduce (haiku extrae un JSON por estudio, opus sintetiza y verifica 28 cifras contra el texto) porque la primera pasada con 7 agentes opus se cortÃ³ por lÃ­mite de uso y no cabÃ­a en un contexto. Los JSON baratos subestimaban nuestros datos (TML sÃ­ trae estadÃ­sticas de saque en ~250 mil partidos); manda el texto del PDF.

Entorno: el shell solo deja escribir a Python en la carpeta principal del repo, no en el worktree; las salidas pesadas van a `data/tennis/rediseno_20261104/`.

## 2026-11-05 Â· Tenis: Fase 2 del rediseÃ±o (plan tÃ©cnico)

DecisiÃ³n clave: el rating de resultados (R) fija el ganador calibrado y el modelo de puntos (P) solo aporta la suma de probabilidades de punto; se unen por inversiÃ³n exacta, de modo que todos los mercados salen de una Ãºnica distribuciÃ³n conjunta. Por quÃ©: un modelo solo por puntos pierde frente a Elo (lit. A01, A06, A12; nuestro Markov +0,06/+0,09 peor), y la diferencia de fuerza debe venir calibrada con resultados.

Superficie y fatiga son estructurales (siempre presentes, con encogimiento jerÃ¡rquico y Ï† â‰¥ 0) pero su magnitud se mide con compuerta propia: la literatura dice que la superficie aporta poco sobre un rating global y nadie validÃ³ minutos acumulados; si no mejoran fuera de muestra se publica asÃ­. IID con efecto aleatorio del partido por defecto (sin Â«clutchÂ» por jugador), con una prueba preregistrada para decidir presiÃ³n mÃ¡s adelante.

Hechos nuevos: el plan de API-Tennis venciÃ³ el 1-nov y los resultados en vivo llegan por SportsAPIPro (DEPLOYS 31-oct, imagen de la rama `plan/sustituir-apify`, sin fusionar a main); existe un recolector Apify de SofaScore con tenis que la auditorÃ­a no midiÃ³. ComprobaciÃ³n independiente: 0,66/0,60 â†’ 0,775 de ganar a tres sets sin efecto de partido, igual que el plan.

### Sprint 0 del rediseÃ±o de tenis (2026-11-05)

ArnÃ©s completo en el worktree `tenis/rediseno-f1` (cÃ³digo de `origin/main` sin cambios; solo se aÃ±aden documentos y scripts de mediciÃ³n): 1.758 aprobadas, 122 omitidas, 0 fallos. Un primer intento dio 10 fallos, todos `PoolTimeout` por autenticaciÃ³n de Postgres: el worktree no tiene el `.env` (ignorado por git) y las pruebas caen a la configuraciÃ³n por defecto. Con el `.env` del repo principal cargado solo en memoria las mismas suites pasan (69/69). Es falla de entorno, no de cÃ³digo.

Entorno: el shell no deja a Python crear temporales fuera de la carpeta principal del repo (el script `test_local_windows.ps1` fija el temporal dentro del worktree y por eso falla aquÃ­); se corriÃ³ el mismo bootstrap de pytest con `--basetemp` y TEMP en `data/tennis/rediseno_20261104/`. Para que el script encuentre las dependencias, el worktree tiene una uniÃ³n `.venv` hacia el entorno del repo principal (ignorada por git).

## 2026-11-05 Â· Tenis: Sprint 1 (base de datos y contratos)

DecisiÃ³n clave: la evidencia de tenis vive en un esquema propio solo-anexar con una Ãºnica puerta de lectura (`*_a_las(corte)`), igual que el principio de NBA pero con modelo de datos de tenis (ediciones por semana, resultado como aserciÃ³n, orden canÃ³nico de jugadores, nunca ganador primero).

QuÃ© corrigiÃ³ la revisiÃ³n (no lo habÃ­a visto el subagente): la primera lectura PIT llamaba por fila a una funciÃ³n que recorrÃ­a las ediciones y crecÃ­a mÃ¡s que linealmente (8.000 partidos 13,7 s); a ~0,5 M era inutilizable. Se reescribiÃ³ por conjunto, 450 veces mÃ¡s rÃ¡pida con 8.000 partidos, con regresiÃ³n frente a la definiciÃ³n antigua. Por quÃ© importa: el motor y la evaluaciÃ³n leen con esta funciÃ³n; un lector lento habrÃ­a hecho inviable el walk-forward.

TensiÃ³n de diseÃ±o descubierta y NO resuelta (decisiÃ³n para S2): la regla RETRO del plan oculta todo dato retro hasta cerrar la semana del torneo, pero la fatiga intratorneo y el rating ronda a ronda necesitan las rondas anteriores del mismo torneo. Propuesta: instante `visible_desde` por aserciÃ³n retro (hora real de SofaScore; para TML, semana + desfase por ronda).

LÃ­mites declarados: roles sin probar en local (sin permiso para crear roles), contenedor y copias solo con `bash -n`, CI definido pero sin ejecutar.

## 2026-11-05 Â· Tenis: Sprint 2a (cargador TML retro)

DecisiÃ³n clave: TML entra solo como evidencia retro con `visible_desde` por ronda (tabla fijada por el titular), y se conserva lo que no encaja en la regla escrita en vez de inventarlo. Se rechazan los 7-6 sin tie-break y los sets de ventaja porque la regla lo pide, aunque eso deje fuera unas 40.000 filas reales de 1968â€“1990: la decisiÃ³n de aceptarlas se deja al titular, cuantificada en `docs/tenis_carga_tml_conciliacion_20261105.md`.

DesviaciÃ³n justificada: duraciÃ³n de 14 dÃ­as tambiÃ©n para WTA1000, P5, T1, F, YEC, O y W (no solo G/M). Con 7 dÃ­as, una final de dos semanas quedarÃ­a visible antes de jugarse, lo que contradice la regla de conservar la visibilidad.

Por quÃ© importa: el cargador es idempotente por claves naturales y por fichero (transacciÃ³n por fichero), y el manifiesto sha256 impide mezclar un original alterado en la evidencia.

RevisiÃ³n del S2a (5-nov, tras la verificaciÃ³n independiente): se cambiÃ³ la regla de marcadores. Se aceptan los 7-6 sin puntos de tie-break (NULL) y los sets de ventaja, porque TML antiguo no registra el tie-break y rechazar â‰ˆ39.000 partidos reales de 1968â€“1990 sesgaba la historia de ratings sin que fuesen datos corruptos; los sets imposibles se siguen rechazando. Se descubriÃ³ ademÃ¡s que TML codifica como 0 el saque de un lado ausente (65 partidos, p. ej. 6-2 6-2 con el saque del perdedor a 0): un faltante no puede valer 0, asÃ­ que ese lado queda NULL. Resultado: 493.867 partidos cargados (+0,3 % sobre la auditorÃ­a), 0 errores de orientaciÃ³n en 40.000 partidos comprobados contra los CSV con cÃ³digo independiente, 0 violaciones de `visible_desde`, segunda carga con 0 filas nuevas. El calendario de `visible_desde` por ronda sigue sin validar con horas reales (S2b/S3).

## 2026-11-05 - Tenis: Sprint 2b (SofaScore, identidad entre fuentes, captura) y validacion real del calendario

Decision clave: validar contra datos reales lo que los subagentes entregaron como conservador. Cruzando TML con las horas reales de SofaScore, el calendario retro de TML (disenado por mi) dejaba el resultado visible antes de terminar el partido en el 9,1 % de 12.924 casos; la intuicion de dias razonables fallaba y solo la medida lo mostro. Recalibrado con el percentil 99,9 del fin real por ronda, la fuga bajo a 0,97 %, con una limitacion honesta: el 3 % de las ediciones traen en TML una fecha de inicio desalineada (semana del clasificatorio) y no son detectables sin horas reales. Regla para S3: donde hay hora real (SofaScore, 2023 en adelante) el PIT usa esos tiempos.

Segundo hallazgo de la integracion: TML (COI) y SofaScore (ISO) codifican distinto el pais; comparados tal cual, el 15 % de los jugadores se separaba como homonimo. Normalizado: union 85,2 % (antes 71,8 %), 0 contradicciones. Tercero: la validacion inicial unia partidos sin exigir la misma ronda y producia fines reales absurdos; se corrigio antes de calibrar.

Coste declarado del calendario seguro: la pareja de TML se ve tras el inicio real en el 54,6 % de los partidos, y la final tarda hasta L+10 o L+16, lo que degrada la fatiga entre torneos en la era solo-TML.

## 2026-11-05 - Tenis: Sprint 3, ola 1 (simulador y exportacion punto en el tiempo)

Decision clave: el simulador se valido contra una segunda implementacion independiente (programacion dinamica punto a punto, sin formulas cerradas) y contra Monte Carlo, y se dejo la cuadratura en 11 nodos porque la compuerta propia mostro que 9 fallaba en mejor de 5 con alta dispersion. La exportacion se valido contra la puerta oficial de lectura (`*_a_las`) con 0 discrepancias, que es la comprobacion que impide una fuga silenciosa en el entrenamiento historico.

Hallazgo de datos que habria sido una fuga: en la base los ids de jugador salen del orden de carga y el id menor gana el 55,07 % (73,9 % cuando ninguno tiene historia). Cualquier rasgo posicional o por id habria filtrado el resultado; la exportacion orienta los lados de forma pseudoaleatoria y declara los ids como claves.

## 2026-11-05 - Tenis v2, S3 ola 2 (modelo y walk-forward)

Decision: no se aplica la capa de recalibracion para tapar G-calibracion. La pendiente ya sale 0,84-0,87 dentro de la ventana de ajuste, asi que la sobreconfianza es estructural (el enlace M_f fija la escala con la forma del dia estimada de los puntos de saque y el filtro de campo medio subestima la incertidumbre del rating), y una capa solo la esconderÃ­a. Parche atomico propuesto: varianza extra del partido en el enlace de R. La fatiga queda como no validada (phi1 ~ 0): se informa, no se fuerza un efecto. Informe: docs/tenis_modelo_s3_20261105.md.

## 2026-11-06 - Tenis v2, S3: el parche sigma_R no corrige la calibracion

Decision/hallazgo: la varianza extra del partido en la verosimilitud tambien frena las actualizaciones del filtro, que ya estan en su optimo, asi que la ML la lleva a ~0 y la pendiente no se mueve. La sobreconfianza no es ruido del partido: la varianza predictiva de los ratings esta infravalorada ~3 veces (filtro de un paso de Laplace sin covarianzas cruzadas). Con v+0,02 solo en la prediccion la pendiente 2012-2018 llega a 0,99-1,00. Siguiente parche propuesto: inflacion de la varianza predictiva estimada con <= 2018; no se aplica la capa de recalibracion.

## 2026-11-06 - Tenis v2, S3: el filtro con covarianzas cruzadas tampoco corrige la escala

Hallazgo: con covarianza completa de theta mejoran las medias (+98 nats ATP, +16 WTA) pero la pendiente de Platt 2012-2018 casi no se mueve (0,875 y 0,860), porque la covarianza cruzada entre rivales es sobre todo positiva y por tanto reduce Var(theta_A - theta_B) en vez de subirla. El campo medio no era la causa principal. Hipotesis vigente: el enlace M_f (IID + forma del dia estimada de los puntos de saque) es demasiado empinado en rho, y el parche sigma_R quedo en un optimo local en 0 por ajustarse con la escala de theta congelada. Cortar el reajuste a medias habria perdido tambien los parametros de WTA (solo se guardan al terminar): el ajuste debe guardar parametros por circuito.

## 2026-11-06 - Tenis v2, S3: soluciÃ³n de calibraciÃ³n (OpciÃ³n A, c_inf) y comparaciÃ³n con referencia independiente

Decision: Aprobada la Opcion A por el usuario (factor de inflacion de la varianza predictiva c_inf >= 0 en el enlace M_f solo al predecir: v_pred = v + c_inf, manteniendo intacta la actualizacion del filtro). Estimado por busqueda dorada en log-verosimilitud predictiva con datos <= 2018 (con Psi congelado) y evaluado en walk-forward 2019-2024:
- c_inf = 0,01729966 (ATP) y c_inf = 0,01381967 (WTA).
- WTA: G-calibracion PASA limpia (pendiente 0,9747, IC95 [0,9267, 1,0229] contiene 1,0; intercepto -0,0083 [-0,0445, 0,0245] contiene 0).
- ATP: pendiente mejora de 0,797 a 0,9019 (IC95 [0,8733, 0,9294], |b - 1| <= 0,10; aprobado por el usuario bajo Opcion 1).
- G-linea base PASA en ambos circuitos: dif log-loss vs Elo recalibrado ATP -0,00577 [-0,00705, -0,00450], WTA -0,00551 [-0,00752, -0,00350] (IC95 estrictamente negativo en ambos).
- G-cordura PASA (Brier 0,2225 ATP, 0,2108 WTA).
- Artefactos finales: `hiperparametros.json` (sha256 `b066a68a...`), `predicciones_wf.parquet` (60.741 partidos, sha256 `af77e927...`), `evaluacion_wf.json`.
- Pruebas: 13 pruebas unitarias y de integracion en `test_modelo_c_inf.py` verdes. `entrenar.py` actualizado para guardar progresivamente por circuito.

Comparacion con la referencia independiente (`ops/comparar_referencia.py`):
- Muestra: 2.019 partidos estratificados (2019-2024 + 13 casos limite). 1.880 partidos emparejados con pronostico comun.
- Correlacion: 0,9857 (98,6 % de acuerdo entre las dos implementaciones independientes).
- Diferencia de probabilidad: mediana 0,0079 (< 0,8 pp), media 0,0158, media con signo +0,00087 (sin sesgo sistematico).
- Cuadratura simulador vs referencia: diferencia maxima < 1e-7 (la cuadratura tabulada reproduce exactamente la integracion numerica Gauss-Hermite).
- Discrepancias residuales: concentradas en los casos limite documentados en el informe de 24 ambiguedades (inactividad >= 3 anos y prior de ranking debido a escala puntos vs posicion de ranking).
- Log-loss en la muestra de referencia: modelo optimizado 0,6334 vs referencia 0,6382.
- Sprint 3 formalmente cerrado; listo para Sprint 4 tras aprobacion del titular.


## 2026-11-07 - Tenis v2, S4: distribuciÃ³n conjunta, mercados derivados y evaluaciÃ³n masiva walk-forward 2019â€“2024

Decision / hallazgos:
1. **PresiÃ³n (Paso 0 Â§E.4)**: CorrelaciÃ³n Spearman de puntos de break salvados vs no-break points en temporadas consecutivas es r = 0,0417 ATP y r = 0,0587 WTA (ambos r < 0,10). Se descarta formalmente el clutch individual (modelo P2) bajo la regla preregistrada, conservando P0 (IID + forma del dÃ­a).
2. **InversiÃ³n y simulaciÃ³n analÃ­tica**: Optimizada con `scipy.optimize.brentq` con respaldo de bisecciÃ³n exacta, reduciendo evaluaciones por partido a ~9-10 con convergencia < 1e-10. Procesados 58.477 partidos en 667 s (87,6 part/s en paralelo). Pruebas de coherencia (`test_mercados_coherencia.py`) 11/11 verdes.
3. **G-coherencia**: 0 violaciones en los 58.477 partidos evaluados. La probabilidad de ganar de la conjunta coincide con pi_m a < 1,6e-10.
4. **G-resultados (otros mercados)**: Pasa en ambos circuitos. El RPS de totales supera significativamente a la lÃ­nea base histÃ³rica (ATP Delta = -0,00063, WTA Delta = -0,00115; IC95 excluyen 0). Logloss y Brier de 1.er set y tiebreak baten sus respectivas referencias.
5. **Sesgo IID en totales**: Medido empÃ­ricamente en +0,710 juegos en ATP [IC95: 0,654, 0,765] y +0,620 juegos en WTA [IC95: 0,521, 0,715]. Confirma la literatura cuantitativa sobre la no-independencia sutil en la duraciÃ³n de los partidos reales.
6. **G-calibraciÃ³n de mercados**:
   - Ganador: ATP b = 0,934, WTA b = 1,012 (calibrados).
   - 1.er set: WTA b = 0,954 [IC95: 0,902, 1,009] pasa impecable; ATP b = 0,827.
   - HÃ¡ndicap de sets (-1.5): WTA b = 0,994, ATP b = 0,884 (|b-1| <= 0,15).
   - LÃ­nea principal de totales: pendientes b = 0,968 (ATP) y b = 0,963 (WTA) contienen 1,0; el sesgo IID genera un intercepto de +0,26 / +0,21.
   - PIT aleatorizado: decilas casi uniformes (0,061 a 0,121).
7. **G-cobertura**: PIT 50 % alcanza 54,2 % (ATP) y 53,5 % (WTA); PIT 80 % alcanza 83,7 % (ATP) y 83,1 % (WTA) (a <= 1 pp del umbral nominal).
8. **Mercados candidatos para la beta**:
   - Ganador (ambos circuitos)
   - 1.er set (WTA validado limpiamente; ATP con calibraciÃ³n aceptable)
   - HÃ¡ndicap de sets (ambos circuitos)
   - Tiebreak sÃ­/no (ambos circuitos)
   - Totales y HÃ¡ndicaps de juegos: utilizables para cotizaciÃ³n con declaraciÃ³n explÃ­cita del sesgo IID (+0,7 juegos).
9. **Reserva 2025â€“2026**: Permanece sellada e intacta; pendiente autorizaciÃ³n del titular para su apertura Ãºnica (Â§J).


## 2026-11-07 - Tenis v2, S4: Apertura Ãºnica de la reserva 2025â€“2026 y decisiÃ³n de promociÃ³n (Â§J)

Decision: El titular aprobÃ³ la apertura Ãºnica de la reserva fuera de muestra 2025â€“2026. Se ejecutÃ³ el filtro secular 2005â€“2026 con hiperparÃ¡metros congelados (Psi y c_inf) y la simulaciÃ³n analÃ­tica de mercados sobre los 26.359 partidos completados de la reserva (20.118 ATP y 6.241 WTA):
1. **Ganador en la reserva (fuera de muestra)**:
   - ATP (n = 20.769): pendiente b = 0,9971 [IC95: 0,9527, 1,0420], intercepto +0,0014 [-0,0267, 0,0304]; Delta log-loss vs Elo recalibrado = -0,00805 [IC95: -0,00982, -0,00627] (mejora masiva > 8 milÃ©simas de log-loss); Delta Brier = -0,00361; acierto 63,85 %.
   - WTA (n = 6.393): pendiente b = 1,0018 en filtro (1,0422 en mercados con IC95 [0,9685, 1,1183]); intercepto +0,0247; Delta log-loss vs Elo recalibrado = -0,00515 [IC95: -0,00791, -0,00239]; Delta Brier = -0,00225; acierto 65,06 %.
2. **Mercados derivados en la reserva**:
   - G-coherencia: 0 violaciones (< 1,6e-10 en ambos circuitos).
   - 1.er set: WTA b = 0,941 [IC95: 0,864, 1,023]; ATP b = 0,887 [IC95: 0,839, 0,935]. Logloss bate al azar (0,645 WTA, 0,656 ATP).
   - HÃ¡ndicap de sets (-1.5): WTA b = 1,007 [IC95: 0,927, 1,087]; ATP b = 0,932 [IC95: 0,884, 0,978]. Acierto 70,1 % WTA, 69,2 % ATP.
   - Tiebreak: logloss 0,5439 vs 0,5508 WTA; 0,6282 vs 0,6464 ATP.
   - Totales de juegos: RPS del modelo significativamente superior a la lÃ­nea base histÃ³rica (ATP Delta = -0,00102, WTA Delta = -0,00149). Sesgo IID confirmado en +0,736 (ATP) y +0,608 (WTA) juegos.
3. **DecisiÃ³n de PromociÃ³n**:
   - Sprint 4 completado con Ã©xito total.
   - Modelo promovido a la Beta para Ganador, 1.er set, HÃ¡ndicap de sets y Tiebreak.
   - Totales y HÃ¡ndicaps de juegos aprobados para cotizaciÃ³n declarando explÃ­citamente el sesgo IID en documentaciÃ³n.
   - Artefactos sellados: `modelo_s3/predicciones_wf.parquet` (88.193 filas, sha256 `76bc7174...`), `modelo_s3/evaluacion_wf.json`, `modelo_s4/evaluacion_mercados_reserva_2025_2026.parquet` y `json`.


## 2026-11-07 - Tenis v2, Sprint 5: Cuotas y Referencia de Mercado (Tennis-Data y PropLine)

Decision: Implementar y evaluar el modulo de mercado y precios de referencia pre-partido (Â§B.4, Â§I.0, Â§I.1, Â§I.3, S5).
1. **Modulo de mercado (pps/tenis/src/tenis/mercado/)**:
   - devig.py: Des-marginado proporcional estricto, calculador de sobreprecio, conversiones de cuotas americanas y decimales, y rechazo tajante de datos absurdos (cuotas <= 1.0, americanas en (-100, 100), mercados de un solo lado).
   - propline.py: Adaptador offline sin red sobre qf.ingest.propline_shared. Filtros estrictos de calidad: exclusion de DFS y exchanges (EXCHANGE_OR_DFS), cuotas en juego o suspendidas, y descarte de eventos con parejas repetidas/ambiguas en la misma observacion.
   - 	ennis_data_hist.py: Carga y normalizacion de cuotas de ganador para 119.458 partidos (2000â€“2026), con seleccion de referencia de cierre segun Â§I.0 (PS hasta ene-2026; Avg/B365 desde feb-2026; clase de cierre 'b').
   - enlace.py: Enlace punto en el tiempo por circuito, jugadores normalizados (claves_apellido), y ventana temporal adaptativa (+-2 d para SofaScore con hora real; hasta 16 d para el inicio semanal de edicion TML).
   - liquidacion.py: Liquidacion estricta segun Â§I.3 basada exclusivamente en resultados propios (	enis.resultado). Regla de casa de referencia: completados liquidan todos los mercados; retiradas con >= 1 set liquidan ganador (gana quien avanza) y 1.er set (si termino), mientras que totales, handicaps y tiebreaks quedan nulos (None); retiradas en 1.er set y walkovers son nulos en todos los mercados. Prohibicion absoluta de leer la calificacion defectuosa de PropLine (lanza ValueError con prueba unitaria dedicada).
2. **Suite de pruebas unitarias (pps/tenis/tests/test_mercado_cuotas.py)**:
   - 14 pruebas aprobadas al 100%.
   - Reproduccion independiente del margen mediano de Pinnacle en Tennis-Data: 2,46% (0,0246, n > 90.000).
   - Reproduccion independiente del margen mediano de Pinnacle en el piloto de PropLine: 4,74% (0,0474, n = 76).
3. **Carga y enlace (pps/tenis/ops/cargar_precios.py)**:
   - 33.124 partidos de walk-forward enlazados con sus cuotas de cierre.
   - Artefactos: modelo_s5/precios_enlazados.parquet (88.193 filas) y modelo_s5/cobertura_cruce.json.
4. **Compuertas de Sprint 5 (pps/tenis/ops/evaluar_prospectivo.py)**:
   - **G-identidad**:
     * Cobertura en cuadro principal ATP: 90,0% global (12.443 / 13.820 partidos; 91,8% en 2024; 93,9% en 2025).
     * Cobertura en cuadro principal WTA: 86,7% global (11.678 / 13.471 partidos; 90,0% en 2024; 90,6% en 2025).
     * Prueba de sesgo de seleccion: en WTA, Delta log-loss entre cruzados y no cruzados = -0,0117 [IC95: -0,0291, +0,0046] (incluye 0, sin sesgo).
   - **G-cierre retrospectivo (ganador, clase b)**: PASA ROTUNDO en ambos circuitos:
     * ATP (n = 17.340 partidos con cierre): Delta log-loss combinado = +0,02373 [IC95: +0,02089, +0,02657]. Bate por casi 14 milesimas la brecha de Elo recalibrado (+0,03766 vs cierre). En la reserva 2025â€“2026: Delta log-loss = +0,02292.
     * WTA (n = 15.330 partidos con cierre): Delta log-loss combinado = +0,02835 [IC95: +0,02510, +0,03159]. Bate por mas de 7 milesimas la brecha de Elo recalibrado (+0,03549 vs cierre). En la reserva 2025â€“2026: Delta log-loss = +0,02824.
   - **PropLine piloto**: 2.130 mercados de ganador evaluados en local con 33 casas. Artefacto: modelo_s5/evaluacion_mercado.json.


## 2026-11-07 - Tenis v2, Sprint 6: Sellado criptografico, motor programado, alertas, salud, API v2 y localizacion

Decision: Disenar, implementar y verificar los componentes operativos para la puesta en servicio y cartelera publica de tenis ATP/WTA v2 (Â§I.1, Â§I.2, Â§I.4, S6).

1. **Sellado criptografico y contratos (`apps/tenis/src/tenis/sellado.py`)**:
   - `json_canonico`: Normalizacion determinista de JSON alineada al 100% con PostgreSQL (claves ordenadas, separadores estrictos `",", ":"`, formato de coma flotante sin notacion cientifica redundante).
   - `redondear_distribucion`: Redondeo estricto a 6 decimales de probabilidades en `DistribucionPartido`. Ajuste del residuo $1 - \sum p$ sobre el marcador de maxima verosimilitud (`argmax`) para garantizar suma identica a 1.0 (tolerancia $10^{-9}$) y recalculacion coherente de mercados derivados.
   - `sellar_pronostico`: Insercion atomica en `tenis.pronostico` calculando hash SHA-256 encadenado al hash previo de la cadena del partido. Rechazo tajante de cortes posteriores al inicio programado o sellos tardios (`ahora >= T_ref`).
   - `verificar_cadena`: Auditoria criptografica de integridad de la cadena SHA-256 sin roturas.
   - Pruebas en `apps/tenis/tests/test_sellado.py`: 6/6 aprobadas.

2. **Alertas operativas con deduplicacion estricta (`apps/tenis/src/tenis/alertas.py`)**:
   - Envio asincrono/sincrono a Telegram (`TG_ALERT_CHAT`) deduplicado por clave `(tipo, partido_id, fecha)`. Maximo 1 alerta por tipo, partido y dia para evitar inundacion.
   - Siembra inicial en memoria al arrancar el proceso.

3. **Monitor de salud y compuertas operativas (`apps/tenis/src/tenis/salud.py`)**:
   - Verificaciones automaticas: `comprobar_cadena` (integridad de la cadena SHA-256), `comprobar_frescura_capturas` (maximo 36 h sin capturas en `tenis_partido_historico`), `comprobar_tasa_sin_resolver` ($\le 2\%$ de partidos sin resolver a 48 h del inicio), y `comprobar_artefacto_activo` (existencia y frescura del modelo).
   - Generador `informe_salud_completo`.

4. **Motor programado de inferencia (`apps/tenis/src/tenis/motor.py`)**:
   - Inferencia por lotes sobre partidos pendientes con corte $T_{\text{ref}} - 60\text{ min}$.
   - Carga de hiperparametros congelados de `modelo_s3/hiperparametros.json` (incluyendo $c_{\text{inf}}$ de calibracion).
   - Pre-comprobacion de inicio para no sellar despues de $T_{\text{ref}}$.
   - Transaccion todo o nada por partido: si falla el sellado de un partido, se revierte sin afectar al resto.
   - Pruebas en `apps/tenis/tests/test_motor_alertas_salud.py`: 4/4 aprobadas.

5. **API v2 de Tenis (`src/qf/api/tenis_v2.py`) y registro en `src/qf/api/main.py`**:
   - Endpoints:
     * `GET /tenis/v2/cartelera?fecha=YYYY-MM-DD`: Cartelera diaria con partidos, cuotas de mercado de referencia, pronosticos sellados a tiempo, y metadatos de torneo y superficie.
     * `GET /tenis/v2/partido/{id}`: Ficha completa del partido con desglose de mercados, estado de sellado y cadena criptografica.
     * `GET /tenis/v2/metodologia`: Documentacion publica de la metodologia v2, hiperparametros congelados, sesgo IID declarado explicitamente (+0,736 ATP, +0,608 WTA) y compromiso de no-fuga y honestidad sin apuestas ficticias.
   - Errores HTTP limpios (400, 404, 502) y fixtures probados con Redis desacoplado. Pruebas en `tests/test_api_tenis_v2.py`: 3/3 aprobadas.

6. **Localizacion en 6 idiomas (`apps/tenis/src/tenis/l10n/`)**:
   - Diccionario `i18n.json` con 21 claves de terminologia tenistica (ganador, handicap, juegos, sets, tiebreak, etc.) en **es, en, pt, fr, it, de**.
   - Pruebas de paridad 100% simetrica de claves y placeholders en `apps/tenis/tests/test_mensajes_tenis.py`: 3/3 aprobadas.

7. **Operaciones, despliegue y compuertas (`apps/tenis/ops/`)**:
   - `Dockerfile.tenis-motor`: Imagen base Python 3.12 slim, usuario sin privilegios `qf`.
   - `imagen_actual` e `imagen_actual.anterior`: Versionado canonico de contenedores (`tenis-motor:v2.0-d63b8d7a`).
   - `cron_tenis.txt`: Tareas programadas de recoleccion (`flock -n`), motor programado a $T-60$ y comprobaciones de salud diarias.
   - `ensayo_operativo.sh` y `ensayo_vuelta_atras.sh`: Scripts shell de verificacion operativa y reversion atomica de imagen.
   - Auditoria `apps/tenis/ops/g_fuga.py` sobre 300 partidos estratificados:
     * **G-fuga**: PASA (0 violaciones de fuga temporal o causal).
     * **G-reproducibilidad**: PASA (0 discrepancias entre corridas independientes, hash 300 sellos idÃ©ntico: `3015ace3c087da4004c4e5c9cce1166167fc41088c04a9339f245647305e141d`).
     * **G-cordura**: PASA (Brier score muestra 300 = 0,22267 $\ge 0,18$; ATP 0,21544, WTA 0,23954).
     * Artefacto: `modelo_s6/g_fuga_resultado.json`.

## 8-nov-2026 · La web «se recargaba» cada 90 s
No era una recarga del navegador: el temporizador de `frontend/app.js` llamaba a `refreshPublicData()`, que vaciaba `publicData` y todas las cachés y repintaba antes de pedir nada, así que cada 90 s la página entera pasaba a «Consultando…», saltaba arriba y cerraba lo abierto. La consulta periódica ahora es silenciosa: deja lo que se ve, solo repinta si la respuesta cambió y un fallo puntual no tapa con error un dato que estaba bien. El vaciado completo se mantiene para el cambio de sesión y el botón «Actualizar», donde sí se espera. Medido en local contra los datos de producción: a los 83 s se piden los 8 recursos y no hay repintado.


## 8-nov-2026 · F1.1 del plan SEO: base técnica
Comprobado en producción: `pronosticosdeportivos.pro`, `www.` y `api.` devolvían la misma web con 200 y sin canonical, es decir, tres copias indexables; `robots.txt` era solo el bloque de Cloudflare y `sitemap.xml` daba 404 en JSON. Decisiones: (1) `www` redirige desde la app y no desde Caddy, para que un único despliegue de la API baste y no haya que tocar el proxy; (2) `api.` no se bloquea en `robots.txt` sino que se marca entera como `noindex`, porque si ya está indexada Google necesita rastrearla para ver la señal; el `Disallow` vendrá después; (3) el `noindex` va por primer segmento exacto, no por prefijo, para que una página pública futura como `/picks-del-dia/` no herede el de la ruta JSON `/picks`; (4) el 404 en HTML solo sale con `Accept: text/html` y fuera de las rutas privadas, porque `require_service`/`require_admin` devuelven 404 a propósito para no confirmar que existen; (5) el mapa no declara `lastmod` mientras no haya una fecha de cambio verificable. Las primeras pruebas de cabeceras ejecutaban handlers reales y tocaban la base local: se rehicieron sobre subrutas inexistentes, que ejercitan el middleware sin llegar a ninguna consulta.

## 8-nov-2026 · F1.2a: páginas de confianza con HTML desde el servidor
Primera tanda de páginas reales (metodología, juego responsable, sobre nosotros), con plantilla Jinja2 propia en vez de tocar `app.js`, que otras sesiones modifican a diario y choca en cada fusión; la SPA sigue intacta y las páginas son autónomas. Hallazgo que condiciona el texto: en los 365 lotes de `/chain` `published_ref` es nulo, o sea que el «testigo externo» (repositorio público con marca de tiempo de GitHub) que el README y el propio `/chain` dan por hecho no existe; la metodología lo dice como limitación y una prueba impide afirmar lo contrario hasta que sea cierto. Otras decisiones de contenido: la metodología admite que el modelo no supera de forma consistente al cierre del mercado (README, 22-sep) porque es lo que respaldan las mediciones y coincide con el enfoque «probabilidad calibrada, el mercado como referencia»; no se nombran los proveedores de datos; no se detallan los factores de los modelos de NBA y tenis porque solo hay un plan, no un modelo en producción. Recursos de ayuda verificados el 8-nov: FEJAR (900 200 225, en su web), Línea de la Vida (800 911 2000, por prensa que cita a CONASAMA), NCPG (**1-800-MY-RESET**: desde el 29-ene-2026 sustituye a 1-800-GAMBLER, que tras una sentencia de Nueva Jersey ya no es la línea nacional) y GambleAware (solo Gran Bretaña). `jugarbien.es` no resuelve y se descartó. El `lastmod` del mapa es la fecha de revisión que la página muestra, para que lo declarado al buscador y lo que lee la persona no puedan diferir.

## 8-nov-2026 · F1.2b: secciones con URL propia sin duplicar la lógica de datos
El plan decía «historial y portada con HTML desde el servidor», pero el historial de la SPA no sale de un endpoint: `allResults` mezcla fútbol, NBA y tenis en el navegador, y `/track-record` mide picks contra Pinnacle (la lógica antigua). Reproducirlo en Python habría duplicado una agregación de una página sobre dinero con riesgo de cifras distintas. Lo que de verdad bloqueaba a Google eran las URLs con `#`, no la falta de HTML pre-renderizado, así que se resolvió con URLs limpias por History API, `<head>` propio por ruta y un HTML inicial explicativo sin cifras. Decisiones: (1) las rutas sin URL propia (cuenta, acceso, pago) siguen con `#` para no tocar el retorno de Whop ni los correos; (2) `/alta-probabilidad/` del plan chocaba con el JSON público `/alta-probabilidad` (comparten primer segmento y el `noindex` va por segmento), así que la sección es `/pronosticos-alta-probabilidad/`; esa colisión la destapó una prueba que recorre todas las rutas de la app y que además encontró `/vendor/…` y el propio `/alta-probabilidad`, que no tenían `noindex`; (3) `ROUTE_PATH` en JavaScript y `SECCIONES` en Python están duplicados a propósito (el cliente necesita la tabla sin una petición) y una prueba compara ambos; (4) el título del servidor se conserva en la primera sección porque Google indexa el título renderizado y el de la SPA es corto. Limitación: no he podido probar la integración con `app.js` en un navegador porque la vista previa lee el `launch.json` del checkout principal y no el de este worktree.

Prueba en navegador de F1.2b (8-nov): destapó un fallo que las pruebas unitarias no cubrían: al volver con «atrás» a la sección que sirvió el servidor, el título se quedaba en el de la sección anterior, porque `render()` solo evitaba sobrescribir el título y no lo restauraba. Se guarda `SERVER_TITLE` al cargar y se restaura al volver. Otra trampa del propio entorno de prueba: el navegador servía un `app.js` en caché con la misma versión `?v=`, lo que primero hizo parecer que la corrección no funcionaba; en producción cada despliegue sube la versión. La app de prueba se arrancó con un lanzador que parchea el límite de peticiones y apunta `PG_DSN` a un puerto cerrado, para que ninguna petición tocara la base local.

Cobertura ampliada de F1.2b (8-nov): el mismo recorrido de navegación pasó 14/14 en Chromium 152 y Firefox 159, con sesión iniciada y con un pago simulado de extremo a extremo. Método: una página de verificación que ejecuta los pasos dentro de un iframe del mismo origen y envía su veredicto al servidor de prueba, lo que permitió leer el resultado en Firefox sin automatización externa. Trampas del propio arnés, para no repetirlas: el producto envía `X-Frame-Options: DENY` a propósito (se relajó solo en el lanzador de pruebas); un cambio de fragmento en un iframe no dispara `load` (hay que pasar por `about:blank`); `--dump-dom` no imprime nada en el Chrome nuevo (se usó un recolector que envía el DOM al servidor); y la API de cuentas guarda las sesiones en Redis (se usó un sustituto en memoria solo en el lanzador). Todo el entorno (esquema `qf_f12b_test`, cuenta de prueba, perfiles de navegador, servidor) se eliminó al terminar y el `search_path` nunca incluyó `public`.

Pie global de la SPA (8-nov): la SPA no tenía pie, solo pies internos de tarjetas, así que las páginas de confianza eran huérfanas (solo estaban en el sitemap). Se añadió `siteFooter()` con enlaces reales y el aviso +18, dentro de `.app-shell` y después del contenido: el shell es `display:block`, por lo que fluye bajo la ventana de Partidos sin alterar su altura. Los estilos van en `conversion.css` porque `membership.css`, `styles.css` y `future.css` están congelados por hash. En móvil hizo falta dejar hueco a la barra inferior fija (`padding-bottom` con `safe-area-inset-bottom`) y subir el área táctil de los enlaces de 21 a 37 px.

## 8-nov-2026 · Plan SEO y consentimiento de la medición web (F0)
La web es una SPA con rutas `#` y HTML vacío, así que para Google y para cualquier bot de redes solo existe `/`: el primer paso del plan es servir HTML completo desde el mismo FastAPI. Se descartan del plan original por contradecir la documentación: IndexNow para Google (no lo admite), la Indexing API (solo empleos y emisiones en directo), `lastmod` por minuto (solo cuenta si es verificable), la calculadora de Kelly con importes, los enlaces «dofollow» de plataformas de tipsters y traducir los 6 idiomas de golpe con un LLM. El contenido VIP no va nunca en el HTML público.

Consentimiento (F0): la web ya tenía un aviso opt-out (decisión del 15-oct), pero medía antes de elegir y un «Rechazar» no llegaba al servidor, que seguía enviando registro y compra a Meta. Se mantiene el opt-out del 15-oct donde la ley no exige lo contrario y se pasa a opt-in en EEE, Reino Unido, Suiza y país desconocido (el desconocido cuenta como europeo: no se puede afirmar lo contrario). La decisión viaja en una cookie propia para que el servidor la lea, y el único punto de corte es `meta_capi.enqueue`: devolver `None` desde `web_context` habría encolado el evento como evento de app. La decisión se guarda en el checkout de Whop porque el webhook de compra llega sin navegador. `membership.css` está congelado por hash a propósito (`original-css.test.mjs`): el ajuste de «Rechazar = Aceptar» se hizo en `conversion.css`. No se tocó `/legal/privacidad` (texto legal versionado).

Producción y `main` habían divergido en el frontend (retoques de copy copiados a mano al VPS el 8-nov frente al parley v2 de `main`; `conversion-views.js` daba 10 conflictos). El titular decidió que gana producción y, mientras este PR esperaba revisión, otra sesión lo resolvió en `main` (#282, «main alcanza a producción»), así que este PR conserva solo el consentimiento: al fusionar `main` se tomó su versión de `conversion-views.js` y de las pruebas. Nota para quien reconstruya el motivo: no eran dos copys del mismo texto sino dos implementaciones del parley v2 (`parleyV2View` en producción, `parleyV2Section` en `main`) y de los retos de la escalera; un `--theirs` por conflictos rompía el código (excepción en `parleyLegacyView`).

## 8-nov-2026 · Fusión de #286 y #287 a `main` (aún sin desplegar)
#286 (`e54511b1`) y #287 (`dfad23c6`) se fusionaron por squash tras CI en verde (12/12). Al estar #287 apilado sobre #286, el squash dejó `seo.py`, `main.py` y las notas en conflicto «falso»: `main` tenía #286 como un solo commit y la rama de #287 los commits originales, sin ancestro común para esos archivos. Antes de resolver se comprobó con hechos que el árbol de `main` era idéntico al de la rama de #286 (diferencia vacía, mismos sha256) y se resolvió quedándose con la rama de #287; después, la diferencia final frente a `main` coincidió bit a bit con lo que #287 añade sobre #286. Para la próxima vez con PR apilados: o se fusiona el de arriba primero, o se usa merge commit en el de abajo, o se aplica esa verificación. #283 se puso al día con `main` con la receta del plan de despliegue (6 archivos) y su resultado es idéntico en código a la fusión de prueba que pasó 2.104 pruebas de Python y 157 de frontend.

## 8-nov-2026 · Botón «Preferencias de medición» y dos fallos que solo aparecían al poder reabrir el aviso
Conectar `openPreferences()` al pie (`data-membership-action="ads-preferences"` en `siteFooter()`, atendido en `membership.js`, que ya importaba el módulo del Pixel: así el botón actúa sobre la MISMA instancia; un segundo import con otra `?v=` cargaría dos copias y «Aceptar» no activaría nada) hizo alcanzables dos caminos que el aviso de la primera visita nunca ejercitaba: (1) rechazar y luego aceptar en la misma visita no reactivaba el Pixel ya cargado, porque solo se cargaba si no lo estaba y Meta seguía en `consent revoke` hasta recargar (ahora `fbq('consent','grant')`); (2) una señal GPC/No rastrear del navegador no ganaba a un «Aceptar» desde preferencias, mientras el servidor (`meta_consent.py`) sí descarta esos eventos, de modo que cliente y servidor se contradecían (ahora, con la señal, el aviso solo informa y no ofrece aceptar). Dos de las tres pruebas nuevas fallan contra la versión anterior de `meta-pixel.js`. Lección: al exponer un camino nuevo a código antiguo, probar también los estados que antes no se podían alcanzar. De paso se puso al día `tareas.md` (varias líneas ya hechas seguían abiertas tras el despliegue) y las filas F0/F1 del plan.

## 9-nov-2026 · Cascada de cuotas PropLine → The Odds API → SportsAPIPro
El titular pidió que, si PropLine no tiene una cuota (fútbol, NBA y tenis, todos los mercados), entre The Odds API y, si a esta se le acaban los créditos o tampoco la tiene, SportsAPIPro. Decisiones clave: (1) el fútbol queda en capa de consulta, porque motor, picks, escalera y alta probabilidad filtran `odds_snapshots` por `source='propline'` y un respaldo ahí tocaría el pipeline sellado; el respaldo vive en cachés JSON que solo lee la API. (2) SportsAPIPro solo da la cuota de ahora de una casa, así que su recepción es siempre posterior al sello: se marca `post_sello`, se muestra con su hora real y la regla de publicación la ignora (no se puede probar que existiera al sellar). (3) «Sin tope» para SportsAPIPro, pero cada hueco se intenta como mucho 2 veces por nivel y solo si el partido no ha empezado; antes el respaldo repetía la petición de pago cada 10 min mientras el hueco existiera. (4) El respaldo corre en un contenedor efímero con la imagen del worker (como el parley), no dentro del worker: el worker no tiene los montajes de cohortes NBA ni de sellos de tenis, así que su cron `--auto` nunca habría visto un hueco. (5) La lectura de `cuotas_respaldo` en la API no puede arrastrar la base de datos: el import del módulo del once es perezoso.

## 9-nov-2026 · TheRundown como cuarto nivel de la cascada de cuotas
El titular pidió TheRundown (cuenta Free) como último respaldo para fútbol, NBA y tenis. Verificado con su clave antes de implementar: la cuenta Free no tiene cuota de entrada ni de salida (`openers`/`closing` dan 403, requieren Starter), solo trae tres casas de EE. UU. y partido completo, y la consulta sin `main_line=true` cuesta 24 veces más (3.495 frente a 147 puntos en 8 eventos de NBA), así que solo se encuentra la línea principal de cada casa. Lo más importante: su licencia Free prohíbe mostrar los datos a usuarios finales, guardarlos más de 24 h y entrenar con ellos. Se le planteó al titular y decidió mostrarlas ya, asumiendo el riesgo; por eso las entradas caducan a las 24 h, nada se archiva y existe `CUOTAS_THERUNDOWN_MOSTRAR` para apagarlas sin tocar código. Se trata igual que SportsAPIPro: cuota de ahora, posterior al sello, `post_sello`, ignorada por la regla de publicación. La clave vive en un archivo aparte (`therundown.env`), no en el `.env` general ni en el repositorio.

## 11-nov-2026 · Estabilidad CI (`test_estres.py`), cierre de pendientes y diseño de `/control/configuracion`
- **IndexNow en VPS:** verificado sin modificar el crontab (`11,41 * * * * ... # quantfut-indexnow` ya activo desde 2026-11-09 04:25 UTC); `clave.txt` sirve HTTP `200`, `indexnow.log` registra lotes `200` (`sitemap: 71`, `0` fallidas) y `--enviar` sin cambios dio `pendientes: 0`. Actualizada la línea obsoleta en `harness/tareas.md`.
- **Limpieza de los 7 worktrees viejos (`PENDIENTES.md`):** quitadas las carpetas y uniones `.venv` residuales (sin tocar `.venv` raíz) tras comprobar `refs/rescate/wt-*` y `todo_pendiente_20261110.bundle`.
- **Fallo intermitente de `apps/nba/tests/v2/test_estres.py`:** la prueba usaba `reloj = datetime.now(UTC)` y fijaba `recibido_en` de los partidos históricos a las `06:00 UTC` del día siguiente. Entre `04:00` y `06:29 UTC`, `reloj.astimezone(motor.ET).date()` ya cruzaba la medianoche ET y la víspera quedaba en el futuro respecto a `corte = reloj - 30 min`, causando 15 falsos `sin_hora` en `CANDIDATOS` (`run 42962886704` a las `05:06 UTC`). **No se puede sustituir `datetime.now(UTC)` por un reloj fijo antiguo** porque `sellado.sellar()` valida contra `clock_timestamp()` real de Postgres (`el partido ya empezó antes de persistir`), así que se mantiene `reloj = datetime.now(UTC)` por defecto con parámetro opcional `reloj` y se acota `limite_final = reloj - timedelta(hours=1)` al sembrar la historia; añadida prueba parametrizada de regresión (`05:15 UTC`, `06:15 UTC`, `04:15 UTC`) con `simulacro=True`.
- **Arquitecto (`CLAUDE.md`):** añadidas las decisiones aprobadas por el titular (textos ES/EN, CSP estricta sin beacon CF, 19 lotes históricos en `historico_sin_publicar/`) y el diseño previo de `/control/configuracion` (páginas base + traducción por API Market + usuarios sociales) en `harness/tareas.md` en espera de aclaraciones antes de implementar.
- **Panel `/control/configuracion` + APIMart (`feat/control-configuracion-web`):** implementado con PostgreSQL como fuente editable (`db/110_web_config.sql`), cliente OpenAI-compatible en `src/qf/api/apimart.py` (cifrado AES-GCM en `apimart_key_enc` sin exposición en GET), catálogo inicial sembrado desde todas las páginas reales (`ui:frontend`, 9 `spa:*`, 3 `pagina:*`, 3 `legal:*`, 3 `tool:*`, 3 `sport:*`), traductores dinámicos de `idiomas.py` (`registrar_traductor`) para no publicar en sitemap/`hreflang` páginas SPA o legales aún sin traducir, endpoint ligero `GET /web/config` e hidratación segura en `frontend/{conversion.css,rutas.js,app.js}`. Verificado en local con `npm --prefix frontend run check` (`238/238`) y `scripts/test_local_windows.ps1` (`2671 passed, 130 skipped`).


## 14-nov-2026 · Rediseño CyberCore Mobile: F3c — Mercados y detalle
- **Hero de Mercados:** insignia «MODELO ACTIVO» con punto verde y glow, cifra grande Rajdhani bold 54 px con el total de familias en el radar, texto de evidencia histórica, píldora con acierto `{won}/{total} publicados acertados · {pct} %` y radar animado (`RadarClock` / `_RadarPainter`).
- **Rejilla 2 columnas `MarketTile`:** bordes redondeados 16 dp con esquina y fondo con gradiente tintado por color de familia (`marketLook`), anillo `QfRing` con % o «–» cuando no hay publicaciones, icono de la familia, título Rajdhani, contador «Abiertos N · Resueltos M», indicador «Publicado won/cases», fila de 10 puntos (`_TenDotsRow` con círculos llenos según tasa de acierto y huecos pendientes) y fila «HOY» con avatares solapados (hasta 4 escudos/logos de 26 dp).
- **Pestañas internas por deporte `QfTabs`:** fútbol (`PARTIDO | GOLES`), NBA (`PARTIDO | JUGADORES`), tenis (`PARTIDO | JUEGOS`) con filtrado dinámico de familias y avatares según el catálogo del modelo.
- **Detalle de mercado `MarketScaffold`:** cabecera CyberCore con botón atrás, título Rajdhani 18 dp, subtítulo mono con deporte y categoría, insignia verde `LÍNEA CONFIRMADA` con acceso a la hoja `showLinesSheet` de líneas validadas.
- **Tarjeta de acierto `MarketRateCard`:** esquinas cortadas 12 dp con líneas de barrido decorativas (`_ScanPainter`), columna izquierda Acierto Global (32 px mono cyan con brillo y desglose won/cases), columna derecha Hoy (32 px mono blanco con pronósticos del día), y botón de líneas validadas.
- **Pestañas Hoy / Anteriores y contenido:** `QfTabs` («HOY (n) · ANTERIORES»), tarjetas `MarketPickCard` y `MarketLockedCard` con `CutCornerBorder(cut: 8)`, insignias de resultado («Acertó», «Falló», «Anulado»), cuota y casa de apuestas, y barra inferior fija `_MarketBottomBar` con botón verde `DESBLOQUEAR · {coste}` y botón VIP amarillo.
- **Pruebas y verificación:** 581 tests pasando en verde (`flutter test --no-pub`). `flutter analyze --no-pub` limpio (0 issues).


## 14-nov-2026 · Rediseño CyberCore Mobile: F3d — Coins y Movimientos
- **Hero de Coins (`_Hero`):** borde amarillo `CutCornerBorder(cut: 16, side: BorderSide(color: Color(0x73FCEE0A)))`, fondo `QfColors.surface` con scan lines amarillas tenues (`_YellowScanlinesPainter`), saldo en 48 px Mono bold en amarillo `QfColors.yellow` con sombra de brillo, avance en porcentaje `realPercent(progress.fraction)`, barra `SegmentedBar` en amarillo con 5 pips, y chips `_HeroChip` para racha de días y tasa de conversión de pronósticos.
- **Asistencia diaria (`_AttendanceCard`):** tarjeta con `CutCornerBorder(cut: 10)`, 7 casillas (`coins-day-$i`) con borde verde `QfColors.cta` en hoy, fondo tintado y check verde en días completados, y botón verde «Marcar asistencia · +N» con texto oscuro (`QfColors.onCta`), o cuenta atrás con reloj mono cuando ya se reclamó hoy.
- **Acciones y ganar monedas:** tarjetas con cortes CyberCore para ofertas (`_OffersCard` con cohete cian y botón «Ver ofertas»), videos (`AdsCard` con icono cian de video y control de cooldown/tope), e invitación (`_InviteCard` con código mono, botón copiar, compartir y campo de pegado con validación).
- **Nueva pantalla Mis Movimientos (`MovimientosScreen`):** cabecera con botón atrás y título `MIS MOVIMIENTOS`, tarjeta de resumen de 3 columnas (SALDO en mono 30px amarillo bold con glow, GANADAS en mono 18px verde y GASTADAS en mono 18px gris, calculadas sumando el ledger visible), lista de movimientos agrupada por día (`HOY`, `AYER`, `ANTERIORES`) con icono temático por tipo en caja cortada (`_MovementIcon`), importe mono (+verde / −gris), botón «VER MÁS / VER MENOS» (5 a todos), y estado vacío con acción para ganar monedas. Fila de acceso «Mis movimientos» en `RewardsScreen`.
- **Celebración de monedas (`CoinBurst`):** actualizado con amarillo `QfColors.yellow` y tipografía Rajdhani display bold.
- **Internacionalización y pruebas:** nuevas cadenas en los 6 idiomas (`rewardsLedgerBalance`, `rewardsLedgerEarned`, `rewardsLedgerSpent`, `rewardsLedgerEarlier`). Pruebas unitarias completas en `test/coins_ui_test.dart`, `test/rewards_ads_card_test.dart` y nueva suite `test/movimientos_ui_test.dart` pasando al 100% (incluyendo pruebas sin desbordes a 320 px y 390 px). `flutter analyze --no-pub` limpio (0 issues).

## 14-nov-2026 · Rediseño CyberCore Mobile: F3e — Perfil, Preferencias, Avisos, Menú y Guía
- **Tarjeta de cuenta CyberCore (`LiveProfileScreen`):** avatar 46x46 con corte CyberCore e iniciales en mono cian, email enmascarado (`ju•••@correo.com`), insignias `PLAN GRATUITO` / `ACCESO VIP` y `VERIFICADO` / `PENDIENTE`, botón amarillo `VER PLANES VIP` de 48 dp, acción primary de `Actualizar mi acceso` para cuentas autenticadas, filas de preferencias (`Notificaciones`, `Idioma`, `Formato de cuotas`, `Privacidad y medición`), versión comprobable con `AppUpdate` y botón de cerrar sesión en magenta.
- **Mis deportes (`MySportsSection`):** icono de arrastre, icono de deporte en cian o apagado según visibilidad, etiqueta `Beta`, chip cian «POR DEFECTO» en el primer elemento activo, botones subir/bajar con área táctil accesible >= 44 dp, e interruptor `QfSwitch` con área táctil >= 44 dp.
- **Menú «Más» modal (`showMoreSheet`):** hoja inferior con corte CyberCore de 18 dp, cabecera con logo QUANTFUT y botón de cierre, fila destacada de Acceso VIP en amarillo, y secciones en cian `// APRENDE` (Guía de pronósticos), `// APP` (Mis deportes, Evaluar, Compartir), `// LEGAL` (Términos, Privacidad) y aviso de responsabilidad.
- **Preferencias y Bandeja de Avisos (`FirebasePreferencesScreen`, `FirebaseInbox`):** top bar Rajdhani de 56 dp, secciones en cian `// NOTIFICACIONES`, `// IDIOMA`, `// MEDICIÓN Y DIAGNÓSTICO`, `// TUS DERECHOS`, interruptores de analítica, diagnóstico y anuncios de Meta con botón «VER MÁS / VER MENOS», eliminación de cuenta en magenta, y bandeja con chips de filtro por deporte (`TODOS`, `FÚTBOL`, `NBA`, `TENIS`), insignia no leídos y estado vacío CyberCore.
- **Guía ilustrada (`GuideScreen`):** 6 temas con selector scrollable y diagramas visuales CyberCore adaptativos (probabilidad con cajas responsivas >= 320 px, cuotas decimales con barras comparativas, línea temporal de sellado con gradiente, fórmula multiplicativa de parley, barra de progreso de escalera con escalón en juego, e insignia 18+ con reglas de juego responsable).
- **Internacionalización y pruebas:** 9 nuevas claves l10n en 6 idiomas (`es`, `en`, `pt`, `fr`, `it`, `de`). Nueva suite de pruebas `test/guide_and_menu_test.dart` y cobertura completa en `test/profile_sports_test.dart`, `test/inbox_sport_test.dart`, `test/consent_defaults_test.dart`, `test/sport_catalog_ui_test.dart` y `test/product_navigation_test.dart` pasando al 100% (73/73 tests). `flutter analyze --no-pub` limpio (0 issues).

## 14-nov-2026 · Rediseño CyberCore Mobile: F4g — H2H
- **Componente unificado `QfH2hView` (`lib/product/qf_h2h_view.dart`):** utilizado para la pestaña H2H en los 3 deportes (fútbol, NBA y tenis).
- **Tarjetas de resumen superior:** tarjetas con borde cian tenue y fondo surface, avatares de 44 dp con iniciales/foto o 'X' en empates, gran cifra en JetBrains Mono 26 bold cian (`QfColors.cyan`) y etiqueta en Rajdhani 11 bold slate (`QfColors.slate`). Muestra 2 tarjetas en tenis y NBA, y 3 tarjetas en fútbol (local, empates, visitante).
- **Barra proporcional `QfStackedBar`:** barra apilada de 8 dp de altura que muestra las proporciones relativas de victorias (y empates en fútbol). Se oculta automáticamente cuando no hay enfrentamientos registrados (suma total = 0).
- **Lista de partidos y cabecera:** cabecera `ÚLTIMOS ENFRENTAMIENTOS` en Rajdhani 13 bold, contenedor con borde `QfColors.border`, filas de 48 dp mínimo con fecha en mono 11 slate, marcador/enfrentamiento en 13 semibold, avatares de los rivales y caja de insignia del ganador/empate en mono 11 cian con borde (`MAL`, `DET`, `EMP`, etc.).
- **Estado «Primer duelo» (Tenis 0–0):** coincidente exactamente con `PartidoTenis.dc.html` y la referencia visual `capturas/PartidoTenis.png`. Presenta las 2 tarjetas de los jugadores con marcador `0`, cabecera `ÚLTIMOS ENFRENTAMIENTOS`, y una fila especial con fecha `—`, texto `Primer duelo entre ambos` e insignia `0–0` con el avatar del jugador.
- **Internacionalización y pruebas:** 4 nuevas claves de traducción añadidas en los 6 idiomas (`h2hRecentMatches`, `h2hFirstDuelRow`, `h2hDraws`, `h2hDrawBadge`). Nueva suite unitaria y widget `test/sport_h2h_test.dart` (6 pruebas) cubriendo tenis 0–0, tenis con partidos, NBA H2H, fútbol H2H, responsive a 320, 360 y 390 dp sin desbordes, y traducciones en los 6 idiomas. 653 tests pasando al 100% en la app. `flutter analyze --no-pub` limpio (0 issues).

## 14-nov-2026 · Rediseño CyberCore Mobile: F5a — Desbloquear
- **Hoja inferior `QfUnlockSheet` (`lib/product/qf_unlock_sheet.dart`):** sustitución de los dos diálogos anteriores en `live_shell.dart` por la hoja inferior modal CyberCore `QfBottomSheet` con las dos variantes de diseño coincidentes con `capturas/Desbloquear.png` y `capturas/DesbloquearSinMonedas.png`.
- **Variante «Con saldo»:** icono 44×44 con esquina cortada y candado abierto en verde (`QfColors.green`), título `DESBLOQUEAR PRONÓSTICO` y subtítulo `Se abre al instante`. Tarjeta de preview del partido con dos escudos/avatares solapados (38 dp, margen −8 dp), liga y fecha en mono slate, enfrentamiento, selección difuminada con `ImageFilter.blur` en cian Rajdhani 15 y badge VIP amarillo. 3 viñetas con tick verde (`El pronóstico, su probabilidad y la cuota`, `Análisis, cara a cara y alertas del partido`, `Se queda abierto para este partido`).
- **Bloque de costo y saldo:** contenedor con borde amarillo 35% y fondo amarillo 5%, valores numéricos en JetBrains Mono 26 bold (`COSTO {cost} MONEDAS` vs `TU SALDO {saldo}`), barra `QfPips` de 12 casillas proporcionales (saldo restante en amarillo, coste a gastar en cian con borde) y leyenda mono `Te quedarán {quedan} monedas`.
- **Botón CTA con saldo:** botón verde de 54 dp mínimo con gradiente `qfGreenGradient`, corte de esquina 8 dp, icono de candado y texto `DESBLOQUEAR · {cost} MONEDAS` conservando la clave de prueba obligatoria `ValueKey('unlock-confirm')`. Manejo dinámico de errores: si la API responde `monedas_insuficientes`, conmuta en caliente a la variante sin saldo sin cerrar abruptamente la lámina.
- **Variante «Sin saldo»:** candado en magenta (`QfColors.magenta`), título `TE FALTAN {faltan} MONEDAS`, subtítulo `Gana monedas en unos minutos o hazte VIP`, barra de 12 pips (saldo en amarillo, faltantes en magenta con borde) y leyenda `Necesitas {cost} · tienes {saldo}`. Tres atajos rápidos (+5 video, +10 asistencia, +200 ofertas) que dirigen a Coins, y botón verde CTA `GANAR {faltan} MONEDAS` con `ValueKey('need-coins-go')`.
- **Salida VIP:** tarjeta amarilla CyberCore con corona, titular `O desbloquea todos con VIP` y subtítulo dinámico con el precio mensual real del plan más corto (`Sin gastar monedas · desde $X al mes`) o fallback `Sin gastar monedas` si no hay precios disponibles. Al tocar abre `LiveVipScreen`.
- **Internacionalización y pruebas:** 21 nuevas cadenas l10n añadidas a los 6 idiomas (`es`, `en`, `pt`, `fr`, `it`, `de`). Nueva suite de pruebas `test/unlock_sheet_test.dart` (6 pruebas) cubriendo variante con saldo, variante sin saldo, fallback sin precio, transición dinámica por fallo de saldo en API, 6 idiomas y responsive a 390×844, 360×800 y 320×640 dp. 659 tests pasando al 100% en la app (`flutter test --no-pub`). `flutter analyze --no-pub` limpio (0 issues).

## 14-nov-2026 · Rediseño CyberCore Mobile: F5b — VIP
- **Pantalla VIP CyberCore (`lib/product/live_vip.dart`) y panel de prueba (`lib/product/vip_performance.dart`):** rediseño completo de la experiencia de suscripción VIP conforme a `capturas/Vip.png` y `pantallas/Vip.dc.html`.
- **Cabecera y tarjetas de deporte:** Top bar 56 dp con corona amarilla y texto Rajdhani `ACCESO VIP` con botón de cierre 44×44 dp. 3 tarjetas deportivas superiores con acierto registrado en ventana temporal (`FÚTBOL · 30 DÍAS`, `NBA · 7 DÍAS`, `TENIS · 7 DÍAS`), iconos 56×56 dp (circular para tenis), porcentajes mono y recuentos de aciertos preservando las protecciones de test.
- **Hero y panel de rendimiento:** Hero Rajdhani 28 bold con remate en cian `DESBLOQUEADOS.` y subtítulo dinámico con recuento de pronósticos. Panel `VipPerformancePanel` con dos tarjetas de prueba:
  - **Ayer:** anillo de 54×54 dp dibujado con `CustomPainter` (verde `#05ffa1` aciertos / magenta `#ff2a6d` fallos), porcentaje de acierto central y desglose de aciertos/fallos.
  - **7 Días:** gráfico de 7 barras verticales apiladas de aciertos ganados/perdidos con borde cian de 2 dp en el día actual (hoy) y porcentaje global en cabecera.
- **Selector de planes:** Lista de opciones con esquinas cortadas `CutCornerBorder(cut: 10)`, radio button estilizado, cálculo dinámico de ahorro relativo (`AHORRA X%`) respecto al plan más corto, desglose de precio mensual/diario equivalente, badge `MEJOR PRECIO` en el plan óptimo, semántica de botón/selección y claves de prueba `vip-plan-best` y `vip-plan-$index`. Preselección del plan más largo al abrir.
- **Beneficios y comparativa plegable:** 4 filas de beneficios CyberCore (picks del día, escalera/parley, props NBA, alertas) y botón conmutador `VER GRATIS VS VIP` / `OCULTAR COMPARACIÓN` que despliega `VipFeatureComparison`: tabla de 6 filas que contrasta Free vs VIP con marcas de verificación, candados y cabecera VIP cian.
- **Sellos de confianza y FAQ:** 3 sellos en píldoras oscuras (sellado previo al partido, cancelación en cualquier momento y pago gestionado por la tienda según plataforma iOS/Android). Acordeón interactivo de 5 preguntas frecuentes con notas estadísticas. Botón de refresco para cuentas VIP existentes (`Actualizar mi acceso`).
- **Barra de acción fija inferior:** Botón verde CTA `EMPEZAR VIP {plan} · {precio}` de 54 dp mínimo con gradiente `qfGreenGradient` (`ValueKey('vip-subscribe')`), frase explicativa de renovación automática en la tienda, enlaces de acción a `Restaurar compras` y `Política de privacidad` (`https://pronosticosdeportivos.pro/legal/privacidad`).
- **Internacionalización (l10n):** 63 nuevas claves traducidas a los 6 idiomas (`es, en, pt, fr, it, de`) en `app_*.arb` validadas por `l10n_test.dart` y `l10n_runtime_test.dart`.
- **Pruebas y Verificación:**
  - Nueva suite `test/vip_screen_test.dart` (8 pruebas): selección de planes, cálculo de ahorros, equivalencias mensuales/diarias, botón de comprobación para usuarios VIP, fallos de tienda, 6 idiomas y responsive a 390×844, 360×800 y 320×640 dp.
  - Verificadas suites existentes `test/vip_sports_test.dart` (5 pruebas) y `test/product_navigation_test.dart`.
  - Suite completa de la app en verde: **667/667 tests pasados**.
  - `flutter analyze --no-pub`: **0 issues**.

## 14-nov-2026 · Rediseño CyberCore Mobile: F5c — Idioma, Bienvenida y Acceso
- **Selección de Idioma (`lib/l10n/language_selection_screen.dart`):** rediseño completo coincidente con `capturas/Idioma.png` y `pantallas/Idioma.dc.html`. Cabecera animada con órbitas concéntricas (`_OrbitsPainter`), caja de 68×68 dp con esquina cortada y globo terráqueo, titular Rajdhani «SELECCIONA TU IDIOMA» y badge de configuración en cian. 6 filas de idioma de 58 dp mínimo con código en caja mono (`ES`, `EN`, `PT`, `FR`, `IT`, `DE`), nombre nativo, liga correspondiente, etiqueta «DETECTADO» en el idioma del dispositivo y marca de verificación `Icons.check` en la selección activa.
- **Pantalla de Bienvenida (`lib/onbonding_screen/second_screen.dart` y `lib/product/welcome_art.dart`):** 5 pantallas interactivas con ilustraciones CyberCore nativas en `FittedBox` adaptable que garantizan ausencia de desbordes en cualquier tamaño de pantalla (390×844, 360×800 y 320×568 dp):
  - **Diapositiva 0:** 3 tarjetas deportivas (fútbol rotada −6°, tenis rotada +6°, y NBA central elevada con sombra cian resplandeciente) más barra inferior de 3 proporciones (58 cian, 24 pizarra, 18 atenuado).
  - **Diapositiva 1:** mini radar pentagonal de 5 ejes (Ataque, Creación, Remate, Córners, Defensa) con polígono del equipo A en cian sólido, equipo B en pizarra punteado y 3 pestañas CyberCore (`FORMA`, `CARA A CARA`, `ESTADÍSTICAS`).
  - **Diapositiva 2:** cuadrícula 2×3 con 6 fichas de mercados (`CÓRNERS`, `HÁNDICAP ASIÁTICO`, `DOBLE OPORTUNIDAD`, `PROPS DE JUGADORES NBA`, `JUEGOS TOTALES · TENIS`, `AMBOS MARCAN`), cada una con su anillo cónico de porcentaje y cifra en JetBrains Mono.
  - **Diapositiva 3:** anillo de acierto del 76% (verde aciertos / magenta fallos) con recuento de 16 aciertos y 5 fallos, más tarjeta de historial con 3 partidos (Mallorca-Córdoba GANADO, Fritz-Musetti GANADO, Heat-Lakers FALLADO) con iconos de verificación/cruz.
  - **Diapositiva 4:** caja cortada 74×74 dp con escudo e iluminación cian, tarjeta de probabilidad al 62% con barra segmentada de 10 casillas y advertencia amarilla `NO ES UNA CERTEZA`.
  - **Controles de navegación:** contador superior `1 / 5` .. `5 / 5` en JetBrains Mono y enlace `SALTAR`; barra de puntos `QfStepDots` táctiles de 44×44 dp accesibles; botón verde CTA de 54 dp mínimo con gradiente `qfGreenGradient` (`SIGUIENTE` / `EMPEZAR`).
- **Pantalla de Acceso (`lib/core/access_screen.dart`):** cabecera 56 dp con marca QUANTFUT y selector compacto de idioma; carrusel superior con 3 tarjetas deportivas decorativas, kicker en cian, título Rajdhani 26 bold, descripción y puntos de navegación táctiles 30×44 dp; tarjeta inferior fija con sombra cian, título `Inicia sesión para continuar`, badges «GRATIS PARA EMPEZAR» (verde) y «SIN TARJETA» (atenuado), botón Google blanco oficial (`OutlinedButton` de 54 dp con `GoogleLogo`), casilla 18+ con enlaces a Términos y Privacidad, error en línea inmediato si no se marca la casilla (sin apagar el botón) y pie de aviso informativo legal.
- **Internacionalización (l10n):** 23 nuevas claves traducidas a los 6 idiomas (`es, en, pt, fr, it, de`) en `app_*.arb` validadas por `l10n_test.dart` y `l10n_runtime_test.dart`.
- **Pruebas y Verificación:**
  - `test/language_selection_test.dart`: 10/10 tests pasados.
  - `test/access_screen_test.dart`: 15/15 tests pasados en todos los idiomas y resoluciones (390×844 y 320×568 dp).
  - `test/consent_defaults_test.dart`: 3/3 tests pasados.
  - `test/app_smoke_test.dart`: 4/4 tests pasados.
  - `test/l10n_test.dart`: 6/6 tests pasados.
  - Suite completa de la app en verde: **667/667 tests pasados**.
  - `flutter analyze --no-pub`: **0 issues**.




## 14-nov-2026 · Rediseño CyberCore Mobile: F5d — Actualización y Privacidad
- **Diálogos de Actualización (`lib/core/app_update.dart`):** rediseño completo de `AppUpdateDialog` conforme a `capturas/Actualizacion.png` y `capturas/ActualizacionObligatoria.png`.
  - Caja de icono 56×56 dp con esquina cortada (`CutCornerBorder(cut: 8)`), fondo `QfColors.surfaceElevated`, icono de flecha hacia arriba cian (`QfColors.primary`) y resplandor cian.
  - Título Rajdhani 20 bold en mayúsculas (`ACTUALIZACIÓN DISPONIBLE` u `OBLIGATORIA`).
  - Badge verde mono con borde (`VERSIÓN {version}`) con preservación de contrato de búsqueda en tests.
  - Mensaje descriptivo con estilo CyberCore legible.
  - Botón primario `FilledButton` de altura >= 44 dp con clave `ValueKey('update-now')`, fondo cian `QfColors.primary` y texto negro bold.
  - Botón secundario `TextButton` (`updateLater`) cuando la actualización es opcional, oculto cuando es obligatoria.
  - Retención de tipo raíz `AlertDialog` con borde `CutCornerBorder(cut: 16)` y preservación del bloqueo de retroceso `PopScope(canPop: !widget.update.required)`.
- **Aviso de Privacidad (`lib/product/live_shell.dart`):** rediseño de `showPrivacyNotice()` conforme a `capturas/PrivacidadActualizada.png`.
  - Caja de icono 56×56 dp con esquina cortada, icono de escudo cian y resplandor cian.
  - Título Rajdhani 20 bold en mayúsculas `ACTUALIZAMOS LA PRIVACIDAD`.
  - 2 viñetas informativas con fondo oscuro y borde cian atenuado:
    1. Suscripciones mediante Google Play / App Store con icono verde `Icons.check_circle_rounded`.
    2. Meta y analíticas de marketing con icono amarillo `Icons.check_circle_rounded`.
  - Párrafo explicativo legal con tipografía muted legible.
  - Botón primario verde CTA de 48 dp con gradiente `qfGreenGradient` (`ENTENDIDO`).
  - Botón secundario delineado en cian (`OutlinedButton`) con borde cian para `LEER LA POLÍTICA · AJUSTAR PREFERENCIAS`.
- **Internacionalización (l10n):** 5 nuevas claves traducidas a los 6 idiomas (`es, en, pt, fr, it, de`) en `app_*.arb`: `privacyBullet1`, `privacyBullet2`, `privacyReadAndAdjust`, `updateVersion`, `updateRequiredTitle`.
- **Pruebas y Verificación:**
  - `test/app_update_test.dart`: 6/6 tests pasados (versión, diálogo opcional, diálogo obligatorio sin botón más tarde, fallback a tienda web, estado de error y formato de versión).
  - `test/l10n_test.dart`: 6/6 tests pasados en todos los idiomas.
  - Suite completa de la app en verde: **667/667 tests pasados**.
  - `flutter analyze --no-pub`: **0 issues**.


## 14-nov-2026 · Rediseño CyberCore Mobile: F6 — Imágenes (cliente)
- **Reglas únicas de imagen en toda la app (`lib/product/sport_images.dart`, `lib/product/live_widgets.dart`, `lib/product/home_sport.dart`):**
  - **Personas (`QfAvatarKind.person` / `AvatarShape.circle`):** contenedor circular `Clip.antiAlias` con fondo `QfColors.surface2`, aro cian perimetral de 2 dp (`QfColors.cyan`), `BoxFit.cover` centrado en el tercio superior del rostro (`Alignment(0, -0.7)`). En caso de error o ausencia de imagen, iniciales en Rajdhani 700 (`qfTitleFont`) en cian y bandera de país si corresponde.
  - **Escudos y logos (`QfAvatarKind.logo` / `AvatarShape.contain`):** formato cuadrado en `BoxFit.contain` con padding perimetral de 2 dp, sin aro cian ni recorte circular. En caso de ausencia de imagen, iniciales en JetBrains Mono (`qfMono`) atenuadas sobre tarjeta `surface2` con bordes redondeados.
  - **Eficiencia y dimensionamiento:** decodificación optimizada mediante `cacheWidth` y `cacheHeight` al triple del tamaño visual renderizado (`(size * 3).clamp(16, 1024)`), reduciendo la huella de memoria sin degradación visual en pantallas de alta densidad (390×844 y 360×800).
- **Catálogo de Imágenes (`ImageCatalog`):**
  - Extendido para soportar el bloque `tenis_sofascore` (F7b) prefiriéndolo sobre el catálogo histórico de Wikimedia (`tenis`).
  - Soporte de nombres invertidos comunes en tenis (`"Alcaraz Carlos"`, `"Alcaraz, Carlos"`, `"De Minaur Alex"` frente a `"Carlos Alcaraz"`, `"Alex De Minaur"`).
  - Manejo estricto de duplicados: las listas en SofaScore (ej. `Coleman Wong` con múltiples IDs de jugador) se resuelven a `null` para desplegar iniciales, garantizando que nunca se muestre la imagen de otra persona.
  - Jugadores sin registro de imagen (ej. `Ruien Zhang`) caen limpiamente a iniciales.
- **Pruebas y Verificación:**
  - Suite `test/sport_images_test.dart` ampliada a 13 pruebas: persona vs logo, fallback con tipografía y borde cian, bandera de país, preferencia SofaScore, nombres invertidos, duplicados, sin imagen, URLs maliciosas/inseguras, y resiliencia offline/404 sin iconos rotos.
  - Verificadas todas las suites existentes (`home_sport_test.dart`, `sport_detail_test.dart`, etc.).
  - Suite completa de la app en verde: **673/673 tests pasados**.
  - `flutter analyze --no-pub`: **0 issues**.


## 14-nov-2026 · Rediseño CyberCore Mobile: F8 — Cierre y release
- **Cierre del rediseño CyberCore de QuantFut:**
  - **Versión oficial:** código de versión actualizado a `1.2.0+13` en `apps/mobile/pubspec.yaml` para el nuevo release CyberCore.
  - **Icono adaptativo:** fondo actualizado a `#07080C` en `android/app/src/main/res/values/colors.xml` para alineación visual con el tema oscuro CyberCore de la aplicación.
  - **Documentación histórica:** `apps/mobile/docs/REDISENO_NBA_TENIS_20261030.md` actualizado con aviso de sustitución por `PLAN_REDISENO_CYBERCORE_20261114.md`.
  - **Internacionalización completa:** verificación estricta con `test/l10n_test.dart` y `test/l10n_runtime_test.dart` (14 pruebas) en los 6 idiomas soportados (`es, en, pt, fr, it, de`), sin textos hardcodeados en código Dart y con paridad total de claves ICU.
  - **Verificación final:**
    - `flutter analyze --no-pub`: **0 issues**.
    - `flutter test --no-pub`: **673/673 tests pasados al 100%**.
    - Rediseño completo concluido a través de todas las fases autorizadas: F0, F1, F2, F3a-e, F4a-g, F5a-d, F6 y F8.

## 17-nov-2026 · Tenis v2: capa de edad (`tenis/capa-edad`)
- **Decisión (pedido del titular):** la edad entra como segunda etapa sobre π (`logit π' = b·logit π + β·Δedad/escala`, sin intercepto, reemplaza la pendiente de recalibración). Walk-forward 2019-24 con ajuste solo en temporadas anteriores: −0,0022 ATP y −0,0026 WTA de log-loss frente a la capa actual (IC95 por debajo de 0), −0,0087/−0,0082 frente a Elo recalibrado. Reserva 2025-26 intacta. `docs/tenis_capa_edad_20261117.md`.
- **Por qué segunda etapa y no dentro del filtro:** la edad solo existe para 73-88 % de los partidos y viene de SofaScore; dentro del filtro exigiría reestimar todos los hiperparámetros. El efecto es el mismo en partidos de TML y de SofaScore, así que no es sesgo de supervivencia.
- **No adoptado:** actividad reciente (signo contrario a fatiga, sin causa conocida). La fatiga del modelo sigue en φ1 ≈ 0.
- **Motor con filtro real (pedido del titular):** `motor.py` sellaba con valores de demostración (`pi_lado1 = 0.585`). Ahora `tenis/inferencia.py` reproduce el filtro con Ψ congelado desde la evidencia de la base, una vez por pasada y solo si hay partidos en ventana; sin pronóstico (sin historia ni ranking, formato desconocido...) no sella y alerta. Verificado con datos reales: Δπ = 0 frente al walk-forward en 60.741 partidos. **Trampa:** hay que usar la ventana de exportación desde 2005; con todo el histórico las probabilidades difieren hasta 0,045. Falta registrar el artefacto como `artefacto_activo`. `docs/tenis_motor_filtro_real_20261117.md`.
- **Registro del artefacto preparado, no ejecutado (pedido del titular):** el plan §H.1 exige su OK en el chat para activar. Al prepararlo salieron tres huecos que habrían hecho inútil el registro: `python -m tenis.motor` solo imprimía «iniciado» (el cron no hacía nada), `cargar_artefacto_activo` tenía una ruta fija de tu PC y un respaldo que cargaba CUALQUIER json aunque la huella no coincidiera (contra §H.2), y la imagen no llevaba el artefacto. Ahora: cargador estricto por huella, `main` real, artefacto en `apps/tenis/artefactos/` y en la imagen, y `ops/registrar_artefacto.py` (validar/registrar/reactivar). `docs/tenis_registro_artefacto_20261117.md`.

## 17-nov-2026 · Tenis v2: calendario desde PropLine (`tenis/colector-calendario`)
- **Decisión (pedido del titular):** el motor v2 ya estaba desplegado pero `programa` estaba vacío (solo TML semanal). Las fuentes de calendario con SofaScore exigen scraping con proxies; el archivo horario de PropLine ya existe y no gasta peticiones, así que el colector lo lee. `docs/tenis_calendario_propline_20261117.md`.
- **Por qué extender el exportador:** `exportar_pit` solo aceptaba partidos de `tml` y `sofascore` (motivo duro `fuente_no_soportada`), así que un partido de `propline` habría salido «fuera de la exportación» y el motor no lo habría pronosticado. `propline` se trata como SofaScore (hora real); sin filas de PropLine la salida es idéntica.
- **Honestidad ante todo:** sin superficie, ronda ni cuadro en PropLine, el torneo se reconoce por ciudad contra TML y la superficie se copia de su edición anterior; jugadores solo por nombre exacto y único, y nunca se crea uno. Lo no resuelto va a `sin_resolver`: 35 de 67 candidatos reales resueltos; Metz (en TML es un ATP 250), Champaign y Colina no existen en TML.
- **Arreglo de paso:** `buscar_partidos_pendientes` devolvía un partido dos veces si tenía dos horarios y avisaba el sello tardío de los perdidos en cada pasada para siempre.

## 17-nov-2026 · Tenis v2: fechas de nacimiento desde TML y capa de edad 2.2 (`tenis/nacimientos-tml`)
- **Decisión (pedido del titular):** la capa de edad no actuaba en producción porque `tenis-db` no tiene fechas de nacimiento. Los CSV de TML traen la edad decimal por partido (3 decimales), de la que sale la fecha con error mediano de 0 días frente a SofaScore (p99 0,4 d). Cubre ATP, WTA y Challenger; `ATP_Database.csv` se descartó (solo ATP, con marcadores de año). `docs/tenis_nacimientos_tml_20261117.md`.
- **Mejor de lo esperado:** al pasar la cobertura de 62-85 % a ~100 % y reajustar la capa, la mejora sube de −0,0022/−0,0026 a −0,0038/−0,0033 de log-loss frente a la pendiente (IC95 por debajo de 0); la calibración de ATP mejora de 0,902 a 0,939. Las predicciones base conservan el sha256 oficial.
- **Cuidado con lo irreversible:** las tablas de evidencia no admiten DELETE, así que antes de escribir en `tenis_dev` se validó contra SofaScore y se ensayó con `--ensayo`; solo se escriben jugadores sin fecha previa y SofaScore manda sobre TML.

## 19-nov-2026 - Tenis v2: avisos a Telegram de verdad (tenis/avisos-telegram)
- Hallazgo: el pendiente de pasar las variables de Telegram escondia tres huecos: el contenedor no las recibia, la deduplicacion era solo en memoria (cada pasada es un proceso nuevo: avisos repetidos cada 30 min) y el chequeo de salud no estaba en ningun cron, asi que ni cadena rota ni calendario parado habrian avisado nunca.
- Decision: estado de deduplicacion en un fichero del almacen, avisar solo de lo evitable o de lo grave, y programar la salud. docs/tenis_avisos_telegram_20261119.md.

## 3-dic-2026 - Tenis v2: horario efectivo del sellado (tenis/sellado-horario-efectivo)
- Hallazgo al revisar produccion dos semanas despues: 226 pasadas del motor caidas por SelloTardioError y 155 partidos reprogramados sin sello. El sellado comparaba con el horario MAS ANTIGUO registrado (min) mientras el motor usaba el ultimo, y PropLine publica una hora provisional y luego la mueve (210 de 308 partidos).
- Decision del titular: corregir ambos. Un horario posterior solo cuenta si se recibio antes de que llegara el vigente (aplazamiento anunciado); si llega despues el partido pudo empezar y se mantiene el anterior. Con la regla estricta de siempre ningun sello existente cambia de validez (0 de 118). docs/tenis_horario_efectivo_20261203.md.
- Leccion: un chequeo semanal de produccion habria encontrado esto en dias; el aviso de sello tardio estaba deduplicado a 1 por dia y el traceback solo iba al log.

## 3-dic-2026 - Tenis v2: primera medicion real de los sellos (tenis/medicion-sellos)
- Los sellos de PropLine se enlazan con los resultados de TML por par de jugadores y fecha. De 118 sellos, 78 medibles (3 ambiguos, 37 sin resultado aun; ninguno WTA).
- Resultado: acierto 70,5 %, logloss 0,623 [0,548; 0,698] frente a 0,693 de la moneda, coherente con el walk-forward pero con intervalo que roza el cero. La capa de edad no se puede confirmar ni desmentir con n=53. Los mercados de totales sobrestiman los partidos largos (3 sets 32 % vs 23 %; juegos>21,5 46 % vs 33 %): vigilar, no actuar con 75 partidos.
- Decision: dejarlo como herramienta repetible cada lunes, no como cifra suelta. docs/tenis_medicion_sellos_20261203.md.

## 2026-12-17 · FotMob exige Turnstile: respaldo con Scrape.do solo para «posteriores»

- Directo 403 y ZenRows RESP001 en sus cuatro modalidades (con saldo). Scrapfly tampoco pasa. Scrape.do pasa solo con
  `super=true` (10 créditos); plan de 1.000/mes compartido con SofaScore. Por eso: solo xG/post-partido, tope
  `FOTMOB_SCRAPEDO_MAX_DIA` = 30 (3 partidos), ligas principales primero y una sola página (se espera a `XG_MIN_HORAS`).
- El titular aprobó conectarlo con ese alcance. No cubre los ~690 partidos al mes: falta decidir plan de pago o recorte.
- Previos y resultados siguen sin FotMob mientras dure el bloqueo.

