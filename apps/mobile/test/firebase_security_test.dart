import 'package:flutter_test/flutter_test.dart';
import 'package:gobet/core/firebase_access.dart';
import 'package:gobet/core/firebase_services.dart';
import 'package:gobet/product/live_api.dart';

void main() {
  test('Incoming notifications only open an internal match identifier', () {
    expect(notificationMatchId({'route':'match','match_id':'match-123'}), 'match-123');
    expect(notificationMatchId({'route':'match','match_id':'https://outside.example'}), isNull);
    expect(notificationMatchId({'route':'vip','match_id':'123'}), isNull);
    expect(notificationMatchId({'route':'match','match_id':'../private'}), isNull);
  });
  test('Football match identifiers open their match', () {
    const id = 'eu.ucl:2627:lille-galatasaray:20261021';
    expect(notificationMatchId({'route':'match','match_id':id}), id);
    expect(notificationMatchId({'route':'match','match_id':'javascript:alert(1)'}), isNull);
  });
  test('Every push type opens its own section and unknown routes open nothing', () {
    for (final route in ['high', 'ladder', 'parley', 'history', 'coins', 'profile', 'inbox']) {
      expect(pushTarget({'event_id': '41', 'route': route}), (route: route, matchId: null, eventId: 41));
    }
    expect(pushTarget({'route':'match','match_id':'1023895'}), (route: 'match', matchId: '1023895', eventId: null));
    expect(pushTarget({'event_id':'41','route':'https://outside.example'}), isNull);
    expect(pushTarget({'event_id':'41'}), isNull);
  });
  test('Coins reminder is never on by default', () {
    expect(kPushKinds, containsAll(kPushKindsDefault));
    expect(kPushKindsDefault.contains('recordatorio_monedas'), isFalse);
  });
  test('Consent documents require HTTPS and the published legal paths', () {
    expect(legalUrl('https://pronosticosdeportivos.pro/legal/terminos'), isNotNull);
    expect(legalUrl('http://pronosticosdeportivos.pro/legal/terminos'), isNull);
    expect(legalUrl('https://untrusted.example/legal/terminos'), isNull);
    expect(legalUrl('https://pronosticosdeportivos.pro/control'), isNull);
  });
  test('Performance names never include account or match identifiers', () {
    expect(apiTraceName('/mobile/v1/matches/private-id'), 'qf_load_match');
    expect(apiTraceName('/app/v1/firebase/devices'), 'qf_firebase_request');
  });
}
