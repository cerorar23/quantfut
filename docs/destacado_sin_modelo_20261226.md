# Destacado sellado de los partidos sin modelo — 26-dic-2026

**Problema.** Championship, 2. Bundesliga, Suiza y Noruega tienen `model_enabled = FALSE`: sin fila en `predictions`, su destacado se calculaba al vuelo
con las cuotas, no se sellaba y, al terminar el partido, la web lo quitaba («Hoy no hay un pronóstico con probabilidad alta»).

**Decisión del titular.** Sellarlo con las cuotas, sin encender el modelo.

**Qué hace.**
- `destacado_web.elegir_sin_modelo()` corre en el job diario, antes de `seal()`. Toma los partidos que `_upcoming` no predice, también los de copa con un
  equipo de una liga sin modelo, y congela el destacado con el ancla de Pinnacle y la misma regla (cuota ≥ 1,20 y probabilidad ≥ 75 %).
- Se guarda en `destacado_mercado` (`db/124`, inmutable, uno por partido) y va en el lote como `destacados_mercado`. El ancla no va en el lote.
- `obtener()` exige lo mismo que a los demás: decidido antes del saque y sellado después de decidirse. Con eso entra en la ficha, el historial y los gratis del día.
- La ficha usa el ancla guardada; antes, si el pick de alta probabilidad salía de córners, el partido se quedaba sin lista (QPR – Bristol City).
- Un día con solo estos partidos también se sella.

**Efecto en el cupo gratis.** La web abre un destacado de fútbol al día, el más probable: ahora puede ser de estas ligas.

**Ensayo** (código nuevo en el worker, tabla temporal, solo lectura, reloj a las 09:00 UTC del 26-dic): 12 partidos de Championship, 11 con ancla y destacado y
1 sin cuota válida de Pinnacle (Stoke – Wrexham). La cuota de casa que se enseña no se recortó a esa hora, así que no sirve para medir aciertos.

**Despliegue.** Aplicar `db/124` ANTES que el worker y la API: el sello diario lee la tabla y sin ella fallaría. No hace falta fecha de corte: el bloque solo
aparece si hay filas, así que los lotes anteriores conservan su hash. No es retroactivo.

**Vuelta atrás.** `DESTACADO_SIN_MODELO_ENABLED=0` en el worker deja de elegir. No borrar la tabla: los lotes ya sellados la citan.
