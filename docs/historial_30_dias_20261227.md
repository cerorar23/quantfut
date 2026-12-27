# Historial de 30 días en «Mercados y resultados» (27-dic-2026)

Petición del titular: que fútbol, NBA y tenis enseñen los últimos 30 días y que todas las líneas estén llenas.

## Por qué salía casi vacío
- **Fútbol:** `destacados_resueltos` leía los 600 partidos más ANTIGUOS desde el 26-oct. Se quedaba en el 21-nov: 152 destacados de 707.
- **NBA:** la app solo contaba el destacado de cada partido entre 4 días antes y 4 después. Las familias que casi nunca son destacado quedaban a cero.
- **Tenis:** la web solo publica ±7 días y el último partido sellado de v1 es del 22-nov.

## Qué cambia
Cada servidor entrega el historial ya contado; la app y la web solo lo pintan. No se recalcula ni se sella nada nuevo.

| Deporte | Ruta | Qué cuenta |
|---|---|---|
| Fútbol | `/mobile/v1/markets/historial?por_familia=80` (0 = todas las filas) | alta probabilidad (dos tablas) + destacados |
| NBA | `nba-api` `/nba/v1/historial` | un pronóstico por familia y partido |
| Tenis | `/web/deportes/tenis/historial` (archivo `tennis-historial.json` del exportador) | un pronóstico por familia y partido |

- La ventana son 30 días hasta el último partido resuelto, nunca antes del 26-oct-2026. Las fechas viajan en la respuesta y se ven en pantalla.
- **NBA:** ganador = favorito del modelo; equipo = la regla de publicación vigente; jugadores = el más probable entre 60 y 95 % con cuota ≥ 1,20.
  Los de jugador llevan `publicado: false`: no pasan la regla de publicación, y por eso la app dice «Acertados» y ya no «Publicado».
- **Tenis:** ganador, total de sets y tie-break = lado más probable (el sello guarda uno y el otro es su complemento exacto); resto, banda 60–95 %.
- `nba-api` calcula la foto en un hilo (≈ 40 s la primera vez, ≈ 6 s después, 158 MB de máximo) y responde 503 `historial_preparando` hasta tenerla.

## Cifras medidas con datos reales (27-dic, 16:20 UTC)
| Fútbol (27-nov a 27-dic) | | NBA (27-nov a 26-dic) | | Tenis (26-oct a 22-nov) | |
|---|---|---|---|---|---|
| Goles | 867/1078 | Puntos por equipo | 79/91 | Hándicap de juegos | 227/263 |
| Hándicap | 835/997 | Hándicap | 78/91 | Hándicap de sets | 158/197 |
| Doble oportunidad | 526/684 | Total | 72/91 | Juegos totales | 194/247 |
| Marca un equipo | 482/591 | Ganador | 58/95 | Ganador | 203/294 |
| Tarjetas | 47/61 | Puntos de jugador | 51/87 | Ganador del set | 65/97 |
| Córners totales | 37/47 | Triples | 51/87 | Total de sets | 186/288 |
| Ganador | 29/37 | Rebotes | 49/86 | Tie-break | 179/288 |
| Ambos marcan | 3/3 | Asistencias | 49/88 | | |

Los jugadores de NBA aciertan entre el 56 y el 59 % con una probabilidad prometida de 71–73 %: siguen sin recomendarse abiertos.

## Lo que sigue vacío: córners por equipo
No hay ni un pronóstico sellado en 30 días, y no se puede rellenar sin inventarlo.
- **Fallo corregido:** PropLine manda `team_corners` con `team: null` y el equipo solo en la descripción. El lector horario lo descartaba, así que
  ninguna cuota llegaba antes del partido (solo las del cierre). `propline_ingest.football_rows` usa ahora `_team_of`, como los cierres.
- **No basta:** Pinnacle y Bovada, las casas admitidas, cotizan una sola línea por equipo, cerca del 50 % (ninguna de 116 llegó al 62 %), y la
  línea aprobada pide 80–95 %. Se probó añadirla a la ampliada: 0 pronósticos en 8 lotes simulados. Ese cambio se retiró.
- **Para llenarla** hace falta una decisión: admitir casas con líneas alternativas (BetMGM, DraftKings, Hard Rock…) o publicar con menos probabilidad.

## Otros arreglos
- Los marcadores de NBA salían «122.0 – 100.0» en la app.
- El Sí/No del tie-break se traduce a los 6 idiomas.
- NBA del 20 al 23-dic (38 partidos) no se selló por el disco lleno: no se puede recuperar.
