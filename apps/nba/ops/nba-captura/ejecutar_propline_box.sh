#!/bin/sh
# Resultados NBA desde PropLine, respaldo de cdn.nba.com. Cron del VPS, cada hora:
#   35 * * * * $HOME/nba-isolated/nba-captura/ejecutar_propline_box.sh >> $HOME/.local/share/quantfut/nba_captura.log 2>&1
# Una petición de marcadores por pasada y una por cada partido final (últimos 3 días) que aún no tenga resultado.
# La clave de PropLine se monta como archivo de solo lectura; no viaja por la línea de órdenes ni por el entorno.
set -eu
BASE="$HOME/nba-isolated/nba-captura"
IMAGEN="$(cat "$BASE/imagen_actual")"
CLAVE="${NBA_PROPLINE_KEY_HOST:-$HOME/betsapi/.env.propline}"
exec flock -n "$BASE/propline_box.lock" docker run --rm --network nba-red --user "$(id -u):$(id -g)" \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges --memory 768m --pids-limit 64 \
  --env-file "$BASE/captura.env" -e NBA_CAPTURA_DIR=/datos -e NBA_PROPLINE_KEY_FILE=/run/secrets/propline \
  -v "$BASE/datos:/datos" -v "$CLAVE:/run/secrets/propline:ro" \
  "$IMAGEN" propline_box
