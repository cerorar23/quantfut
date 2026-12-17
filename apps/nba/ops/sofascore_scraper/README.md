# Piezas del scraper de SofaScore del VPS (`~/sofascore-scraper/scripts/`)

El scraper no es parte de este repositorio; aquí se guardan los dos archivos propios que corren allí.

- `sofascore_proxy_cron.py`: reparte el cupo de los proxies de pago en las pasadas de las 06:30 y 18:30 (hora de Berlín).
- `sofascore_nba_reciente.py`: calendario y alineaciones NBA recientes. Va **primero** y con tope de 30 créditos por pasada.

Por qué existe: las peticiones directas reciben 403, el cupo de pago es pequeño y `sync --tournament 132` rehace el calendario entero
(más de 400 peticiones). NBA iba detrás de diez ligas de fútbol y no se actualizaba desde el 6-nov-2026. No recupera partidos
terminados hace más de 4 días (la ventana del cargador `sofascore_arbol`).

Instalación: copiar los dos archivos a `scripts/`, guardando antes la copia del cron. Vuelta atrás: restaurar esa copia.
