# Recompresión del archivo de PropLine (gzip → xz)

`scripts/recomprimir_propline.py` reescribe cada objeto con xz sin cambiar ruta, hash del cuerpo ni fecha; el índice
SQLite no se toca. El nombre sigue siendo `.json.gz`: los lectores miran los primeros bytes.

## Medido en el VPS (2026-12-17, sin escribir, 400 objetos, 1 núcleo de 4, `nice 19`)

| `--preset` | Ahorro en la muestra | Estimado sobre 26 GB | Tiempo estimado (122.000 objetos) |
|---|---|---|---|
| 1 | 16 % | 4 GB | 5 h |
| 3 (por defecto) | 22 % | 5,6 GB | 11 h |
| 6 | 25 % | 6,6 GB | 33 h |

## Antes de aplicar: actualizar TODOS los lectores

Un lector antiguo falla con `BadGzipFile`, y `cuotas_nba`/`cuotas_tenis` lo tratan como fallo definitivo.

- [ ] Imágenes `quantfut-api` y `quantfut-worker`.
- [ ] Parley v2: `run.sh` y `run_nba.sh` fijan `quantfut-worker:cab62970`; subirlas a la imagen nueva.
- [ ] `nba-captura` (`propline`, `propline_box`) y `tenis-motor` (fijada en `ejecutar_motor.sh`).
- [ ] Copias sueltas: `propline-shared/current`, `nba-isolated/live13`, `quantfut-tenis`, `quantfut-public-sports`
      (comprobar si abren objetos; si lo hacen, actualizarlas).

## Aplicar

Primero un lote y comprobar los colectores; después el resto. Se puede interrumpir y repetir.

```bash
docker exec -i quantfut-worker-1 nice -n 19 python - /srv/quantfut/artifacts/propline_shared \
  --dias-minimos 30 --limite 1000 --aplicar < scripts/recomprimir_propline.py
```

Los objetos nuevos se siguen escribiendo en gzip: repetir cada cierto tiempo con `--dias-minimos 7`.

Vuelta atrás: los cuerpos son idénticos; un lector antiguo se arregla actualizándolo (o volviendo a gzip el objeto).
