# nba-captura: colectores hacia `nba_datos`

Imagen `nba-captura:<commit>` (Python 3.12 slim, usuario sin privilegios) que ejecuta **una vez** un colector y termina:
`python -m nba.v2.captura rotowire|espn`. El cron del VPS la lanza con `ejecutar.sh` (un proceso por fuente, `flock`).

| Colector | Frecuencia | Qué hace |
|---|---|---|
| `rotowire` | cada 30 min | Página de quintetos (probabilidad de jugar, árbitros) y, dentro de las 8 h previas al salto y como mucho una vez por hora, los minutos proyectados **del equipo visitante** (los del local son de pago en Rotowire y no se piden). Directo y gratis; ZenRows solo ante un bloqueo (403/429/503) y con tope diario `NBA_ZENROWS_TOPE_DIARIO` |
| `espn_directo` | cada 15 min | Pide ESPN por su cuenta (marcador de ayer, hoy y mañana en hora del este; lesiones como mucho cada 55 min), guarda cada original con hash y lo convierte con los mismos lectores. Sustituye a `espn` desde el 3-nov-2026; no depende de v1 |
| `propline_box` | cada hora (`ejecutar_propline_box.sh`) | Marcador, cuartos y estadísticas por jugador desde PropLine para partidos finales sin resultado (prioridad 6: la caja oficial gana). No trae titulares ni árbitros |
| `espn` (retirado) | — | Leía el ledger de `run57` que escribía el contenedor de v1; quedó sin cron al detener v1 el 3-nov-2026 |

Respaldo: `respaldar.sh` (diario 09:15 UTC) deja `pg_dump -Fc` en `respaldos/` y conserva 7. La copia fuera del VPS la trae
`scripts/respaldo_nba_vps.ps1` desde el PC del titular.

## En el servidor (`~/nba-isolated/nba-captura/`)
`captura.env` (modo 600: `NBA_DB_DSN` del usuario `nba_captura`, `ZENROWS_API_KEY`, tope), `imagen_actual`, `datos/originales/` (cuerpos
con hash), `datos/estado_espn.json`, `respaldos/`, `crontab.before-20261102`.

## Actualizar
Copiar `apps/nba/src/nba` a `build/src/`, `docker build -q -f build/ops/nba-captura/Dockerfile -t nba-captura:<commit> build`,
escribir la etiqueta en `imagen_actual`. Registrar el cambio en `DEPLOYS.md`.

## Alertas de salud (las manda el motor, cada 5 min, por `NBA_ALERTA_*` de `motor.env`)
Colector sin captura correcta: 6 h desde el primer fallo tras el último éxito (parte oficial 14 h, finales 36 h); `rotowire`, `propline` y
`parte` avisan además si dejan de pedir con partidos entre ayer y mañana. Partidos terminados hace más de un día sin resultado (ventana de
7 días). Una alerta por colector y día. Retirar un cron no avisa pasadas 24 h de su última petición.

## Sin ESPN (desde el 2-dic-2026 responde 403)
La hora de salto la escribe el colector `propline` (cron a :20, próximas 48 h) y los finales se piden solos (salto + 4 h).
Para recuperar box antiguos, una vez: `NBA_CDN_DIAS=20` con el colector `nba` (≈ 1 crédito por box más la jugada a jugada,
con el tope `NBA_SCRAPFLY_TOPE_DIARIO`; baja primero los más recientes). Solo sirve para partidos con id de la NBA ya conocido.

## Vuelta atrás
`crontab ~/nba-isolated/nba-captura/crontab.before-20261102` (quita las tres líneas NBA). Los datos ya cargados se quedan
(son solo-anexar). Para volver a una imagen anterior, escribir su etiqueta en `imagen_actual`.
