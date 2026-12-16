// Recorrido guiado: se abre desde el menú, recorre los 8 pasos señalando elementos reales de la pantalla,
// se puede saltar o cerrar, y se pinta sin desbordes en los 6 idiomas.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:gobet/l10n/app_locale.dart';
import 'package:gobet/product/app_tour.dart';
import 'package:gobet/product/live_api.dart';
import 'package:gobet/product/live_shell.dart';
import 'package:gobet/product/live_widgets.dart';
import 'package:gobet/product/sport_selector.dart';

const languages = ['es', 'en', 'pt', 'fr', 'it', 'de'];

class _Api extends QuantFutApi {
  @override
  Future<JsonMap> home(DateTime date) async => {
    'config': {
      'features': {
        for (final k in ['agenda', 'alta_probabilidad', 'escalera', 'vip'])
          k: {'enabled': true, 'message': 'x'},
      },
    },
    'rewards': {'enabled': true, 'unlock_cost': 100},
    'plans': [],
    'agenda': [],
    'alta_probabilidad': {'estado': 'activa', 'proximos': [], 'vip': []},
    'escalera': {'activo': true, 'actuales': []},
  };

  @override
  Future<dynamic> request(
    String path, {
    JsonMap? query,
    JsonMap? body,
    bool retry = true,
  }) async => {'items': <JsonMap>[]};
}

Future<void> pumpShell(WidgetTester tester) async {
  tester.view.physicalSize = const Size(390, 844);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);
  await tester.pumpWidget(
    ListenableBuilder(
      listenable: AppLocale.instance,
      builder: (context, _) => MaterialApp(
        localizationsDelegates: AppLocalizations.localizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
        locale: AppLocale.instance.locale,
        theme: liveTheme(),
        debugShowCheckedModeBanner: false,
        home: ProductShell(api: _Api()),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

Future<void> openTour(WidgetTester tester) async {
  await tester.tap(find.byKey(const ValueKey('home-menu')));
  await tester.pumpAndSettle();
  await tester.tap(find.byKey(const ValueKey('more-tour')));
  await tester.pumpAndSettle();
}

void main() {
  setUpAll(() async {
    for (final f in {
      'MaterialIcons': 'fonts/MaterialIcons-Regular.otf',
      'Exo 2': 'fonts/Exo2-Regular.ttf',
      'Rajdhani': 'fonts/Rajdhani-Bold.ttf',
      'JetBrains Mono': 'fonts/JetBrainsMono-Bold.ttf',
    }.entries) {
      await (FontLoader(f.key)..addFont(rootBundle.load(f.value))).load();
    }
  });
  tearDown(() => AppLocale.instance.reset());

  testWidgets('se abre desde el menú y recorre los 8 pasos hasta terminar', (
    tester,
  ) async {
    await AppLocale.instance.select('es');
    await pumpShell(tester);
    await openTour(tester);

    expect(find.byType(AppTourView), findsOneWidget);
    expect(find.text('Paso 1 de 8'.toUpperCase()), findsOneWidget);
    expect(find.text('BIENVENIDO A QUANTFUT'), findsOneWidget);
    expect(
      find.byKey(const ValueKey('tour-back')),
      findsNothing,
      reason: 'sin «atrás» en el primer paso',
    );

    for (var step = 2; step <= 8; step++) {
      await tester.tap(find.byKey(const ValueKey('tour-next')));
      await tester.pumpAndSettle();
      expect(find.text('Paso $step de 8'.toUpperCase()), findsOneWidget);
    }
    expect(find.text('TU PERFIL'), findsOneWidget);
    expect(
      find.byKey(const ValueKey('tour-skip')),
      findsNothing,
      reason: 'en el último paso se termina, no se omite',
    );

    await tester.tap(find.byKey(const ValueKey('tour-back')));
    await tester.pumpAndSettle();
    expect(find.text('Paso 7 de 8'.toUpperCase()), findsOneWidget);

    await tester.tap(find.byKey(const ValueKey('tour-next')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const ValueKey('tour-next')));
    await tester.pumpAndSettle();
    expect(find.byType(AppTourView), findsNothing);
  });

  testWidgets('Omitir y la X cierran el recorrido', (tester) async {
    await AppLocale.instance.select('es');
    await pumpShell(tester);
    await openTour(tester);
    await tester.tap(find.byKey(const ValueKey('tour-skip')));
    await tester.pumpAndSettle();
    expect(find.byType(AppTourView), findsNothing);

    await openTour(tester);
    await tester.tap(find.byKey(const ValueKey('tour-close')));
    await tester.pumpAndSettle();
    expect(find.byType(AppTourView), findsNothing);
  });

  testWidgets('el foco apunta a un elemento que de verdad está en pantalla', (
    tester,
  ) async {
    await AppLocale.instance.select('es');
    await pumpShell(tester);
    await openTour(tester);
    await tester.tap(find.byKey(const ValueKey('tour-next')));
    await tester.pumpAndSettle();
    // Paso 2: el selector de deportes, en la parte alta; la tarjeta va debajo.
    final card = tester.getRect(find.byKey(const ValueKey('tour-next')));
    final selector = tester.getRect(find.byType(SportSelector));
    expect(card.top, greaterThan(selector.bottom));
  });

  for (final code in languages) {
    testWidgets('los 8 pasos se pintan en $code sin errores', (tester) async {
      await AppLocale.instance.select(code);
      await pumpShell(tester);
      await openTour(tester);
      for (var step = 1; step <= 8; step++) {
        expect(tester.takeException(), isNull, reason: 'paso $step en $code');
        if (step < 8) {
          await tester.tap(find.byKey(const ValueKey('tour-next')));
          await tester.pumpAndSettle();
        }
      }
      expect(tester.takeException(), isNull);
    });
  }
}
