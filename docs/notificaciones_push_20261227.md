# Avisos push: plan completo (27-dic-2026)

Decisión del titular: **tope de 7 avisos al día** (antes 5) y cada aviso abre su sección de la app.

| Aviso | Hora local | Abre | De serie |
|---|---|---|---|
| Pronóstico gratis del día | 08:00 | ese partido | sí |
| Pronósticos VIP listos (solo VIP, en lugar del gratis) | 08:00 | Pronósticos | sí |
| Reto Escalera: escalón nuevo | 10:30, o 1 h antes del partido | Escalera | sí |
| Parley del día | 12:00, o 1 h antes del primer partido | Parley | sí |
| Asistencia sin marcar (monedas) | 19:00 | Monedas | no: exige consentimiento propio |
| Resultados del día, buenos o malos | 20:30, o al terminar el lote | Mercados y resultados | sí |
| Reto Escalera: resultado del escalón | al resolverse | Escalera | sí |
| Empieza un partido desbloqueado | 35 min antes o menos | ese partido | no |

Un día normal son 4 o 5 avisos; el tope solo se alcanza con partidos desbloqueados.

## Reglas
- Silencio de 22:00 a 08:00. Lo que se resuelve de noche sale a las 09:30, para no pegarse al pronóstico de las 08:00.
- Nunca se envía la cuota. Un aviso VIP dice cuántos pronósticos hay, no cuáles.
- El parley solo se avisa si ese día hay uno gratis; si solo hay uno es VIP y no se anuncia.
- Si no hay contenido, no hay aviso. Si coinciden dos, sale uno solo que abre la bandeja.
- Los textos y el pronóstico van en los 6 idiomas; un mercado sin traducción no se avisa.

## Cómo funciona
`comercial/avisos_push.py` corre cada 5 minutos, **después** del sello y aparte del lote: lee lo publicado, crea los avisos
(una clave estable evita repetirlos) y llama a `firebase_notificaciones.deliver`. Un tipo que falla no quita los demás.
`--simular` enseña lo que saldría sin crear avisos; `--resumen`, enviados y abiertos por tipo (28 días).

La app pregunta «¿Te avisamos cada día?» bajo el pronóstico de Inicio, una sola vez y solo si los envíos están encendidos.
En Perfil › Notificaciones se elige por tipo y por deporte.

## Puesta en marcha (en este orden)
1. `db/120_push_tipos.sql` en la base, antes que el código.
2. API desplegada desde `main`, y `scripts/firebase_operations.py` en el servidor.
3. Línea nueva en el crontab del host (añadirla, no sustituir el archivo):
   `*/5 * * * * flock -n /tmp/qf_push.lock /usr/bin/python3 /home/qf/quantfut/scripts/firebase_operations.py deliver >> /home/qf/.local/share/quantfut/firebase_push.log 2>&1`
4. Versión 1.2.8+21 de la app en Play. Las anteriores no preguntan por los avisos ni abren secciones.
5. Encender «Notificaciones» en `/control/configuracion-app`. **Hasta ese paso no se envía nada**; apagarla es la vuelta atrás.

## Sin verificar
- Un envío real a un teléfono: no hay ningún dispositivo registrado todavía.
- iPhone: no está publicada; falta el permiso provisional del primer arranque y la zona horaria (se usa la de Bogotá).
- A las 4 semanas, mirar `--resumen` y quitar los tipos que nadie abre.
