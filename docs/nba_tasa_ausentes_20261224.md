# NBA: tasa por minuto de los que quedan cuando falta un anotador (24-dic-2026)

**Qué cambia.** Los puntos, rebotes, asistencias y triples por minuto de cada jugador se ajustan según la producción que le falta a su equipo.
Los minutos, los residuos, la sobredispersión, P(juega) y el pronóstico de equipo no cambian. Completa `nba_reparto_minutos_20261224.md`.

`tasa' = tasa · exp(b1·liga + b2·reciente)`, con el exponente acotado a ±0,4:

- `liga`: producción media por minuto de la liga frente a la que se espera del equipo a T-60, con sus ausencias.
- `reciente`: producción de quienes jugaron los 10 últimos partidos del equipo, ponderada por presencia, frente a la misma esperada. Una baja larga
  ya está en el historial de sus compañeros y pesa menos.

| | b1 | b2 |
|---|---|---|
| Puntos | 0,483 | 0,395 |
| Rebotes | 0,317 | 0,042 |
| Asistencias | 0,337 | 0,467 |
| Triples | 0,174 | 0,179 |

## Medición

Punto de partida: el motor `props-2.2`. Criterio fijado antes de medir (docstring de `apps/nba/ops/entrenar_tasa_ausentes.py`). La forma se eligió
solo con 2024-25; se descartó que el efecto dependa del perfil del jugador porque no aportaba. Diferencias «con − sin» en pérdida logarítmica, IC95 por
bootstrap de partidos; negativo = mejora.

| | Juicio 2025-26 (1.321 partidos) | Temporada actual (325) |
|---|---|---|
| Puntos | −0,0054 [−0,0065; −0,0044] | −0,0025 [−0,0038; −0,0012] |
| Puntos, 20 minutos o más por cubrir | −0,0101 [−0,0134; −0,0071] | −0,0062 [−0,0103; −0,0026] |
| Puntos, equipo casi completo | −0,0028 [−0,0037; −0,0019] | −0,0008 [−0,0022; +0,0009] |
| Rebotes | −0,0014 [−0,0019; −0,0009] | −0,0018 [−0,0026; −0,0010] |
| Asistencias | −0,0049 [−0,0061; −0,0038] | −0,0017 [−0,0031; −0,0003] |
| Triples | −0,0004 [−0,0008; −0,0000] | −0,0001 [−0,0008; +0,0005] |
| Sesgo de puntos, 20 minutos o más por cubrir | −0,54 → −0,18 | −0,17 → +0,05 |
| Sesgo de puntos, falta producción reciente (> 5 %) | −1,16 → −0,24 | −0,67 → 0,00 |
| Cobertura del 80 % de puntos | 80,7 % | 80,2 % |

Contra las casas, temporada actual (196 partidos, línea principal, 9.133 props; Brier):

| | Antes | Ahora | Mercado | Ahora − antes |
|---|---|---|---|---|
| Todas | 0,2538 | 0,2532 | 0,2467 | −0,0006 [−0,0011; −0,0002] |
| Falta producción reciente (> 5 %) | 0,2566 | 0,2522 | 0,2430 | −0,0044 [−0,0065; −0,0023] |

## Límites

- **Sigue por detrás del mercado:** +0,0065 de Brier [+0,0044; +0,0086]. No es una ventaja.
- 2025-26 no era del todo ciega: el sesgo que motivó este trabajo se había visto en ella. La temporada actual repite el signo con un efecto menor.
- Esta temporada, en triples no hay mejora demostrable; contra el mercado su Brier sube +0,0004 (no significativo).
- El término `liga` también corrige equipos cuya suma de jugadores no cuadra con la liga aunque no falte nadie: no todo el efecto son ausencias.
- La presencia se cuenta sobre los partidos con caja de jugadores. Donde falta la caja, la ventana del motor es más corta; efecto medido en un
  partido así: 0,4 % en la tasa.

## Reproducir

`python apps/nba/ops/entrenar_tasa_ausentes.py CARPETA props_base.json SALIDA.json` (≈ 30 s), sobre la salida de `entrenar_reparto_minutos.py`.
Orden completo tras reentrenar: `entrenar_props.py` → `entrenar_reparto_minutos.py` → `entrenar_tasa_ausentes.py`. Sin `tasa_ausentes` en el
artefacto, el motor deja la tasa como estaba.
