# NBA: reparto de los minutos de los ausentes (24-dic-2026)

**Qué cambia.** Los minutos esperados de cada jugador cuentan ahora los que le faltan (o le sobran) a su equipo hasta 240, según el parte oficial
recibido 60 minutos antes del salto. La tasa por minuto, P(juega) y el pronóstico de equipo no cambian.

`minutos = mp + a + b·mp + falta·(c + d·mp) + sobra·(e + f·mp)`, con `falta`/`sobra` = 240 − minutos esperados del equipo si el jugador juega,
acotados a ±60. Con 40 minutos por cubrir, un suplente de 15 gana ≈ 5 y un titular de 34, ≈ 1.

**Por qué no proporcional.** Escalar todo a 240 empeora el error en 2024-25 (5,00 → 5,31 minutos): los titulares no pueden absorber su parte.

## Medición

Criterio fijado antes de medir (docstring de `apps/nba/ops/entrenar_reparto_minutos.py`). La forma se eligió con 2024-25; 2025-26 se miró una vez.
Diferencias «con − sin», IC95 por bootstrap de partidos; negativo = mejora.

| | Juicio 2025-26 (1.321 partidos) | Temporada actual (325) |
|---|---|---|
| Error absoluto de minutos | 4,946 → 4,770; −0,176 [−0,203; −0,151] | 4,926 → 4,856; −0,069 [−0,121; −0,015] |
| Pérdida log. de puntos | −0,0145 [−0,0168; −0,0122] | −0,0098 [−0,0140; −0,0052] |
| Rebotes | −0,0122 [−0,0143; −0,0100] | −0,0057 [−0,0095; −0,0014] |
| Asistencias | −0,0106 [−0,0123; −0,0091] | −0,0062 [−0,0094; −0,0030] |
| Triples | −0,0050 [−0,0061; −0,0039] | −0,0024 [−0,0048; +0,0002] |
| Cobertura del 80 % de puntos | 80,5 % | 80,0 % |

Contra las casas, temporada actual (196 partidos, línea principal de cada jugador, 9.133 props; Brier):

| | Ocurre «más de» | Antes | Ahora | Mercado | Brier antes → ahora | Mercado |
|---|---|---|---|---|---|---|
| Todas | 49,1 % | 45,7 % | 46,1 % | 49,4 % | 0,2557 → 0,2538 | 0,2467 |
| Faltan 20 minutos o más | 51,0 % | 42,3 % | 46,0 % | 49,5 % | 0,2620 → 0,2562 | 0,2481 |

## Límites

- **Sigue por detrás del mercado:** +0,0071 de Brier [+0,0049; +0,0096]. No es una ventaja, es menos error.
- Queda sesgo en puntos cuando faltan jugadores (≈ +0,6 por jugador en 2025-26): los que quedan también tiran más por minuto. No está incluido.
- Cuando vuelven jugadores y sobran 20 minutos o más, la mejora de 2025-26 no se repite esta temporada (+0,04 minutos, no significativo).
- El 23 % de los partidos de esta temporada no tiene hora de salto guardada y queda fuera de la confirmación.
- Las temporadas anteriores no guardan la hora de salto: su corte es el del parte elegido al importarlas.

## Reproducir

`apps/nba/ops/exportar_reparto.sql` (solo lee) y
`python apps/nba/ops/entrenar_reparto_minutos.py CARPETA props_base.json SALIDA.json` (≈ 20 s). Si se reentrena `entrenar_props.py`, hay que
ejecutar después este script: sin `reparto_minutos` en el artefacto, el motor vuelve al cálculo anterior.
