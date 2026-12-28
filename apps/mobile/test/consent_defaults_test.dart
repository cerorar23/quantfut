import 'package:flutter_test/flutter_test.dart';
import 'package:gobet/core/firebase_services.dart';

void main() {
  test('Los avisos se encienden solos una vez y un «no» guardado se respeta', () {
    expect(pushStartsOn(null), isTrue);
    expect(pushStartsOn(false), isFalse);
    expect(pushStartsOn(true), isFalse);
  });
  test('Quien nunca eligió queda con el seguimiento activo', () {
    expect(consentDefault(null), isTrue);
  });
  test('Una negativa explícita guardada se conserva', () {
    expect(consentDefault(false), isFalse);
  });
  test('Una aceptación guardada se conserva', () {
    expect(consentDefault(true), isTrue);
  });
}
