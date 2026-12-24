#!/bin/bash
# Renueva el artefacto de equipo de la NBA (cron: domingos y miércoles 05:00). Solo lo instala si pasa `evaluar_renovacion.py`;
# si no, sigue el activo y se avisa por Telegram. FORZAR=1 instala pese a un bloqueo ya revisado a mano.
# Vuelta atrás: cp -p datos/equipo.anterior.json datos/equipo.json
set -euo pipefail
export PATH="/usr/local/bin:/usr/bin:/bin:$PATH"
BASE="${NBA_BASE:-/home/qf/nba-isolated/nba-captura}"
RELEASES="${NBA_RELEASES:-/home/qf/nba-isolated/releases}"
ACTUAL="$(find "$RELEASES" -maxdepth 1 -name "auditoria-*" | head -n 1)"
OPS="$ACTUAL/apps/nba/ops"
IMAGEN="$(cat "$BASE/imagen_motor")"
TMP="$(mktemp -d "$BASE/datos/renovacion.XXXXXX")"
PASO="inicio"

avisar() {
  docker run --rm --env-file "$BASE/motor.env" "$IMAGEN" python -c 'import os, sys
from nba.v2 import alertas
alertas._enviar_telegram(os.environ["NBA_ALERTA_TG_TOKEN"], os.environ["NBA_ALERTA_CHAT"], sys.argv[1])' "$1" >/dev/null 2>&1 \
    || echo "AVISO NO ENVIADO: $1"
}
salir() {
  codigo=$?
  rm -rf "$TMP"
  if [ "$codigo" -ne 0 ]; then
    echo "=== Renovacion NBA FALLIDA en: $PASO (codigo $codigo) ==="
    avisar "NBA: la renovación del modelo de equipo falló en «$PASO». Sigue el modelo anterior, que caduca 7 días después de su entrenamiento."
  fi
}
trap salir EXIT
en_imagen() { docker run --rm --user "$(id -u):$(id -g)" -v "$OPS:/ops:ro" -v "$TMP:/tmp/r" "$@"; }

PASO="exportar"; echo "[1/5] Exportando datos desde nba_datos..."
en_imagen --network nba-red --env-file "$BASE/motor.env" "$IMAGEN" \
  sh -c 'NBA_DB_DSN_LECTOR="$NBA_DB_DSN" exec python /ops/exportar_equipo.py /tmp/r/exportacion.json'

PASO="entrenar"; echo "[2/5] Entrenando nuevo artefacto de equipo..."
en_imagen "$IMAGEN" python /ops/entrenar_equipo.py /tmp/r/exportacion.json /tmp/r/candidato.json

PASO="evaluar"; echo "[3/5] Comparando el candidato con el activo..."
cp "$BASE/datos/equipo.json" "$TMP/activo.json"
veredicto=0
en_imagen "$IMAGEN" python /ops/evaluar_renovacion.py /tmp/r/exportacion.json /tmp/r/candidato.json /tmp/r/activo.json /tmp/r/informe.json \
  || veredicto=$?
if [ "$veredicto" -ne 0 ] && [ "$veredicto" -ne 3 ]; then exit "$veredicto"; fi
{ cat "$TMP/informe.json"; echo; } >> "$BASE/datos/evaluaciones_equipo.jsonl"
MENSAJE="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["mensaje"])' "$TMP/informe.json")"
if [ -n "$MENSAJE" ]; then avisar "$MENSAJE"; fi
if [ "$veredicto" -eq 3 ] && [ "${FORZAR:-0}" != "1" ]; then
  echo "=== Renovacion NBA RECHAZADA: sigue el modelo activo ==="
  exit 0
fi

PASO="instalar"; echo "[4/5] Sustituyendo equipo.json de forma atomica..."
cp -p "$BASE/datos/equipo.json" "$BASE/datos/equipo.anterior.json"
chmod 644 "$TMP/candidato.json"
mv "$TMP/candidato.json" "$BASE/datos/equipo.json"

PASO="verificar"; echo "[5/5] Verificando inferencia con --simulacro..."
"$BASE/ejecutar_motor.sh" --simulacro || echo "AVISO: el simulacro no terminó bien (o el motor estaba en marcha)"

echo "=== Renovacion automatica NBA completada con exito ==="
