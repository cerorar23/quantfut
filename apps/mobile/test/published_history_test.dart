import 'package:flutter_test/flutter_test.dart';
import 'package:gobet/product/live_api.dart';
import 'package:gobet/product/published_history.dart';
import 'package:gobet/product/sport_markets.dart';
import 'package:gobet/product/sports.dart';
import 'package:gobet/product/sports_feed.dart';
import 'package:gobet/product/sports_quotes.dart';
import 'package:gobet/l10n/app_locale.dart';

class _Api extends QuantFutApi {
  _Api(this.bodies);
  final Map<String, dynamic> bodies;
  final calls = <String>[];
  @override
  Future<dynamic> request(
    String path, {
    JsonMap? query,
    JsonMap? body,
    bool retry = true,
  }) async {
    calls.add(path);
    if (!bodies.containsKey(path)) throw const ApiFailure('offline');
    return bodies[path];
  }
}

JsonMap _nbaMarket(String market, String outcome, {bool player = false}) => {
  'id': '$market-1',
  'market': market,
  'side': market == 'winner' ? 'local' : 'over',
  'team': player || market == 'game_total' ? null : 'Miami Heat',
  'line': market == 'winner' ? null : 10.5,
  'probability': .7,
  'price': 1.4,
  'book': 'pinnacle',
  'sealed_at': '2026-12-20T18:00:00Z',
  'seal': 'abc',
  'outcome': outcome,
  'player': player ? 'Bam Adebayo' : null,
  'player_id': player ? 7 : null,
  'publicable': !player && market != 'winner',
};

final _nba = {
  'dias': 30,
  'desde': '2026-11-27',
  'hasta': '2026-12-27T03:30:00Z',
  'partidos': [
    {
      'id': 5,
      'local': {'nombre': 'Miami Heat'},
      'visitante': {'nombre': 'New York Knicks'},
      'inicio_utc': '2026-12-20T20:00:00Z',
      'resultado': {'local': 100.0, 'visitante': 90.0},
      'pronostico': {
        'sellado_en': '2026-12-20T18:00:00Z',
        'hash': 'abc',
        'p_local': .7,
      },
      'destacado': null,
      'markets': [
        for (final m in ['winner', 'handicap', 'game_total', 'team_points'])
          {..._nbaMarket(m, 'win'), if (m == 'handicap') 'side': 'local'},
        for (final m in [
          'player_points',
          'player_rebounds',
          'player_assists',
          'player_threes',
        ])
          _nbaMarket(m, 'loss', player: true),
      ],
    },
  ],
};

JsonMap _tennisMarket(String id, String selection, String outcome) => {
  'id': id,
  'label': 'L',
  'selection': selection,
  'probability': .7,
  'outcome': outcome,
};

final _tennis = {
  'state': 'ok',
  'days': 30,
  'since': '2026-10-26T00:00:00Z',
  'until': '2026-11-22T18:00:00Z',
  'events': [
    {
      'id': 't1',
      'sport': 'tenis',
      'home': 'A',
      'away': 'B',
      'start': '2026-11-20T18:00:00Z',
      'seal': 'abc',
      'sealed_at': '2026-11-20T10:00:00Z',
      'status': 'finished',
      'score': '2 - 0',
      'destacado': null,
      'markets': [
        _tennisMarket('winner', 'A', 'win'),
        _tennisMarket('games_total-1', 'Más de 18.5', 'win'),
        _tennisMarket('games_handicap-2', 'A +3.5', 'win'),
        _tennisMarket('set_winner-3', 'A', 'win'),
        _tennisMarket('sets_handicap-4', 'A +1.5', 'win'),
        _tennisMarket('sets_total-5', 'Menos de 2.5', 'loss'),
        _tennisMarket('tiebreak-6', 'No', 'win'),
      ],
    },
  ],
};

void main() {
  test('fútbol: los totales son los del servidor, no los de las filas', () async {
    final api = _Api({
      '/mobile/v1/markets/historial': {
        'dias': 30,
        'desde': '2026-11-27T12:00:00Z',
        'hasta': '2026-12-27T12:00:00Z',
        'total': {'ganados': 70, 'resueltos': 91},
        'familias': [
          {'id': 'cards', 'ganados': 70, 'resueltos': 91},
        ],
        'items': [
          for (final (id, outcome) in [('a', 'win'), ('b', 'push')])
            {
              'match_id': id,
              'local': 'A',
              'visitante': 'B',
              'market': 'cards',
              'outcome': outcome,
              'kickoff_utc': '2026-12-20T20:00:00Z',
            },
        ],
      },
    });
    addTearDown(api.dispose);
    final history = await loadFootballHistory(api);
    expect(history.rows.map((r) => r['match_id']), ['a']);
    expect(history.family('cards').cases, 91);
    expect(history.family('cards').won, 70);
    expect(history.family('corners_team').cases, 0);
    expect(history.family('corners_team').observed, isNull);
    expect(history.total.cases, 91);
    expect(history.range!.days, 30);
  });

  test('un fallo o una respuesta incompleta no se presenta como cero', () async {
    for (final api in [
      _Api({}),
      _Api({
        '/mobile/v1/markets/historial': {'items': <JsonMap>[]},
      }),
    ]) {
      addTearDown(api.dispose);
      await expectLater(loadFootballHistory(api), throwsA(isA<ApiFailure>()));
    }
  });

  test('NBA y tenis: todas las familias se llenan con el historial', () async {
    final api = _Api({
      '/nba/v1/historial': _nba,
      '/web/deportes/tenis/historial': _tennis,
    });
    addTearDown(api.dispose);
    final l10n = AppLocale.instance.l10n;
    const feed = SportFeed(ready: true, events: []);
    for (final sport in [kNba, kTennis]) {
      final history = await loadSportHistory(api, sport);
      final families = familyPicks(
        l10n,
        sport,
        feed,
        QuotesOverlay.empty,
        history!.events,
      );
      expect(families.map((f) => f.family).toSet(), sportFamilies[sport]!.toSet());
      for (final f in families) {
        expect(f.resolved, 1, reason: '$sport ${f.family}');
      }
      expect(history.range, isNotNull);
      expect(
        history.range!.text(l10n),
        contains(sport == kNba ? '27/11/2026' : '26/10/2026'),
      );
      if (sport == kNba) expect(history.events.single.score, '100 – 90');
    }
  });

  test('NBA o tenis sin historial en el servidor: null, no una lista vacía', () async {
    final api = _Api({});
    addTearDown(api.dispose);
    expect(await loadSportHistory(api, kNba), isNull);
    expect(await loadSportHistory(api, kTennis), isNull);
  });

  test('sin resueltos no hay porcentaje ficticio', () {
    final record = historyRecord([
      {'outcome': 'push'},
      {'outcome': null},
    ]);
    expect(record.cases, 0);
    expect(record.observed, isNull);
  });
}
