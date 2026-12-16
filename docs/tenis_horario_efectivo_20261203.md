# Tenis v2: horario efectivo del sellado y pasadas del motor que no se caen (3-dic-2026)

Aprobado por el titular el 3-dic-2026 («corregir ambos»). Hallado al revisar producción dos semanas después del despliegue del colector de calendario.

## Qué pasaba

- 226 pasadas del motor terminaron con `SelloTardioError` (por 112 partidos distintos) y cada una dejaba sin procesar los partidos que quedaban en esa pasada.
- El sellado (`sellado.py` y `tenis.sellar_pronostico`, 0006) comparaba con `min(inicio_programado_utc)`: el horario **más antiguo** registrado. El motor trabajaba con el último.
  PropLine publica primero una hora provisional y luego la mueve: **210 de 308 partidos tuvieron más de un horario** (13,6 h de media, hasta 97 h). En cuanto pasaba la
  hora provisional, el sellado se rechazaba para siempre aunque el partido no hubiera empezado.
- Resultado: 118 sellos en 17 días y 182 partidos ya empezados sin sello, 155 de ellos reprogramados.

## La regla nueva (`db/0008_inicio_efectivo.sql`, función `tenis.inicio_efectivo`)

Los horarios del partido se recorren por orden de recepción. Un horario **más temprano o igual** al vigente siempre cuenta (lado estricto, como antes). Un horario **posterior**
solo cuenta si se **recibió antes de que llegara el horario vigente**: un aplazamiento anunciado con antelación. Si llega después, el partido pudo empezar a la hora anterior y no hay
forma de saberlo, así que el horario vigente se mantiene y el sellado sigue rechazado.

- Con un solo horario, o solo horarios cada vez más tempranos, el resultado es el mismo `min()` de siempre.
- La guarda solo es más laxa en aplazamientos conocidos antes de empezar el partido. **Ningún sello existente cambia de validez.**
- La huella de los sellos no cambia: el cuerpo de `sellar_pronostico` es idéntico salvo la comprobación de horario.
- Un horario con `inicio` NULL (a continuación / desconocido) sigue impidiendo sellar.

### Ensayo con los datos reales de producción (transacción revertida, 3-dic)

| | |
|---|---|
| Partidos de PropLine | 308 |
| Con un aplazamiento válido (efectivo > mínimo antiguo) | 188 |
| Con un horario tardío descartado (la regla lo sigue rechazando) | 81 |
| Sellos existentes hechos después de su horario efectivo / del mínimo antiguo | 0 / 0 de 118 |
| Casos con efectivo anterior al mínimo | 0 |
| Sin sello y sellables hoy con la regla nueva / ya perdidos | 7 / 183 |

La mejora es **hacia adelante**: los 183 partidos pasados ya empezaron y no se recuperan.

## Cambios en el motor

- `buscar_partidos_pendientes` usa el horario efectivo (el mismo con el que el sellado decide), así que un partido no sellable por un horario retroactivo ya no se reintenta ni se avisa
  cada pasada. La ventana de 45 min tras el inicio se mantiene.
- `simular_y_sellar_partido` captura los `ErrorSellado` (sello tardío, corte futuro, horario desconocido): devuelve `error_sellado` con el motivo, avisa una vez (`sello_tardio` o `sin_pronostico`)
  y sigue. La inferencia dura minutos: un partido que empieza mientras tanto ya no tumba la pasada.
- `ejecutar_pasada_motor` captura cualquier fallo inesperado por partido (`error`, aviso `motor_fallido`) y sigue con el resto.
- `sellado.py` comprueba el horario con `inicio_efectivo`; **la migración debe aplicarse antes que la imagen** (la función SQL es compatible con la imagen vieja).

## Pruebas

`tests/test_inicio_efectivo.py`: un horario / solo más tempranos / igual; aplazamiento anunciado (cuenta y se sella); horario recibido después (no cuenta, sello tardío); cadena de aplazamientos;
horario NULL; pendientes del motor con el efectivo; error de sellado que no tumba; pasada que sigue tras un fallo inesperado.
