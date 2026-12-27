import '../l10n/app_locale.dart';
import 'live_api.dart';
import 'market_catalog.dart' show PublishedRecord;
import 'sports.dart';
import 'sports_feed.dart';

/// Primer día del historial público: el mismo que aplican los servidores (`historial_mercados.INICIO`).
bool inPublishedHistory(DateTime start) =>
    !start.toLocal().isBefore(DateTime(2026, 10, 26));

PublishedRecord historyRecord(Iterable<JsonMap> rows) {
  final decided = rows.where(
    (r) => r['outcome'] == 'win' || r['outcome'] == 'loss',
  );
  return PublishedRecord(
    decided.length,
    decided.where((r) => r['outcome'] == 'win').length,
  );
}

/// Fechas del historial tal como las manda el servidor. En tenis termina en el último partido jugado, no hoy.
class HistoryRange {
  const HistoryRange(this.days, this.from, this.to);
  final int days;
  final DateTime from, to;

  static HistoryRange? parse(Object? days, Object? from, Object? to) {
    final a = DateTime.tryParse('$from'), b = DateTime.tryParse('$to');
    return days is! int || a == null || b == null
        ? null
        // El inicio es un día fijado en UTC; el final es la hora de un partido y va en la hora del usuario.
        : HistoryRange(days, a.isUtc ? a.toUtc() : a, b.toLocal());
  }

  String text(AppLocalizations l10n) {
    String day(DateTime d) =>
        '${d.day.toString().padLeft(2, '0')}/${d.month.toString().padLeft(2, '0')}/${d.year}';
    return l10n.historyRange(days, day(from), day(to));
  }
}

/// Fútbol, últimos 30 días: Alta probabilidad + Destacados. Los totales los cuenta el servidor sobre TODO lo resuelto;
/// [rows] son solo las filas más recientes de cada familia, para la lista del detalle.
class FootballHistory {
  const FootballHistory({
    required this.rows,
    required this.families,
    required this.total,
    this.range,
  });
  final List<JsonMap> rows;
  final Map<String, PublishedRecord> families;
  final PublishedRecord total;
  final HistoryRange? range;

  PublishedRecord family(String id) =>
      families[id] ?? PublishedRecord(0, 0);
}

PublishedRecord _record(JsonMap j) {
  final won = j['ganados'], cases = j['resueltos'];
  if (won is! int || cases is! int || won < 0 || won > cases) {
    throw const ApiFailure.kind(ApiError.invalidResponse);
  }
  return PublishedRecord(cases, won);
}

/// Un fallo de la fuente es un fallo de carga, nunca un cero.
Future<FootballHistory> loadFootballHistory(QuantFutApi api) async {
  final body = await api.request(
    '/mobile/v1/markets/historial',
    query: {'por_familia': 80},
  );
  if (body is! Map || body['items'] is! List || body['familias'] is! List) {
    throw const ApiFailure.kind(ApiError.invalidResponse);
  }
  final rows = [
    for (final r in jsonRows(body['items']))
      if (DateTime.tryParse('${r['kickoff_utc']}') != null &&
          (r['outcome'] == 'win' || r['outcome'] == 'loss') &&
          r['local'] is String &&
          (r['local'] as String).isNotEmpty &&
          r['visitante'] is String &&
          (r['visitante'] as String).isNotEmpty)
        r,
  ];
  rows.sort(
    (a, b) =>
        DateTime.parse('${b['kickoff_utc']}')
            .compareTo(DateTime.parse('${a['kickoff_utc']}')),
  );
  return FootballHistory(
    rows: rows,
    families: {
      for (final f in jsonRows(body['familias'])) '${f['id']}': _record(f),
    },
    total: _record(jsonMap(body['total'])),
    range: HistoryRange.parse(body['dias'], body['desde'], body['hasta']),
  );
}

/// NBA o tenis, últimos 30 días: cada partido trae ya un solo pronóstico por familia, sellado antes del inicio y resuelto.
class SportHistory {
  const SportHistory(this.events, this.range);
  final List<SportEvent> events;
  final HistoryRange? range;
}

/// `null` si el servidor aún no lo tiene listo: la pantalla se queda con lo resuelto del feed.
Future<SportHistory?> loadSportHistory(QuantFutApi api, SportId sport) async {
  try {
    if (sport == kNba) {
      final data = jsonMap(await api.request('/nba/v1/historial'));
      if (data['partidos'] is! List) return null;
      final events = <SportEvent>[];
      for (final game in jsonRows(data['partidos'])) {
        for (final e in nbaV2Events([game])) {
          events.add(
            e.withMarkets(
              nbaGameMarkets({
                'partido_id': game['id'],
                'markets': game['markets'],
                'destacado': game['destacado'],
              }, e),
              featured: jsonMap(game['destacado'])['id'] as String?,
              serverFeaturedField: true,
            ),
          );
        }
      }
      return SportHistory(
        events,
        HistoryRange.parse(data['dias'], data['desde'], data['hasta']),
      );
    }
    if (sport == kTennis) {
      final data = jsonMap(await api.request('/web/deportes/tenis/historial'));
      return SportHistory(
        tennisEvents(data),
        HistoryRange.parse(data['days'], data['since'], data['until']),
      );
    }
  } catch (_) {
    // Sin historial del servidor se conserva lo que ya trae el feed.
  }
  return null;
}
