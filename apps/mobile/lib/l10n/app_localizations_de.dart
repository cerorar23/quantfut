// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for German (`de`).
class AppLocalizationsDe extends AppLocalizations {
  AppLocalizationsDe([String locale = 'de']) : super(locale);

  @override
  String get accessBody1 =>
      'Ein statistisches Modell berechnet die Wahrscheinlichkeiten. Eine Wahrscheinlichkeit ist keine Gewissheit.';

  @override
  String get accessBody2 =>
      'Jeden Tag die wahrscheinlichsten, mit ihrer echten historischen Trefferquote.';

  @override
  String get accessBody3 =>
      'Verfolge den Fortschritt jeder Challenge und wie viel bis zum Abschluss fehlt.';

  @override
  String get accessBody4 =>
      'Mit Quote und gemeinsamer Wahrscheinlichkeit, damit du weißt, was du riskierst.';

  @override
  String get accessBody5 =>
      'Checke ein, schließe Angebote ab und lade Freunde ein, um Prognosen freizuschalten.';

  @override
  String get accessCardBody =>
      'Behalte deinen Fortschritt und deine Münzen auf allen Geräten.';

  @override
  String get accessCardTitle => 'Melde dich an, um fortzufahren';

  @override
  String get accessConsent =>
      'Ich bin mindestens 18 Jahre alt und akzeptiere die Nutzungsbedingungen und die Datenschutzerklärung.';

  @override
  String get accessConsentRequired =>
      'Setze den Haken, um mit Google fortzufahren.';

  @override
  String accessConsentRich(String terms, String privacy) {
    return 'Ich bin mindestens 18 Jahre alt und akzeptiere $terms und $privacy.';
  }

  @override
  String get accessContinueWithGoogle => 'Mit Google fortfahren';

  @override
  String get accessDisclaimer =>
      'Nur zu Informations- und Unterhaltungszwecken. Prognosen garantieren keine Ergebnisse.';

  @override
  String get accessDocumentOpenError =>
      'Das Dokument konnte nicht geöffnet werden.';

  @override
  String get accessForgotLink => 'Bisheriges Passwort wiederherstellen';

  @override
  String get accessForgotSent =>
      'Falls das Konto existiert, erhältst du Anweisungen per E-Mail.';

  @override
  String get accessFreeToStart => 'KOSTENLOS STARTEN';

  @override
  String get accessGenericError =>
      'Die Anmeldung konnte nicht abgeschlossen werden. Bitte versuche es erneut.';

  @override
  String get accessGoogleError =>
      'Anmeldung mit Google nicht möglich. Bitte versuche es erneut.';

  @override
  String get accessKicker1 => 'ECHTE WAHRSCHEINLICHKEITEN';

  @override
  String get accessKicker2 => 'HOHE WAHRSCHEINLICHKEIT';

  @override
  String get accessKicker3 => 'TREPPEN-CHALLENGE';

  @override
  String get accessKicker4 => 'KOMBIWETTE';

  @override
  String get accessKicker5 => 'MÜNZEN';

  @override
  String get accessLinkButton => 'Mein Konto verknüpfen';

  @override
  String get accessLinkEmail => 'E-Mail deines bisherigen Kontos';

  @override
  String get accessLinkIntro =>
      'Verknüpfe dein bisheriges Konto, um Guthaben und Zugang zu behalten.';

  @override
  String get accessLinkPassword => 'Bisheriges Passwort';

  @override
  String get accessNoCard => 'OHNE KARTE';

  @override
  String get accessOtherAccount => 'Anderes Konto verwenden';

  @override
  String get accessPreparingDocs => 'Wir bereiten die Zugangsdokumente vor.';

  @override
  String get accessPrivacy => 'Datenschutzerklärung';

  @override
  String get accessRetry => 'Anmeldung erneut versuchen';

  @override
  String get accessTagline =>
      'Spiele, Analysen und Verlauf. Eine Wahrscheinlichkeit ist keine Gewissheit.';

  @override
  String get accessTerms => 'Nutzungsbedingungen';

  @override
  String get accessTitle1 => 'Verstehe jedes Spiel mit Daten.';

  @override
  String get accessTitle2 => 'Prognosen mit sichtbarer Trefferquote.';

  @override
  String get accessTitle3 => 'Stufe für Stufe nach oben.';

  @override
  String get accessTitle4 => 'Ein Schein, vor den Spielen versiegelt.';

  @override
  String get accessTitle5 => 'Verdiene Münzen und schalte frei.';

  @override
  String get adsCardTitle => 'Videos mit Belohnung';

  @override
  String get adsFootnote =>
      'Die Münzen werden am Ende des Videos gutgeschrieben. Wenn du es vorher schließt, bekommst du keine.';

  @override
  String get adsLimitReached =>
      'Heutiges Limit erreicht. Komm nach 00:00 UTC wieder.';

  @override
  String get adsLoading => 'Video wird geladen…';

  @override
  String get adsPending => 'Deine Münzen kommen gleich an.';

  @override
  String adsProgress(int used, int cap) {
    return 'Heute: $used von $cap';
  }

  @override
  String get adsUnavailable =>
      'Derzeit sind keine Videos verfügbar. Versuche es später erneut.';

  @override
  String get adsVerifying => 'Deine Belohnung wird geprüft…';

  @override
  String adsWaitFor(String time) {
    return 'Nächstes Video in $time';
  }

  @override
  String adsWatchCta(int coins) {
    return 'Video ansehen · +$coins Münzen';
  }

  @override
  String alertsAbsencesOf(String team) {
    return 'Ausfälle von $team';
  }

  @override
  String get alertsAdvantage => 'Vorteil';

  @override
  String get alertsAdvantageEmpty => 'Keine Vorteile gemeldet.';

  @override
  String get alertsBackTrainingDesc => 'Bereits im Mannschaftstraining';

  @override
  String get alertsBadgeApplied => 'ANGEWENDET';

  @override
  String get alertsBadgeDoubt => 'FRAGLICH';

  @override
  String get alertsBadgeDuty => 'NATIONALTEAM';

  @override
  String get alertsBadgeInjury => 'VERLETZUNG';

  @override
  String get alertsBadgeNone => 'KEINE MELDUNGEN';

  @override
  String get alertsBadgePending => 'AUSSTEHEND';

  @override
  String get alertsBadgeReturns => 'ZURÜCK';

  @override
  String get alertsBadgeSuspension => 'SPERRE';

  @override
  String alertsChecked(String when) {
    return 'Geprüft $when';
  }

  @override
  String alertsCheckedFooter(String when) {
    return 'GEPRÜFT $when · stündliche Aktualisierung';
  }

  @override
  String get alertsDisadvantage => 'Nachteil';

  @override
  String get alertsDisadvantageEmpty => 'Keine Nachteile gemeldet.';

  @override
  String get alertsDoubt => 'Fraglich';

  @override
  String alertsDutyReturns(String when) {
    return 'Bei der Nationalmannschaft · zurück $when';
  }

  @override
  String alertsEarlyMonth(String month) {
    return 'Anfang $month';
  }

  @override
  String alertsLastElevenVs(String rival, String date) {
    return 'letzte Startelf, vs $rival · $date';
  }

  @override
  String alertsLateMonth(String month) {
    return 'Ende $month';
  }

  @override
  String get alertsLineupsKicker => '// AUFSTELLUNGEN';

  @override
  String get alertsLineupsTitle => 'LETZTE BEKANNTE STARTELF';

  @override
  String alertsMidMonth(String month) {
    return 'Mitte $month';
  }

  @override
  String alertsNbaReportSummary(num count, num minutes) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Spieler im Bericht',
      one: '1 Spieler im Bericht',
    );
    return '$_temp0 · $minutes Min. Ausfälle';
  }

  @override
  String get alertsNoAlertsBody =>
      'Keine Ausfälle oder fraglichen Spieler für dieses Spiel gemeldet.';

  @override
  String get alertsNoAlertsTitle => 'KEINE MELDUNGEN';

  @override
  String get alertsNoCheck =>
      'Für dieses Spiel gibt es noch keine Ausfall-Prüfung. Hat die Liga diese Daten nicht, heißt das nicht, dass niemand verletzt ist.';

  @override
  String get alertsNoLineupDesc =>
      'Die Startelf wird eine Stunde vor Anpfiff bestätigt und erscheint hier mit Fotos.';

  @override
  String alertsNoLineupSaved(String team) {
    return '$team · keine gespeicherte Aufstellung';
  }

  @override
  String get alertsNote =>
      'Ausfälle können sich bis zum Anpfiff ändern. Die offizielle Aufstellung erscheint kurz vor dem Spiel.';

  @override
  String get alertsOut => 'Nicht verfügbar';

  @override
  String get alertsReasonFoot => 'Knöchel- oder Fußverletzung';

  @override
  String get alertsReasonIllness => 'Krankheit';

  @override
  String get alertsReasonInjury => 'Verletzung';

  @override
  String get alertsReasonKnee => 'Knieverletzung';

  @override
  String get alertsReasonKnock => 'Prellung';

  @override
  String get alertsReasonMuscle => 'Muskelverletzung';

  @override
  String get alertsReasonSuspension => 'Sperre';

  @override
  String get alertsReasonUnknown => 'Grund nicht angegeben';

  @override
  String alertsReturnsWhen(String when) {
    return 'Zurück $when';
  }

  @override
  String get alertsSource => 'Quelle: API-Football';

  @override
  String alertsSummary(int out, int doubt) {
    String _temp0 = intl.Intl.pluralLogic(
      out,
      locale: localeName,
      other: '$out Ausfälle',
      one: '1 Ausfall',
    );
    String _temp1 = intl.Intl.pluralLogic(
      doubt,
      locale: localeName,
      other: '$doubt Fragliche',
      one: '1 Fraglicher',
    );
    return '$_temp0 · $_temp1';
  }

  @override
  String get alertsSuspended => 'Gesperrt';

  @override
  String get alertsTennisNoIssues => 'Keine Vorfälle in den letzten 7 Tagen';

  @override
  String get anAveragesLast10 => '// Durchschnitte · Letzte 10';

  @override
  String get anBttsShort => 'BEIDE TREFFEN';

  @override
  String anDrawsCount(int count) {
    return '$count UNENTSCHIEDEN';
  }

  @override
  String anGoalsDiff(int gf, int gc) {
    return '$gf TF · $gc GT';
  }

  @override
  String get anGoalsPerMatchShort => 'TORE / SPIEL';

  @override
  String anH2hMatchCount(int n) {
    return '// $n SPIELE';
  }

  @override
  String get anHowTheyArrive => 'Formkurve';

  @override
  String get anLast5Matches => '// LETZTE 5 SPIELE';

  @override
  String get anLastMatch => 'LETZTES';

  @override
  String anLeagueRound(String league, String round) {
    return '// $league · SPIELTAG $round';
  }

  @override
  String get anMetricBtts => 'BEIDE TREFFEN';

  @override
  String get anMetricCleanSheet => 'WEISSE WESTE';

  @override
  String get anMetricCorners => 'ECKBÄLLE';

  @override
  String get anMetricGoalsAgainst => 'GEGENTORE';

  @override
  String get anMetricGoalsFor => 'TORE ERZIELT';

  @override
  String get anMetricOver25 => 'ÜBER 2,5 TORE';

  @override
  String get anMetricShots => 'SCHÜSSE';

  @override
  String get anMetricShotsOnTarget => 'SCHÜSSE AUFS TOR';

  @override
  String get anMetricXgAgainst => 'xG GEGENTORE';

  @override
  String get anMetricXgFor => 'xG ERZIELT';

  @override
  String get anNavForm => 'Form';

  @override
  String get anNavH2h => 'Direkter Vergleich';

  @override
  String get anNavStandings => 'Tabelle';

  @override
  String get anNavSummary => 'Übersicht';

  @override
  String get anNoForm => 'Form nicht verfügbar';

  @override
  String get anNoH2h => 'Keine direkten Duelle erfasst';

  @override
  String get anNoStandings => 'Tabelle nicht verfügbar';

  @override
  String get anOver25Short => 'ÜBER 2,5';

  @override
  String get anPlayoff => 'PLAY-OFF';

  @override
  String anPointsOutOf(int points) {
    return '$points PKT VON 15';
  }

  @override
  String get anPromotion => 'AUFSTIEG';

  @override
  String get anRadarAttack => 'ANGRIFF';

  @override
  String get anRadarCorners => 'ECKBÄLLE';

  @override
  String get anRadarCreation => 'KREATIVITÄT';

  @override
  String get anRadarDefense => 'ABWEHR';

  @override
  String get anRadarFinishing => 'ABSCHLUSS';

  @override
  String get anRelegation => 'ABSTIEG';

  @override
  String get anScopeAll => 'ALLE';

  @override
  String get anScopeHomeAway => 'HEIM · AUSW.';

  @override
  String get anScopeHomeAwayCaption => 'HEIM · AUSWÄRTS';

  @override
  String get anScopeLast10Caption => 'LETZTE 10 · 10';

  @override
  String anSeenFrom(String team) {
    return 'Aus Sicht von $team';
  }

  @override
  String anStandingsCalloutAhead(
    String teamA,
    int posA,
    int ptsA,
    int diff,
    String teamB,
    int posB,
    int ptsB,
  ) {
    return '$teamA $posA. · $ptsA Pkt · +$diff vor $teamB ($posB., $ptsB Pkt)';
  }

  @override
  String anStandingsCalloutTied(String teamA, String teamB, int pts) {
    return '$teamA und $teamB punktgleich mit $pts Pkt';
  }

  @override
  String get anStandingsTitle => 'Tabelle';

  @override
  String anStreakLosses(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count NIEDERLAGEN IN FOLGE',
      one: '1 NIEDERLAGE',
    );
    return '$_temp0';
  }

  @override
  String anStreakUnbeaten(int count) {
    return '$count UNGESCHLAGEN';
  }

  @override
  String anStreakWins(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count SIEGE IN FOLGE',
      one: '1 SIEG',
    );
    return '$_temp0';
  }

  @override
  String get anVenueAway => 'AUSW.';

  @override
  String get anVenueHome => 'HEIM';

  @override
  String anViewAllMatches(int n) {
    return 'ALLE $n SPIELE ANZEIGEN';
  }

  @override
  String anWinsTeam(int count, String team) {
    return '$count SIEGE $team';
  }

  @override
  String get apiGoogleNotVerified =>
      'Google konnte die Anmeldung nicht verifizieren.';

  @override
  String get apiInvalidResponse => 'Ungültige Antwort des Servers.';

  @override
  String get apiInvalidSession => 'Ungültige Sitzung.';

  @override
  String apiLoadFailed(int status) {
    return 'Die Informationen konnten nicht geladen werden (HTTP $status).';
  }

  @override
  String get apiOffline =>
      'Verbindung nicht möglich. Prüfe deine Verbindung und versuche es erneut.';

  @override
  String get apiSessionExpired => 'Bitte melde dich erneut an.';

  @override
  String get apiSignInWithGoogle => 'Melde dich mit Google an.';

  @override
  String get artAnalyzeEach => 'ANALYSIERE JEDE AUSWAHL';

  @override
  String get artCorners => 'ECKEN';

  @override
  String get artFootball => 'FUSSBALL';

  @override
  String get artForm => 'FORM';

  @override
  String get artGoals => 'TORE';

  @override
  String get artHeadToHead => 'DIREKTVERGLEICH';

  @override
  String get artHeading0 => 'FUSSBALL + NBA';

  @override
  String get artHeading1 => 'KONTEXT ZÄHLT';

  @override
  String get artHeading2 => 'ENTDECKE DIE MÄRKTE';

  @override
  String get artHeading3 => 'VERLAUF IM BLICK';

  @override
  String get artHeading4 => 'DATEN + DEIN URTEIL';

  @override
  String get artLost => 'VERLOREN';

  @override
  String get artNba => 'NBA';

  @override
  String get artNotCertainty => 'KEINE GEWISSHEIT';

  @override
  String get artProbability => 'WAHRSCHEINLICHKEIT';

  @override
  String get artRegisteredRate => 'ERFASSTE TREFFERQUOTE';

  @override
  String get artStats => 'STATISTIKEN';

  @override
  String get artTagline => 'ANALYSIEREN. VERGLEICHEN. ENTDECKEN.';

  @override
  String get artTennis => 'TENNIS';

  @override
  String get artTransparency => 'TRANSPARENZ';

  @override
  String get artWon => 'GEWONNEN';

  @override
  String get bannerAwaiting =>
      'SPIEL BEENDET · offizielles Ergebnis ausstehend';

  @override
  String get bannerLive => 'SPIEL LÄUFT · Prognose vor Anpfiff versiegelt';

  @override
  String bannerLost(String score) {
    return 'VERLOREN$score · Prognose vor Anpfiff versiegelt';
  }

  @override
  String bannerWon(String score) {
    return 'GEWONNEN$score · Prognose vor Anpfiff versiegelt';
  }

  @override
  String get calendarEmpty => 'Keine Begegnungen für diese Filter.';

  @override
  String calendarMatchesCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Begegnungen',
      one: '$count Begegnung',
    );
    return '$_temp0';
  }

  @override
  String get calendarPickDate => 'Datum wählen';

  @override
  String get calendarSearchHint => 'Teams oder Ligen suchen';

  @override
  String get calendarTitle => 'Kalender · Ortszeit';

  @override
  String casesCount(int count, String formatted) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$formatted Fälle',
      one: '$formatted Fall',
    );
    return '$_temp0';
  }

  @override
  String get commonAll => 'Alle';

  @override
  String get commonAway => 'Gast';

  @override
  String get commonCancel => 'Abbrechen';

  @override
  String get commonClose => 'Schließen';

  @override
  String get commonConfirm => 'Bestätigen';

  @override
  String get commonConnecting => 'Verbindung wird hergestellt…';

  @override
  String get commonDraw => 'Unentschieden';

  @override
  String get commonHome => 'Heim';

  @override
  String get commonRefresh => 'Aktualisieren';

  @override
  String get commonRetry => 'Erneut versuchen';

  @override
  String get commonSeeVip => 'VIP-Zugang ansehen';

  @override
  String get commonToday => 'Heute';

  @override
  String get commonYesterday => 'Gestern';

  @override
  String countdownDays(int days, String time) {
    return '$days T $time';
  }

  @override
  String detailChecked(String date) {
    return 'Geprüft: $date';
  }

  @override
  String get detailFeaturedPickFree => 'TOP-PICK · KOSTENLOS';

  @override
  String get detailFeaturedPickUnlocked => 'TOP-PICK · FREIGESCHALTET';

  @override
  String get detailFeaturedPickVip => 'TOP-PICK · VIP';

  @override
  String get detailFormationPending => 'Formation ausstehend';

  @override
  String get detailH2hTitle => 'Direkter Vergleich (H2H)';

  @override
  String get detailInjuries => 'Gemeldete Ausfälle';

  @override
  String get detailLineups => 'Aufstellungen';

  @override
  String get detailLineupsPending => 'Aufstellungen noch nicht bestätigt.';

  @override
  String get detailLockedWithCoinsOrVip => 'mit Münzen oder VIP';

  @override
  String get detailModelMarkets => 'MODELLMÄRKTE';

  @override
  String get detailNoFeatured =>
      'Kein Tipp dieses Spiels kommt in die Hervorhebung (Quote ab 1,20 und Wahrscheinlichkeit ab 75 %). Die offenen Tipps stehen in der Liste unten.';

  @override
  String get detailNoH2h => 'Für dieses Spiel sind keine Begegnungen erfasst.';

  @override
  String get detailNoInjuries => 'Keine Ausfälle im vorliegenden Bericht.';

  @override
  String get detailNoInjuriesCheck => 'Es liegt keine Ausfallprüfung vor.';

  @override
  String get detailNoPicks =>
      'Für dieses Spiel gibt es keine veröffentlichten Prognosen.';

  @override
  String get detailNoSealedModel =>
      'Für dieses Spiel gibt es keine versiegelte Prognose. Unten findest du die Schätzungen des Modells.';

  @override
  String get detailNoSealedModelVip =>
      'Für dieses Spiel gibt es keine versiegelte Prognose. Unten stehen die Schätzungen des Modells, mit VIP.';

  @override
  String get detailNoStarters => 'Keine bestätigten Starter.';

  @override
  String detailOddAtPublish(String odd) {
    return 'Quote bei Veröffentlichung $odd';
  }

  @override
  String get detailReferee => 'Schiedsrichter';

  @override
  String get detailRefereePending => 'Schiedsrichter noch nicht bestätigt.';

  @override
  String get detailTabAlerts => 'Hinweise';

  @override
  String get detailTabH2h => 'H2H';

  @override
  String get detailTabPredictions => 'Prognosen';

  @override
  String get detailTabProps => 'Props';

  @override
  String get detailTabStats => 'Analyse';

  @override
  String detailUnlockAll(Object cost) {
    return 'ALLES FREISCHALTEN · $cost';
  }

  @override
  String get detailVipPickNotice => 'Dieses Spiel hat eine VIP-Prognose';

  @override
  String get dictAwayDefault => 'das Gastteam';

  @override
  String get dictHomeDefault => 'das Heimteam';

  @override
  String dictOddsAbove(String fair) {
    return 'Die veröffentlichte Quote liegt über der fairen Quote ($fair).';
  }

  @override
  String dictOddsBelow(String fair) {
    return 'Die veröffentlichte Quote liegt unter der fairen Quote ($fair); der Reiz liegt in der Wahrscheinlichkeit, nicht im Preis.';
  }

  @override
  String dictPick(String pick, String percent) {
    return '$pick mit einer berechneten Wahrscheinlichkeit von $percent.';
  }

  @override
  String get dictPickDefault => 'Die Prognose';

  @override
  String dictXg(
    String total,
    String home,
    String homeXg,
    String away,
    String awayXg,
  ) {
    return 'Die margenfreien Marktquoten implizieren $total erwartete Tore ($home $homeXg · $away $awayXg).';
  }

  @override
  String get disclaimerProbability =>
      'Eine Wahrscheinlichkeit ist keine Gewissheit. Entscheide informiert und spiele verantwortungsvoll.';

  @override
  String get factsAbsences => 'Ausfälle';

  @override
  String get factsDrew => 'Unentschieden';

  @override
  String get factsHideLineup => 'Elf ausblenden';

  @override
  String factsInCompetition(String competition) {
    return 'In $competition';
  }

  @override
  String get factsLastLineup => 'Letzte bekannte Aufstellung';

  @override
  String get factsLastMatch => 'Letztes Spiel';

  @override
  String factsLineupMeta(String rival, String date) {
    return 'gegen $rival · $date';
  }

  @override
  String get factsLineupNote =>
      'Das ist die Aufstellung dieses Spiels, keine Vorhersage für das heutige.';

  @override
  String get factsLost => 'Verloren';

  @override
  String get factsNoLineup => 'Noch keine Aufstellung gespeichert.';

  @override
  String get factsNoResult => 'Keine früheren Spiele erfasst.';

  @override
  String get factsSeeAlerts => 'Hinweise ansehen';

  @override
  String get factsShowLineup => 'Elf anzeigen';

  @override
  String get factsTitle => 'Spieldaten';

  @override
  String factsVs(String score, String rival) {
    return '$score gegen $rival';
  }

  @override
  String get factsWon => 'Gewonnen';

  @override
  String get famCardsSubtitle =>
      'Unter-Karten-Linien mit historischer Grundlage';

  @override
  String get famCardsTitle => 'Karten';

  @override
  String get famCornersSubtitle => 'Mehr und weniger Ecken im gesamten Spiel';

  @override
  String get famCornersTeamSubtitle =>
      'Heim und Gast, jeweils mit eigener Linie';

  @override
  String get famCornersTeamTitle => 'Ecken pro Team';

  @override
  String get famCornersTitle => 'Ecken insgesamt';

  @override
  String get famDoubleChanceSubtitle =>
      'Zwei mögliche Ergebnisse in einer Auswahl';

  @override
  String get famDoubleChanceTitle => 'Doppelte Chance';

  @override
  String get famGoalsSubtitle => 'Summen mit historisch geprüften Linien';

  @override
  String get famGoalsTitle => 'Tore im Spiel';

  @override
  String get famHandicapSubtitle =>
      'Schutzlinien und Unentschieden mit Rückerstattung';

  @override
  String get famHandicapTitle => 'Asiatisches Handicap';

  @override
  String get famNbaSubtitle =>
      'Explorative Auswertung · Bestätigung ausstehend';

  @override
  String get famNbaTeamTitle => 'NBA · Teampunkte';

  @override
  String get famNbaTotalTitle => 'NBA · Spielsumme';

  @override
  String get famNbaWinnerTitle => 'NBA · Sieger';

  @override
  String get famTeamGoalsSubtitle =>
      'Mindestens ein Tor von Heim- oder Gastteam';

  @override
  String get famTeamGoalsTitle => 'Ein Team trifft';

  @override
  String get famWinnerSubtitle => '1X2-Ergebnis mit hoher Wahrscheinlichkeit';

  @override
  String get famWinnerTitle => 'Spielsieger';

  @override
  String get featAgenda => 'Spielplan vorübergehend nicht verfügbar';

  @override
  String get featBalance => 'Verlauf in Vorbereitung';

  @override
  String get featCommunity => 'Community in Vorbereitung';

  @override
  String get featLanguages => 'Übersetzungen in Vorbereitung';

  @override
  String get featMatchData => 'Spieldaten vorübergehend nicht verfügbar';

  @override
  String get featMeasurement => 'Messung in Vorbereitung';

  @override
  String get featNba => 'NBA-Modell im Training';

  @override
  String get featNotifications => 'Benachrichtigungen in Vorbereitung';

  @override
  String get featPurchases => 'Käufe in Vorbereitung';

  @override
  String get featStats => 'Statistiken vorübergehend nicht verfügbar';

  @override
  String get featVip => 'VIP-Zugang vorübergehend nicht verfügbar';

  @override
  String get featureTraining => 'Modell im Training';

  @override
  String get fixtureFinished => 'BEENDET';

  @override
  String get fixtureLive => 'LIVE';

  @override
  String get fixtureLocalTime => 'ORTSZEIT';

  @override
  String get fixtureStartsIn => 'BEGINNT IN';

  @override
  String get fixtureTbd => 'NOCH OFFEN';

  @override
  String get forecastCanFail =>
      'Eine Prognose kann scheitern; Wahrscheinlichkeit garantiert kein Ergebnis.';

  @override
  String get forecastFeatured => 'HERVORGEHOBEN';

  @override
  String get forecastFree => 'KOSTENLOS';

  @override
  String get forecastHalfTime => 'HALBZEIT';

  @override
  String get forecastInPlay => 'LÄUFT';

  @override
  String get forecastLiveScore => 'Live-Ergebnis';

  @override
  String forecastLiveScoreAgo(int minutes) {
    return 'Live-Ergebnis · vor $minutes Min. aktualisiert';
  }

  @override
  String get forecastMarketNote =>
      'Wahrscheinlichkeiten aus margenfreien Marktquoten berechnet: Diese Liga hat kein eigenes Modell.';

  @override
  String get forecastOddsAtPublish => 'Quote bei Veröffentlichung';

  @override
  String forecastProbCalc(String percent) {
    return '$percent berechnete Wahrsch.';
  }

  @override
  String get forecastSeeStats => 'Spielstatistiken ansehen';

  @override
  String get forecastSourceMarket => 'MARKTQUOTEN';

  @override
  String get forecastSourceModel => 'ALGORITHMISCHES MODELL';

  @override
  String get forecastTitle => 'ALGORITHMISCHES MODELL';

  @override
  String get forecastUnlocked => 'FREIGESCHALTET';

  @override
  String get forecastVerdictTitle => '💡  ZUSAMMENFASSUNG DER PROGNOSE';

  @override
  String get formatScheduleUnavailable => 'Uhrzeit nicht verfügbar';

  @override
  String get groupBtts => 'BEIDE TEAMS TREFFEN';

  @override
  String get groupCards => 'KARTEN';

  @override
  String get groupCorners => 'ECKEN';

  @override
  String get groupDoubleChance => 'DOPPELTE CHANCE';

  @override
  String get groupDrawNoBet => 'WETTE OHNE UNENTSCHIEDEN';

  @override
  String get groupFirstHalf => '1. HALBZEIT';

  @override
  String get groupGoals => 'TORE';

  @override
  String get groupHandicap => 'HANDICAP';

  @override
  String get groupResult => 'ERGEBNIS';

  @override
  String get groupSpecials => 'SPEZIAL';

  @override
  String get groupTeamGoals => 'TEAMTORE';

  @override
  String get guideBody1 =>
      'Hat eine Prognose 75 % Wahrscheinlichkeit, erwartet das Modell, dass sie bei einer ähnlichen Situation etwa 3 von 4 Mal eintritt. Das heißt, 1 von 4 Mal tritt sie nicht ein. Keine Daten garantieren ein bestimmtes Ergebnis.';

  @override
  String get guideBody2 =>
      'Die Quote setzt ein Wettanbieter und sie enthält dessen Marge. Die Wahrscheinlichkeit des Modells mit der in der Quote enthaltenen zu vergleichen, hilft einzuschätzen, ob der Preis vernünftig ist; das Ergebnis sichert es nicht.';

  @override
  String get guideBody3 =>
      'Sie werden vor dem Anpfiff mit Wahrscheinlichkeit und Referenzquote veröffentlicht und können nicht geändert werden. So kannst du die echte historische Trefferquote mit der versprochenen vergleichen.';

  @override
  String get guideBody4 =>
      'Bei einer Kombiwette ist die gemeinsame Wahrscheinlichkeit das Produkt der einzelnen und sinkt daher schnell, wenn du Spiele hinzufügst. Eine hohe Quote spiegelt meist genau das wider.';

  @override
  String get guideBody5 =>
      'Jede Challenge läuft in Schritten, und der nächste zählt nur, wenn der vorherige erfüllt ist. Sieh dir Fortschritt und Verlauf an, auch gescheiterte Challenges, bevor du einer folgst.';

  @override
  String get guideBody6 =>
      'QuantFut ist kein Wettanbieter und sichert keine Gewinne zu. Wenn du wettest, setze nur Geld, dessen Verlust du verkraften kannst, und nur als Volljähriger. Wenn das Spielen kein Zeitvertreib mehr ist, hol dir Hilfe.';

  @override
  String get guideHead1 => 'Eine Wahrscheinlichkeit ist keine Gewissheit';

  @override
  String get guideHead2 =>
      'Die Quote ist ein Preis, nicht die Meinung des Modells';

  @override
  String get guideHead3 => 'Jede Prognose wird vor dem Spiel versiegelt';

  @override
  String get guideHead4 => 'Mehr Auswahlen, geringere Wahrscheinlichkeit';

  @override
  String get guideHead5 => 'Es geht jeweils eine Stufe nach oben';

  @override
  String get guideHead6 => 'Es dient der Information und Unterhaltung';

  @override
  String get guideNext => 'Weiter';

  @override
  String get guidePrevious => 'Zurück';

  @override
  String get guideRespRule1 => 'Nur mit Geld, das du verlieren kannst';

  @override
  String get guideRespRule2 => 'Nur wenn du volljährig bist';

  @override
  String get guideRespRule3 => 'Wenn es kein Hobby mehr ist, hole dir Hilfe';

  @override
  String get guideSubtitle =>
      'Lerne die Daten zu lesen, bevor du entscheidest.';

  @override
  String get guideTitle => 'Prognose-Leitfaden';

  @override
  String get guideTopic1 => 'WAHRSCHEINLICHKEIT';

  @override
  String get guideTopic2 => 'QUOTE';

  @override
  String get guideTopic3 => 'HOHE WAHRSCHEINLICHKEIT';

  @override
  String get guideTopic4 => 'KOMBIWETTE';

  @override
  String get guideTopic5 => 'TREPPEN-CHALLENGE';

  @override
  String get guideTopic6 => 'VERANTWORTUNG';

  @override
  String guideTopicCount(int count) {
    return '$count Themen';
  }

  @override
  String get h2hDrawBadge => 'UNT';

  @override
  String get h2hDraws => 'UNENTSCHIEDEN';

  @override
  String get h2hFirstDuelRow => 'Erstes Aufeinandertreffen';

  @override
  String get h2hRecentMatches => 'LETZTE DIREKTDUELLE';

  @override
  String historyRange(int days, String from, String to) {
    return 'Letzte $days Tage mit Spielen: $from – $to';
  }

  @override
  String get homeAgendaTitle => 'Spielplan';

  @override
  String get homeBannerClose => 'Hinweis schließen';

  @override
  String get homeByDate => 'Spiele nach Datum und Uhrzeit';

  @override
  String homeCoinsUnlocks(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Reicht für $count Freischaltungen',
      one: 'Reicht für 1 Freischaltung',
    );
    return '$_temp0';
  }

  @override
  String get homeFeatured => 'Tipp des Tages';

  @override
  String get homeFeedError =>
      'Die Daten dieser Sportart konnten nicht geladen werden.';

  @override
  String homeForecastAt(String when, String mexico) {
    return 'Prognose am $when ($mexico Uhr mexikanischer Zeit)';
  }

  @override
  String get homeForecastPending => 'Prognose ausstehend';

  @override
  String get homeHitTitle => 'Trefferquote · 30 Tage';

  @override
  String get homeMenuTooltip => 'Menü';

  @override
  String get homeNoMatchesDay => 'An diesem Tag gibt es keine Spiele.';

  @override
  String get homePlayersWithPicks => 'Spieler mit Prognose';

  @override
  String get homeSeeAll => 'Alle ansehen';

  @override
  String homeTicketJoint(String percent) {
    return 'Gem. Wahrsch. $percent';
  }

  @override
  String homeTicketLegs(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Auswahlen',
      one: '$count Auswahl',
    );
    return '$_temp0';
  }

  @override
  String homeTicketOdds(String value) {
    return 'Quote $value';
  }

  @override
  String get homeTicketsEmpty => 'Heute noch keine Scheine';

  @override
  String get homeTicketsTitle => 'Scheine des Tages';

  @override
  String get homeToday => 'Heute';

  @override
  String get homeTomorrow => 'Morgen';

  @override
  String get homeViewFreePick => 'Kostenlosen Tipp ansehen';

  @override
  String get imageCredits =>
      'Fotos: Wikimedia Commons (CC BY-SA). Urheber stehen auf der Seite jedes Spiels.';

  @override
  String get imageUnavailable => 'Bild nicht verfügbar';

  @override
  String get inboxEmpty => 'Du hast noch keine Hinweise.';

  @override
  String get inboxEmptySubtitle =>
      'Hier siehst du neue Prognosen, Ausfälle und Ergebnisse deiner Sportarten.';

  @override
  String get inboxMatch => 'Spiel';

  @override
  String inboxSportTag(String sport) {
    return 'Sportart: $sport';
  }

  @override
  String get inboxTitle => 'Hinweise';

  @override
  String inboxUnread(int count) {
    return '$count ungelesen';
  }

  @override
  String ladderActiveCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Challenges laufen',
      one: '1 Challenge läuft',
    );
    return '$_temp0';
  }

  @override
  String get ladderActiveReto => 'Leiter · Aktive Herausforderung';

  @override
  String get ladderBalance => 'aktuelles Guthaben';

  @override
  String get ladderChance => 'bis zum Abschluss';

  @override
  String get ladderEmpty => 'Es sind keine aktiven Challenges veröffentlicht.';

  @override
  String ladderEstimateNote(String avg) {
    return 'Schätzung: nutzt die Wahrscheinlichkeit der laufenden Stufe und den Durchschnitt der übrigen ($avg). Keine Garantie.';
  }

  @override
  String get ladderEstimateNoteTarget =>
      'Schätzung: aus der noch fehlenden Auszahlung und der Marge des Buchmachers. Keine Garantie.';

  @override
  String get ladderFreeHint =>
      'Eine kostenlose Stufe: die mit der höchsten Wahrscheinlichkeit.';

  @override
  String get ladderHideSteps => 'Stufen ausblenden';

  @override
  String get ladderHistoryDone => 'Geschafft';

  @override
  String get ladderHistoryEmpty =>
      'Noch keine beendeten Challenges. Sobald eine endet, erscheint sie hier mit ihrem Ergebnis.';

  @override
  String get ladderHistoryExpired => 'Abgelaufen, nicht abgeschlossen';

  @override
  String ladderHistoryFailedAt(int step) {
    return 'Gescheitert an Stufe $step';
  }

  @override
  String ladderHistoryRate(String rate) {
    return 'Erfolgsquote: $rate';
  }

  @override
  String ladderHistoryResult(String roi) {
    return 'Gesamtergebnis: $roi';
  }

  @override
  String get ladderHistoryShown =>
      'Angezeigt werden die zuletzt geschafften Challenges und die letzte gescheiterte.';

  @override
  String ladderHistorySummary(int done, int closed) {
    return '$done geschafft von $closed beendeten';
  }

  @override
  String get ladderHistoryTitle => 'Challenge-Verlauf';

  @override
  String get ladderNoteInPlay =>
      'Eine Stufe wartet auf ihr Ergebnis. Die Challenge läuft weiter.';

  @override
  String get ladderNoteToPick =>
      'Die nächste Stufe steht noch aus; das kann Tage dauern. Die Challenge läuft weiter.';

  @override
  String get ladderOddsAccumulated => 'Akkumulierte Quote';

  @override
  String ladderRemaining(int remaining) {
    String _temp0 = intl.Intl.pluralLogic(
      remaining,
      locale: localeName,
      other: 'noch $remaining',
      one: 'noch 1',
    );
    return '$_temp0';
  }

  @override
  String get ladderRestartHint =>
      'Wenn eine Stufe fehlschlägt, beginnt die Leiter von vorn.';

  @override
  String get ladderShowSteps => 'Stufen anzeigen';

  @override
  String get ladderStatusInPlay => 'Läuft';

  @override
  String get ladderStatusToPick => 'Auswahl offen';

  @override
  String ladderStepOf(int current, int goal) {
    return 'Stufe $current von $goal';
  }

  @override
  String get ladderStepProb => 'Wahrsch. dieser Stufe';

  @override
  String ladderTitle(Object id, int steps) {
    String _temp0 = intl.Intl.pluralLogic(
      steps,
      locale: localeName,
      other: '$steps Stufen',
      one: '$steps Stufe',
    );
    return 'Challenge #$id · $_temp0';
  }

  @override
  String ladderWonOf(int won, int goal) {
    return '$won von $goal gewonnen';
  }

  @override
  String get languageChangeLater =>
      'Du kannst es später in deinem Profil ändern.';

  @override
  String get languageDetected => 'ERKANNT';

  @override
  String get languageFirstBadge => 'Spracheinstellung';

  @override
  String get languageFirstHint =>
      'Lege die Sprache der Analyse für ein besseres Erlebnis fest';

  @override
  String get languageFirstTitle => 'Wähle deine Sprache';

  @override
  String get languageHint =>
      'Wähle die Sprache. Sie wird auf diesem Gerät und in deinem Konto gespeichert.';

  @override
  String get languageTitle => 'App-Sprache';

  @override
  String get ledgerAd => 'Video mit Belohnung';

  @override
  String get ledgerAttendance => 'Check-in';

  @override
  String get ledgerInvitee => 'Willkommensprämie';

  @override
  String get ledgerOffer => 'Angebot abgeschlossen';

  @override
  String get ledgerReferralReversal => 'Empfehlungsprämie zurückgebucht';

  @override
  String get ledgerReferrer => 'Empfehlungsprämie';

  @override
  String get ledgerReversal => 'Angebot storniert';

  @override
  String get ledgerUnlock => 'Prognose freigeschaltet';

  @override
  String get levelHigh => 'HOHE WAHRSCH.';

  @override
  String get levelModerate => 'MODERAT';

  @override
  String get levelSolid => 'SOLIDE';

  @override
  String get lineAwayScores => 'Gastteam trifft · über 0,5 Tore';

  @override
  String get lineDoubleChance => 'Doppelte Chance · 1X / X2 / 12';

  @override
  String lineHandicap(String line) {
    return 'Handicap $line';
  }

  @override
  String get lineHomeScores => 'Heimteam trifft · über 0,5 Tore';

  @override
  String lineTeamCorners(String team, String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'über $line Ecken',
      'other': 'unter $line Ecken',
    });
    return '$team: $_temp0';
  }

  @override
  String get lineWinner => 'Sieger · Auswahl mit hoher Wahrscheinlichkeit';

  @override
  String get maintenanceNotice =>
      'Wir führen Wartungsarbeiten durch. Einige Funktionen können länger dauern.';

  @override
  String get marketAwayScores => 'Gastteam trifft';

  @override
  String get marketBtts => 'Beide Teams treffen';

  @override
  String get marketCards => 'Karten';

  @override
  String get marketCorners => 'Ecken';

  @override
  String get marketCornersAway => 'Ecken des Gastteams';

  @override
  String get marketCornersHome => 'Ecken des Heimteams';

  @override
  String get marketDoubleChance => 'Doppelte Chance';

  @override
  String get marketGoals => 'Tore';

  @override
  String get marketGoalsAway => 'Tore des Gastteams';

  @override
  String get marketGoalsHome => 'Tore des Heimteams';

  @override
  String get marketHandicap => 'Handicap';

  @override
  String get marketHomeScores => 'Heimteam trifft';

  @override
  String get marketHtBtts => 'Beide Teams treffen in der 1. Halbzeit';

  @override
  String get marketHtGoal => 'Tor in der 1. Halbzeit';

  @override
  String get marketNo => 'Nein';

  @override
  String marketOverLine(String line) {
    return 'Über $line';
  }

  @override
  String get marketResult1x2 => 'Ergebnis 1X2';

  @override
  String marketUnderLine(String line) {
    return 'Unter $line';
  }

  @override
  String get marketUnknown => 'Markt';

  @override
  String get marketWinToNil => 'Sieg ohne Gegentor';

  @override
  String get marketYes => 'Ja';

  @override
  String get marketsAndResults => 'Märkte und Ergebnisse';

  @override
  String marketsEvidenceAt(String date) {
    return 'Stand der Belege: $date';
  }

  @override
  String get marketsFamiliesRadar => 'Marktfamilien im Radar';

  @override
  String marketsHistoricHit(String percent) {
    return 'historische Trefferquote $percent';
  }

  @override
  String marketsHitCount(int won, int resolved) {
    return '$won/$resolved veröffentlicht';
  }

  @override
  String get marketsInReview => 'In Prüfung: keine bestätigte Linie';

  @override
  String get marketsModelActive => 'MODELL AKTIV';

  @override
  String get marketsNoLineLabel => 'keine bestätigte Linie';

  @override
  String get marketsNoPublications => 'Noch keine Veröffentlichungen';

  @override
  String get marketsNoResolved => 'Keine ausgewerteten Prognosen';

  @override
  String marketsPublished(int won, int cases) {
    return 'Gewonnen $won/$cases';
  }

  @override
  String marketsPublishedWon(int won, int cases, String percent) {
    return '$won/$cases Prognosen gewonnen · $percent';
  }

  @override
  String get marketsRadarNote =>
      'Der Ring ist die historische Trefferquote der besten validierten Linie jedes Marktes; „Veröffentlicht“ sind die bereits ausgewerteten Prognosen. Es sind Prognosen vor dem Spiel, keine Live-Hinweise, und keine Wahrscheinlichkeit garantiert ein Ergebnis.';

  @override
  String get marketsTabGame => 'Spiel';

  @override
  String get marketsTabGames => 'Spiele';

  @override
  String get marketsTabPlayers => 'Spieler';

  @override
  String get matchAwaitingResult => 'Ergebnis ausstehend';

  @override
  String mdCornersTotal(Object total) {
    return 'Ecken · gesamt $total';
  }

  @override
  String get mdEmptyHistory =>
      'In diesem Markt gibt es noch keine ausgewerteten Prognosen.';

  @override
  String get mdEmptyToday =>
      'Für diesen Markt sind derzeit keine Prognosen verfügbar. Sie erscheinen, wenn das Modell sie vor dem Spiel veröffentlicht.';

  @override
  String get mdHitRate => 'Trefferquote';

  @override
  String get mdLineConfirmed => 'Bestätigt';

  @override
  String get mdLineNotDeployed => 'Nicht eingesetzt';

  @override
  String get mdLineReview => 'In Prüfung';

  @override
  String get mdLineShort => 'Kleine Stichprobe';

  @override
  String get mdLoadError => 'Der Verlauf konnte nicht geladen werden.';

  @override
  String get mdModel => 'MODELL';

  @override
  String get mdNoDate => 'Ohne Datum';

  @override
  String get mdOverall => 'Gesamt';

  @override
  String get mdTabPrevious => 'Frühere';

  @override
  String mdTabToday(int count) {
    return 'Heute ($count)';
  }

  @override
  String get mdValidatedLines => 'Validierte Linien';

  @override
  String get mmChance => 'GELEGENHEIT';

  @override
  String get mmDisclaimer =>
      'Das ist eine Modellanalyse, keine Wettempfehlung. Die „faire Quote“ ist 1/Wahrscheinlichkeit: Sie ist keine Buchmacherquote. Eine Prognose kann scheitern.';

  @override
  String get mmFairOdds => 'faire Quote';

  @override
  String mmGroupCount(String group, int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Märkte',
      one: '$count Markt',
    );
    return '$group · $_temp0';
  }

  @override
  String mmLocked(int count) {
    return '$count gesperrt';
  }

  @override
  String mmOpen(int count) {
    return '$count offen';
  }

  @override
  String get mmOrderSettled =>
      'Treffer zuerst, von der höchsten zur niedrigsten Quote';

  @override
  String mmProb(int value) {
    return '$value % Wahrsch.';
  }

  @override
  String get mmPublishedOdds => 'veröffentlichte Quote';

  @override
  String get mmResultLoss => 'Verfehlt';

  @override
  String get mmResultPush => 'Rückerstattung';

  @override
  String get mmResultWin => 'Treffer';

  @override
  String get mmScoresTitle => 'Wahrscheinlichste Ergebnisse';

  @override
  String get mmScoresVip => 'Die wahrscheinlichsten Ergebnisse sind für VIP.';

  @override
  String get mmTitle => 'Spielmärkte';

  @override
  String get moreApp => 'App';

  @override
  String get moreGuide => 'Prognose-Leitfaden';

  @override
  String get moreGuideSub =>
      'Wahrscheinlichkeiten, Quoten und Challenges lesen';

  @override
  String get moreLearn => 'Lernen';

  @override
  String get moreLegal => 'Rechtliches';

  @override
  String get moreMySportsSub => 'Ordne und wähle, welche Sportarten du siehst';

  @override
  String get moreRate => 'App bewerten';

  @override
  String get moreRateSub => 'Teile deine Meinung';

  @override
  String get moreShare => 'App teilen';

  @override
  String get moreShareMessage =>
      'Schau dir QuantFut an: Fußball-Wahrscheinlichkeiten auf Datenbasis, ohne Versprechen. https://pronosticosdeportivos.pro';

  @override
  String get moreShareSub => 'Lade deine Freunde ein';

  @override
  String get moreStoreError => 'Der App-Store konnte nicht geöffnet werden.';

  @override
  String get moreVipSubtitle => 'Alle Prognosen, ohne Münzen';

  @override
  String get navCoins => 'Coins';

  @override
  String get navHome => 'Start';

  @override
  String get navMarkets => 'Märkte';

  @override
  String get navPicks => 'Picks';

  @override
  String get navPredictions => 'Prognosen';

  @override
  String get navProfile => 'Profil';

  @override
  String get nbaAvailFootnote =>
      'Die Ausfallminuten summieren die durchschnittliche Spielzeit der gemeldeten Spieler. Falls ein Team seinen Bericht nicht einreicht, wird dies hier angezeigt.';

  @override
  String get nbaAvailKicker => '// OFFIZIELLER VERLETZUNGSBERICHT';

  @override
  String get nbaAvailTitle => 'VERFÜGBARKEIT';

  @override
  String nbaAwayRecord(String record) {
    return 'AUSWÄRTS · $record';
  }

  @override
  String get nbaBackToBackYesterday => 'BACK-TO-BACK · GESTERN GESPIELT';

  @override
  String nbaCompDom(String team, int n, int total) {
    return '$team besser in $n von $total';
  }

  @override
  String nbaCompTied(int n, int total) {
    return 'Gleichstand bei Metriken ($n von $total)';
  }

  @override
  String get nbaCompTitle => 'VERGLEICH';

  @override
  String get nbaConfEast => 'Osten';

  @override
  String nbaConfStandingsKicker(String conf, int n) {
    return '// CONFERENCE $conf · $n TEAMS';
  }

  @override
  String get nbaConfWest => 'Westen';

  @override
  String get nbaFactorAwayForm => 'Stark auswärts';

  @override
  String get nbaFactorHomeForm => 'Heimstark';

  @override
  String get nbaFactorRecordBest => 'Bessere Bilanz';

  @override
  String get nbaFactorRecordTied => 'Gleiche Bilanz';

  @override
  String get nbaFactorRestAdvantage => 'Mehr Erholung';

  @override
  String get nbaFactorRestTied => 'Gleiche Erholung';

  @override
  String get nbaFactorStreakBest => 'Bessere Serie';

  @override
  String get nbaFactorStreakTied => 'Gleiche Serie';

  @override
  String get nbaFormLast6 => '// LETZTE 6 SPIELE';

  @override
  String nbaH2hLastN(int n) {
    return '// LETZTE $n SPIELE';
  }

  @override
  String nbaHomeRecord(String record) {
    return 'HEIM · $record';
  }

  @override
  String nbaInjuriesBadgeBajasDudas(int bajas, int dudas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas Ausfälle',
      one: '$bajas Ausfall',
    );
    return '$_temp0 · $dudas fraglich';
  }

  @override
  String nbaInjuriesBadgeBajasOnly(int bajas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas Ausfälle',
      one: '$bajas Ausfall',
    );
    return '$_temp0';
  }

  @override
  String nbaInjuriesBadgeDudasOnly(int dudas) {
    return '$dudas fraglich';
  }

  @override
  String get nbaInjuriesClean =>
      'Keine Sperren oder verletzungsbedingte Ausfälle im offiziellen Bericht.';

  @override
  String get nbaInjuriesFullRoster => 'Vollständiger Kader';

  @override
  String nbaInjuriesImpactMinutes(String team) {
    return 'Minuten · $team';
  }

  @override
  String nbaInjuriesImpactPoints(String team) {
    return 'Punkte · $team';
  }

  @override
  String get nbaInjuriesImpactTitle =>
      'Geschätzte Modellwirkung durch Ausfälle';

  @override
  String get nbaInjuriesNoReason => 'Kein Grund angegeben';

  @override
  String get nbaInjuriesNotYetSubmitted =>
      'Bericht vom Team noch nicht bei der Liga eingereicht.';

  @override
  String get nbaInjuriesPdfLink => 'Offizieller NBA-Bericht (PDF)';

  @override
  String get nbaInjuriesSub =>
      'Offizieller NBA-Verfügbarkeitsbericht vor dem Spiel.';

  @override
  String get nbaInjuriesTitle => 'Verletzungen und Sperren';

  @override
  String get nbaInjuryStatusAvailable => 'Verfügbar';

  @override
  String get nbaInjuryStatusDoubtful => 'Zweifelhaft';

  @override
  String get nbaInjuryStatusOut => 'Verletzt';

  @override
  String get nbaInjuryStatusProbable => 'Wahrscheinlich';

  @override
  String get nbaInjuryStatusQuestionable => 'Fraglich';

  @override
  String get nbaInjuryStatusSuspended => 'Gesperrt';

  @override
  String nbaLastSeason(String record) {
    return 'Letzte Saison $record';
  }

  @override
  String get nbaLegendOut => 'RAUS (11–15)';

  @override
  String get nbaLegendPlayIn => 'PLAY-IN (7–10)';

  @override
  String get nbaLegendPlayoffs => 'DIREKTE PLAYOFFS (1–6)';

  @override
  String get nbaMarginLoss => 'RÜCKSTAND BEI NIEDERLAGE';

  @override
  String get nbaMarginWin => 'VORTREFFEN BEI SIEG';

  @override
  String get nbaMatchFactors => 'SPIELFAKTOREN';

  @override
  String get nbaMetricAwayHome => 'AUSWÄRTS · HEIM';

  @override
  String get nbaMetricDiff => 'DIFFERENZ';

  @override
  String get nbaMetricLast6 => 'LETZTE 6';

  @override
  String get nbaMetricPointsAgainst => 'PUNKTE KASSIERT';

  @override
  String get nbaMetricPointsFor => 'PUNKTE ERZIELT';

  @override
  String get nbaMetricRecord => 'BILANZ';

  @override
  String get nbaMetricRestDays => 'RUHE (TAGE)';

  @override
  String nbaMinutesMissing(int minutes) {
    return '$minutes Min. Ausfälle';
  }

  @override
  String get nbaNavAvail => 'Verfügbarkeit';

  @override
  String get nbaNavComp => 'Vergleich';

  @override
  String get nbaNavProb => 'Wahrscheinlichkeit';

  @override
  String get nbaNoH2h => 'Keine direkten Duelle in dieser Saison erfasst';

  @override
  String get nbaNoStats => 'NBA-Statistiken nicht verfügbar';

  @override
  String nbaPlayedYesterday(String team) {
    return '$team spielte gestern (Back-to-back)';
  }

  @override
  String nbaPtsAvg(String pf, String pa) {
    return '$pf – $pa pts';
  }

  @override
  String nbaRankOf(int rank, int total) {
    return '$rank. von $total';
  }

  @override
  String nbaRestedDays(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count TAGE RUHE',
      one: '1 TAG RUHE',
    );
    return '$_temp0';
  }

  @override
  String get nbaSealHeading => 'WANN DIE PROGNOSE HINZUGEFÜGT WIRD';

  @override
  String get nbaSealMissedBody =>
      'Dieses Spiel begann ohne versiegelte Prognose. QuantFut berechnet keine Prognosen im Nachhinein und fügt sie nach dem Beginn nicht hinzu.';

  @override
  String get nbaSealMissedTitle => 'Keine vorherige Prognose';

  @override
  String nbaSealPendingBody(String when) {
    return 'Sie wird am $when hinzugefügt, vor dem Anpfiff.';
  }

  @override
  String get nbaSealPendingSoon => 'Sie wird kurz vor dem Anpfiff hinzugefügt.';

  @override
  String get nbaSealPendingTitle => 'Prognose ausstehend';

  @override
  String nbaSeasonKicker(String season) {
    return '// SAISON $season';
  }

  @override
  String nbaStandingsCallout(
    String teamA,
    int diff,
    String teamB,
    String conf,
  ) {
    return '$teamA liegt $diff Plätze vor $teamB im $conf.';
  }

  @override
  String nbaStandingsCalloutTied(String teamA, String teamB, String conf) {
    return '$teamA und $teamB haben Gleichstand im $conf.';
  }

  @override
  String nbaStreakLabel(String text) {
    return 'SERIE: $text';
  }

  @override
  String nbaStreakSummary(String teamA, int countA, String teamB, int countB) {
    return '$teamA hat $countA in Folge · $teamB $countB';
  }

  @override
  String get nbaTotalPtsPerGame => 'GESAMTPUNKTE PRO SPIEL';

  @override
  String get nbaViewAllH2h => 'ALLE IN H2H ANSEHEN';

  @override
  String get nbaWinProbTitle => 'SIEGWAHRSCHEINLICHKEIT';

  @override
  String get nbaWinsLabel => 'SIEGE';

  @override
  String noteExpectedAverage(String value) {
    return 'Erwarteter Durchschnitt: $value';
  }

  @override
  String noteExpectedGoals(String value) {
    return 'Erwartete Tore: $value';
  }

  @override
  String noteXg(String home, String homeValue, String away, String awayValue) {
    return 'xG: $home $homeValue · $away $awayValue';
  }

  @override
  String get notificationIosPending =>
      'iOS-Benachrichtigungen warten auf die Apple-Konfiguration.';

  @override
  String get notificationPermissionDenied =>
      'Aktiviere die Berechtigung in den Geräteeinstellungen.';

  @override
  String get outcomeLoss => 'Verloren';

  @override
  String get outcomePush => 'Erstattet';

  @override
  String get outcomeWin => 'Gewonnen';

  @override
  String parleyChipLine(int count, String min, String max) {
    return 'Bis zu $count Kombiwetten · Quote $min–$max';
  }

  @override
  String get parleyCombOddsLabel => 'Kombi-Quote';

  @override
  String parleyDayCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Kombiwetten',
      one: '$count Kombiwette',
    );
    return '$_temp0';
  }

  @override
  String parleyDaySelections(int count) {
    return 'Kombi des Tages · $count Auswahlen';
  }

  @override
  String parleyDaySettled(int won, int settled) {
    return '$won/$settled gewonnen';
  }

  @override
  String get parleyDisclaimer =>
      'Sie wird nach Wahrscheinlichkeit gewählt, nicht nach Wert, und jeder Tipp verringert die Marge. Eine Kombiwette kann scheitern: Quoten zu multiplizieren vervielfacht auch das Risiko.';

  @override
  String get parleyFewNote =>
      'Mit wenigen Kombiwetten beweist die tatsächliche Quote noch nichts.';

  @override
  String get parleyFreeChip => '1 kostenlos pro Tag';

  @override
  String get parleyFreeNote =>
      'Eine pro Tag kostenlos (die mit der niedrigsten Quote); der Rest ist VIP.';

  @override
  String get parleyHistoryTitle => 'Verlauf der Kombiwette';

  @override
  String get parleyInactiveBody =>
      'Sobald sie aktiviert ist, siehst du hier die Kombiwetten des Tages, versiegelt vor Spielbeginn.';

  @override
  String get parleyInactiveTitle => 'Die Kombiwette ist noch nicht aktiv';

  @override
  String get parleyInfoTitle => 'So wird eine Kombiwette gewählt';

  @override
  String parleyJointProb(String percent, int legs) {
    String _temp0 = intl.Intl.pluralLogic(
      legs,
      locale: localeName,
      other: '$legs Tipps',
      one: '$legs Tipp',
    );
    return '$percent gemeinsame Wahrscheinlichkeit · $_temp0';
  }

  @override
  String get parleyJointProbLabel => 'Gemeinsame Wahrsch.';

  @override
  String get parleyLoadError => 'Die Kombiwette konnte nicht geladen werden.';

  @override
  String get parleyNoHistory =>
      'Noch kein Verlauf. Er erscheint hier, sobald die erste Kombiwette abgerechnet ist.';

  @override
  String get parleyNoneBody =>
      'Das Modell veröffentlicht keine Kombiwette, wenn es keine innerhalb der Regeln findet.';

  @override
  String get parleyNoneTitle => 'Heute gibt es keine Kombiwetten';

  @override
  String get parleyNotCertaintyHint =>
      'Eine Wahrscheinlichkeit ist keine Gewissheit: 60 % verfehlen 4 von 10 Mal.';

  @override
  String parleyOddsBetween(String min, String max) {
    return 'Quote zwischen $min und $max';
  }

  @override
  String get parleyOutcomeLoss => 'Verloren';

  @override
  String get parleyOutcomePending => 'Ausstehend';

  @override
  String get parleyOutcomeVoid => 'Annulliert';

  @override
  String get parleyOutcomeWin => 'Gewonnen';

  @override
  String get parleyPastDays => 'Frühere Tage';

  @override
  String parleyRange(int count, String min, String max) {
    return '1 bis $count Kombiwetten · Quote zwischen $min und $max · die wahrscheinlichste jeder Stufe';
  }

  @override
  String parleyResultScore(Object score) {
    return 'Ergebnis $score';
  }

  @override
  String get parleySealed => 'Vor den Spielen versiegelte Kombiwetten';

  @override
  String parleyStep(Object step) {
    return 'STUFE $step';
  }

  @override
  String parleySummary(Object hits, Object total) {
    return '$hits/$total Kombiwetten gewonnen';
  }

  @override
  String parleySummaryPromised(String value) {
    return ' gegenüber $value % versprochen';
  }

  @override
  String parleySummaryReal(String value) {
    return ' · $value % tatsächlich';
  }

  @override
  String get parleyV2Heading => 'Kombiwette v2 · Fußball, Tennis und NBA';

  @override
  String get parleyV2Reference => 'Nur Referenz';

  @override
  String get parleyV2SameGame => 'Ein Spiel';

  @override
  String pickOddsAtPublish(Object book) {
    return 'Quote bei Veröffentlichung · $book';
  }

  @override
  String pickProbability(String percent) {
    return 'Wahrscheinlichkeit $percent';
  }

  @override
  String get pickSeeAnalysis => 'Spielanalyse ansehen';

  @override
  String get pickSourceNA => 'Quelle nicht verfügbar';

  @override
  String pickUnlockCoins(Object cost) {
    return 'Für $cost Münzen freischalten';
  }

  @override
  String get pickUnlockPrompt => 'Schalte die Prognose und ihre Quote frei.';

  @override
  String get pickUnlockVip => 'VIP-Prognose freischalten';

  @override
  String picksAllHeading(int count) {
    return 'Prognosen · $count';
  }

  @override
  String get picksBestProb => 'Höchste Wahrscheinlichkeit';

  @override
  String picksCoinsShort(Object cost) {
    return '$cost Münzen';
  }

  @override
  String get picksEmpty =>
      'In diesem Bereich sind keine veröffentlichten Prognosen offen.';

  @override
  String picksFreeHeading(int count) {
    return 'Kostenlos · $count';
  }

  @override
  String get picksLockedHide => 'Liste ausblenden';

  @override
  String get picksLockedHint =>
      'Mit VIP siehst du die Prognose, die Wahrscheinlichkeit und die Analyse';

  @override
  String get picksLockedShow => 'Liste anzeigen';

  @override
  String picksLockedTitle(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count weitere Prognosen mit VIP',
      one: '1 weitere Prognose mit VIP',
    );
    return '$_temp0';
  }

  @override
  String picksRangeHint(int min, int max, int free) {
    return '$min–$max % Wahrscheinlichkeit · $free % kostenlos';
  }

  @override
  String get picksSeeAnalysis => 'Analyse ansehen';

  @override
  String get picksTomorrow => 'Morgen';

  @override
  String picksTrainingReasons(String reasons) {
    return 'Modell im Training · $reasons';
  }

  @override
  String picksTrustDetail(int hits, int total) {
    return '$hits von $total Prognosen';
  }

  @override
  String get picksTrustMonthTitle => 'Trefferquote dieses Monats';

  @override
  String picksTrustPromised(String percent) {
    return 'Versprochen: $percent';
  }

  @override
  String get picksTrustTitle => 'Bisherige Trefferquote';

  @override
  String predictionsSealedAt(String when) {
    return 'Versiegelt $when';
  }

  @override
  String get prefsAdsBody =>
      'Teilt verschlüsselte Konto-, Geräte- und Kaufdaten mit Meta, um zu messen, welche Anzeigen wirken. In Kalifornien bedeutet das Deaktivieren „Meine Daten nicht teilen“.';

  @override
  String get prefsAdsTitle => 'Anzeigenmessung (Meta)';

  @override
  String get prefsAnalyticsBody =>
      'Hilft, die App mit Daten zu den genutzten Bildschirmen zu verbessern. Optional.';

  @override
  String get prefsAnalyticsTitle => 'Nutzungsmessung';

  @override
  String get prefsDeleteAccount => 'Löschung meines Kontos beantragen';

  @override
  String get prefsDeleteAccountHint =>
      'Sieh dir die Schritte und den Kontakt von Saptain LTD an.';

  @override
  String get prefsDiagnosticsBody =>
      'Sendet technische Informationen an Firebase und Sentry, um Fehler zu diagnostizieren. Optional.';

  @override
  String get prefsDiagnosticsTitle => 'Fehler- und Leistungsberichte';

  @override
  String get prefsInbox => 'Hinweis-Postfach';

  @override
  String get prefsLanguageNote =>
      'Die Sprache gilt für die gesamte App und wird als Einstellung gespeichert.';

  @override
  String get prefsNote =>
      'Du kannst die Grundfunktionen nutzen, ohne Messung oder Diagnose zu aktivieren. Das Ändern dieser Optionen löscht bereits gesendete Daten nicht automatisch.';

  @override
  String get prefsNotificationsOff =>
      'Verfügbar, sobald die Google-Anmeldung abgeschlossen ist.';

  @override
  String get prefsNotificationsOn =>
      'Du kannst sie jederzeit ausschalten. Hinweise können auf dem Sperrbildschirm erscheinen.';

  @override
  String get prefsNotificationsTitle => 'QuantFut-Benachrichtigungen';

  @override
  String get prefsPrivacyRights => 'Datenschutz und deine Rechte';

  @override
  String get prefsTitle => 'Datenschutz und Einstellungen';

  @override
  String get privacyBullet1 => 'Abonnements mit Google Play oder App Store';

  @override
  String get privacyBullet2 =>
      'Nutzungsmessung, Diagnose und Anzeigen (Meta): aktiviert';

  @override
  String get privacyReadAndAdjust =>
      'Richtlinie lesen · Einstellungen anpassen';

  @override
  String get privacyUpdateBody =>
      'Du kannst jetzt über Google Play oder den App Store abonnieren, und Nutzungsmessung, Diagnose und Meta-Anzeigenmessung sind aktiviert. Du kannst sie in den Einstellungen deaktivieren.';

  @override
  String get privacyUpdateOk => 'Verstanden';

  @override
  String get privacyUpdateRead => 'Richtlinie lesen';

  @override
  String get privacyUpdateTitle => 'Wir haben den Datenschutz aktualisiert';

  @override
  String get probBarAway => 'Gast';

  @override
  String get probBarDraw => 'Unent.';

  @override
  String get probBarHome => 'Heim';

  @override
  String get profileAppVersion => 'App-Version';

  @override
  String get profileBalance => 'Bilanz und Verlauf';

  @override
  String get profileCheckUpdate => 'Nach Updates suchen';

  @override
  String get profileConnected => 'QuantFut · Mit dem Server verbunden';

  @override
  String get profileCreateAccount => 'Konto erstellen';

  @override
  String get profileCreateOne => 'Ein Konto erstellen';

  @override
  String get profileEmail => 'E-Mail';

  @override
  String get profileEmailPending => 'E-Mail noch nicht bestätigt';

  @override
  String get profileEmailVerified => 'E-Mail bestätigt';

  @override
  String get profileForgot => 'Passwort vergessen';

  @override
  String get profileForgotSent =>
      'Falls das Konto existiert, erhältst du die Anweisungen per E-Mail.';

  @override
  String get profileFreePlan => 'Kostenloser Plan';

  @override
  String get profileGeneral => 'Allgemein';

  @override
  String get profileHaveAccount => 'Ich habe bereits ein Konto';

  @override
  String get profileLanguage => 'Sprache';

  @override
  String get profileMeasurement => 'Messung und Fehler';

  @override
  String get profileMySports => 'Meine Sportarten';

  @override
  String get profileMySportsDefault => 'Standard';

  @override
  String profileMySportsDown(String sport) {
    return '$sport nach unten';
  }

  @override
  String get profileMySportsHint =>
      'Ordne mit den Pfeilen · die erste öffnet sich standardmäßig';

  @override
  String get profileMySportsLastVisible =>
      'Lass mindestens eine Sportart sichtbar.';

  @override
  String get profileMySportsSaveError =>
      'Die Änderung konnte nicht gespeichert werden. Versuche es erneut.';

  @override
  String profileMySportsShow(String sport) {
    return '$sport anzeigen';
  }

  @override
  String profileMySportsUp(String sport) {
    return '$sport nach oben';
  }

  @override
  String get profileNotifications => 'Benachrichtigungen';

  @override
  String get profileOddsFormat => 'Quotenformat';

  @override
  String get profileOddsFormatValue =>
      'Dezimal · Zum Veröffentlichungszeitpunkt erfasste Quoten';

  @override
  String get profilePassword => 'Passwort';

  @override
  String get profilePreferences => 'Einstellungen';

  @override
  String get profileRefreshAccess => 'Meinen Zugang aktualisieren';

  @override
  String get profileSeePlans => 'VIP-Pläne ansehen';

  @override
  String get profileSendVerification => 'Bestätigungs-E-Mail senden';

  @override
  String get profileSignIn => 'Anmelden';

  @override
  String get profileSignOut => 'Abmelden';

  @override
  String get profileTitle => 'Profil und Einstellungen';

  @override
  String get profileUpToDate => 'Du hast bereits die neueste Version.';

  @override
  String get profileUpdateCheckFailed =>
      'Updates konnten nicht geprüft werden. Versuche es später erneut.';

  @override
  String profileValidUntil(String date) {
    return 'Gültig bis: $date';
  }

  @override
  String get profileVerificationSent => 'Bestätigungs-E-Mail gesendet.';

  @override
  String get profileVipActive => 'VIP-Zugang aktiv';

  @override
  String get profileYourAccount => 'Dein QuantFut-Konto';

  @override
  String get propStatAssists => 'Assists';

  @override
  String get propStatPoints => 'Punkte';

  @override
  String get propStatRebounds => 'Rebounds';

  @override
  String get propStatThrees => 'Dreier';

  @override
  String get propsEmptyFilter => 'Keine Props in dieser Kategorie verfügbar.';

  @override
  String get propsFilterAssists => 'ASSISTS';

  @override
  String get propsFilterPoints => 'PUNKTE';

  @override
  String get propsFilterRebounds => 'REBOUNDS';

  @override
  String get propsFilterThrees => 'DREIER';

  @override
  String propsLastFive(int count) {
    return '$count der letzten 5';
  }

  @override
  String get pushAskBody =>
      'Der Gratis-Tipp am Morgen, die Kombiwette, die Leiter und die Ergebnisse. Höchstens 7 Mitteilungen am Tag, keine in der Nacht.';

  @override
  String get pushAskDenied =>
      'Dein Telefon blockiert QuantFut-Mitteilungen. Aktiviere sie in den Telefoneinstellungen.';

  @override
  String get pushAskDone =>
      'Mitteilungen aktiv. Auswahl unter Profil › Mitteilungen.';

  @override
  String get pushAskNo => 'Nicht jetzt';

  @override
  String get pushAskTitle => 'Täglich benachrichtigen?';

  @override
  String get pushAskYes => 'Ja, gern';

  @override
  String get pushKindCoins => 'An den Check-in erinnern (Münzen)';

  @override
  String get pushKindFree => 'Gratis-Tipp des Tages';

  @override
  String get pushKindKickoff => 'Ein freigeschaltetes Spiel beginnt';

  @override
  String get pushKindLadder => 'Leiter-Challenge';

  @override
  String get pushKindParley => 'Kombiwette des Tages';

  @override
  String get pushKindResults => 'Ergebnisse des Tages';

  @override
  String get pushKindVip => 'VIP-Prognosen bereit';

  @override
  String get pushKindsTitle => 'Was du erhalten möchtest';

  @override
  String get pushProfileValue => 'Nach Art und Sportart';

  @override
  String get pushQuietNote =>
      'Höchstens 7 Mitteilungen am Tag. Keine zwischen 22:00 und 08:00 Uhr.';

  @override
  String get pushSportsTitle => 'Welche Sportarten';

  @override
  String quoteBookAt(String book, String time) {
    return '$book · $time';
  }

  @override
  String get quoteNone => 'Keine Quote';

  @override
  String get quoteReference =>
      'Referenzquote der beim Versiegeln der Prognose verwendeten Erfassung';

  @override
  String get radarAttack => 'ANGRIFF';

  @override
  String get radarCreation => 'KREATION';

  @override
  String get radarDefense => 'VERTEIDIGUNG';

  @override
  String get radarFinishing => 'ABSCHLUSS';

  @override
  String resultLabel(String score) {
    return 'Ergebnis: $score';
  }

  @override
  String get rewardsAttendanceSub => 'Einmal täglich · Neustart um 00:00 UTC';

  @override
  String get rewardsAttendanceTitle => 'Tägliches Einchecken';

  @override
  String get rewardsAvailable => 'Verfügbar';

  @override
  String get rewardsCheckIn => 'Einchecken';

  @override
  String get rewardsCheckInNote =>
      'Einmal pro UTC-Tag. Wenn du einen Tag auslässt, beginnt die Serie von vorn.';

  @override
  String rewardsChipRate(Object cost) {
    return '$cost Münzen = 1 Prognose';
  }

  @override
  String rewardsChipStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: 'Serie: $days Tage',
      one: 'Serie: 1 Tag',
    );
    return '$_temp0';
  }

  @override
  String rewardsClaimCta(Object coins) {
    return 'Einchecken · +$coins';
  }

  @override
  String rewardsClaimed(Object coins) {
    return '+$coins Münzen';
  }

  @override
  String get rewardsClaimedToday => 'Heute eingelöst';

  @override
  String get rewardsCodeCopied => 'Code kopiert.';

  @override
  String get rewardsCodeRegistered => 'Einladungscode registriert.';

  @override
  String rewardsComingSoon(String names) {
    return 'Demnächst: $names';
  }

  @override
  String get rewardsCopy => 'Kopieren';

  @override
  String rewardsCopyCode(Object code) {
    return 'Meinen Code kopieren · $code';
  }

  @override
  String rewardsDay(int number) {
    return 'Tag $number';
  }

  @override
  String get rewardsDebt => 'Offenes Guthaben wegen stornierter Belohnungen.';

  @override
  String get rewardsEarnTitle => 'Verdiene heute Münzen';

  @override
  String get rewardsEnough => 'Du hast genug Münzen für eine Freischaltung.';

  @override
  String get rewardsGo => 'Los';

  @override
  String rewardsInviteChip(Object coins) {
    return '+$coins für dich';
  }

  @override
  String rewardsInviteCondition(Object min) {
    return 'Nach der E-Mail-Bestätigung und $min Münzen aus bestätigten Angeboten.';
  }

  @override
  String rewardsInviteFriend(Object coins) {
    return 'Dein Freund erhält +$coins, wenn er deinen Code eingibt';
  }

  @override
  String rewardsInviteReward(Object referrer, Object invitee) {
    return 'Du +$referrer · Dein Freund +$invitee Münzen';
  }

  @override
  String get rewardsInviteTitle => 'Lade deine Freunde ein';

  @override
  String get rewardsInviterCode => 'Code der Person, die dich eingeladen hat';

  @override
  String get rewardsLedgerBalance => 'Guthaben';

  @override
  String get rewardsLedgerEarlier => 'Frühere';

  @override
  String get rewardsLedgerEarned => 'Verdient';

  @override
  String get rewardsLedgerEmpty => 'Noch keine Buchungen.';

  @override
  String get rewardsLedgerLess => 'Weniger anzeigen';

  @override
  String get rewardsLedgerMore => 'Mehr anzeigen';

  @override
  String get rewardsLedgerSpent => 'Ausgegeben';

  @override
  String get rewardsLedgerTitle => 'Meine Buchungen';

  @override
  String rewardsMissing(int missing) {
    String _temp0 = intl.Intl.pluralLogic(
      missing,
      locale: localeName,
      other: 'Noch $missing Münzen bis zur nächsten Freischaltung.',
      one: 'Noch $missing Münze bis zur nächsten Freischaltung.',
    );
    return '$_temp0';
  }

  @override
  String get rewardsMissingUnknown =>
      'Noch — Münzen bis zur nächsten Freischaltung.';

  @override
  String get rewardsMyCoins => 'Meine Münzen';

  @override
  String rewardsNextIn(String time) {
    return 'Nächstes Einchecken in $time';
  }

  @override
  String get rewardsOfferAvailable => 'Angebote je nach Land und Gerät';

  @override
  String get rewardsOfferPending => 'Aktivierung ausstehend';

  @override
  String get rewardsOffersConfig =>
      'Dieser Anbieter ist noch nicht bereit. Versuche es später erneut.';

  @override
  String get rewardsOffersCta => 'Angebote ansehen';

  @override
  String get rewardsOffersLead => 'Schließe Angebote ab und erhalte Münzen.';

  @override
  String get rewardsOffersLoadFailed =>
      'Die Angebote konnten nicht geöffnet werden. Prüfe deine Verbindung und versuche es erneut.';

  @override
  String get rewardsOffersTimeout =>
      'Das Laden der Angebote hat zu lange gedauert. Versuche es erneut.';

  @override
  String get rewardsOffersTitle => 'Angebote, um Münzen zu verdienen';

  @override
  String get rewardsOffersUnavailable =>
      'Zurzeit sind keine Angebote verfügbar. Versuche es später erneut.';

  @override
  String get rewardsOperationDone => 'Vorgang bestätigt.';

  @override
  String get rewardsPaste => 'Code einfügen';

  @override
  String get rewardsPasteEmpty =>
      'In der Zwischenablage befindet sich kein Einladungscode.';

  @override
  String rewardsReferralStats(Object registered, Object qualified) {
    return '$registered registriert · $qualified bestätigt';
  }

  @override
  String get rewardsRefreshBalance => 'Guthaben aktualisieren';

  @override
  String get rewardsRegisterCode => 'Code registrieren';

  @override
  String get rewardsShare => 'Meinen Code teilen';

  @override
  String rewardsShareMessage(String code, String link) {
    return 'Nutze meinen Einladungscode $code in QuantFut: Gib ihn in Coins bei „Code der Person, die dich eingeladen hat“ ein. Alles erklärt hier: $link';
  }

  @override
  String get rewardsSignIn => 'Anmelden';

  @override
  String get rewardsSignInHint =>
      'Melde dich im Profil an, um dein Guthaben zu speichern, dich einzuchecken und einen Empfehlungscode zu nutzen.';

  @override
  String rewardsStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days Tage',
      one: '$days Tag',
    );
    return 'Anwesenheitsserie · $_temp0';
  }

  @override
  String get rewardsTermsTitle => 'Regeln und Bedingungen';

  @override
  String rewardsUnlockFor(Object cost) {
    return 'Schalte eine Prognose für $cost Münzen frei';
  }

  @override
  String rewardsUnlocksAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Du hast Münzen für $count Freischaltungen.',
      one: 'Du hast Münzen für 1 Freischaltung.',
    );
    return '$_temp0';
  }

  @override
  String get sealLabel => 'SIEGEL';

  @override
  String get sealPublished => 'VERÖFFENTLICHT';

  @override
  String get sealVerified => 'GEPRÜFT';

  @override
  String get selBttsNo => 'Nicht beide Teams treffen';

  @override
  String get selBttsYes => 'Beide Teams treffen';

  @override
  String selCards(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Über $line Karten',
      'other': 'Unter $line Karten',
    });
    return '$_temp0';
  }

  @override
  String selCorners(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Über $line Ecken',
      'other': 'Unter $line Ecken',
    });
    return '$_temp0';
  }

  @override
  String selCornersTeam(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Über $line Ecken von $team',
      'other': 'Unter $line Ecken von $team',
    });
    return '$_temp0';
  }

  @override
  String selDrawNoBet(String team) {
    return '$team gewinnt (bei Unentschieden Einsatz zurück)';
  }

  @override
  String selEitherNoDraw(String home, String away) {
    return '$home oder $away (kein Unentschieden)';
  }

  @override
  String selGamesHandicap(String team, String line) {
    return '$team $line Spiele';
  }

  @override
  String selGamesOver(String line) {
    return 'Über $line Spiele';
  }

  @override
  String selGamesUnder(String line) {
    return 'Unter $line Spiele';
  }

  @override
  String selGoals(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Über $line Tore',
      'other': 'Unter $line Tore',
    });
    return '$_temp0';
  }

  @override
  String selHandicapLong(String team, String line) {
    return '$team $line (Asiatisches Handicap)';
  }

  @override
  String selHandicapShort(String team, String line) {
    return '$team $line';
  }

  @override
  String selHomeWins(String team) {
    return '$team gewinnt';
  }

  @override
  String get selHtBttsNo => 'Nicht beide Teams treffen in der 1. Halbzeit';

  @override
  String get selHtGoalYes => 'In der 1. Halbzeit fällt ein Tor';

  @override
  String selPlayerOver(String player, String line, String stat) {
    return '$player: über $line $stat';
  }

  @override
  String selPlayerUnder(String player, String line, String stat) {
    return '$player: unter $line $stat';
  }

  @override
  String selPointsOver(String line) {
    return 'Über $line Punkte';
  }

  @override
  String selPointsUnder(String line) {
    return 'Unter $line Punkte';
  }

  @override
  String selSpreadPoints(String team, String line) {
    return '$team $line Punkte';
  }

  @override
  String selTeamGoalsLine(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Über $line Tore von $team',
      'other': 'Unter $line Tore von $team',
    });
    return '$_temp0';
  }

  @override
  String selTeamOrDraw(String team) {
    return '$team oder Unentschieden';
  }

  @override
  String selTeamScores(String team) {
    return '$team trifft';
  }

  @override
  String selWinToNil(String team) {
    return '$team gewinnt ohne Gegentor';
  }

  @override
  String sfCounts(int open, int resolved) {
    return 'Offen $open · Abgeschlossen $resolved';
  }

  @override
  String get sfNbaGameTotal => 'Gesamtpunkte des Spiels';

  @override
  String get sfNbaHandicap => 'Handicap des Spiels';

  @override
  String get sfNbaPlayerAssists => 'Assists des Spielers';

  @override
  String get sfNbaPlayerPoints => 'Punkte des Spielers';

  @override
  String get sfNbaPlayerRebounds => 'Rebounds des Spielers';

  @override
  String get sfNbaPlayerThrees => 'Dreier des Spielers';

  @override
  String get sfNbaTeamPoints => 'Punkte pro Team';

  @override
  String get sfRangeNote =>
      'Prognosen mit einer Wahrscheinlichkeit von 60 % bis 95 %';

  @override
  String get sfTennisGamesHandicap => 'Spiele-Handicap';

  @override
  String get sfTennisGamesTotal => 'Gesamtzahl der Spiele';

  @override
  String get sfTennisSetWinner => 'Satzsieger';

  @override
  String get sfTennisSetsHandicap => 'Satz-Handicap';

  @override
  String get sfTennisSetsTotal => 'Gesamtzahl der Sätze';

  @override
  String get sfTennisTiebreak => 'Tie-Break';

  @override
  String get shellNeedCoinsBody =>
      'Verdiene Münzen mit dem täglichen Einchecken und Angeboten, um diese Prognose freizuschalten.';

  @override
  String get shellNeedCoinsCta => 'Münzen verdienen';

  @override
  String get shellNeedCoinsTitle => 'Dir fehlen Münzen';

  @override
  String get shellNewAlert => 'Neuer QuantFut-Hinweis';

  @override
  String get shellSignInForCoins =>
      'Melde dich im Profil an, um deine Münzen zu nutzen.';

  @override
  String shellUnlockAction(Object cost) {
    return 'Freischalten · $cost';
  }

  @override
  String shellUnlockBody(Object cost) {
    return '$cost Münzen werden von deinem Guthaben abgezogen. Der Zugang gilt für diese Prognose.';
  }

  @override
  String get shellUnlockTitle => 'Prognose freischalten';

  @override
  String get shellView => 'Ansehen';

  @override
  String get splashTagline => 'FUSSBALL · NBA · STATISTIK';

  @override
  String get sportAlertsNone => 'Keine Hinweise für dieses Spiel.';

  @override
  String get sportAvailApplied => 'Verletztenbericht berücksichtigt';

  @override
  String sportAvailListed(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Spieler im Bericht',
      one: '$count Spieler im Bericht',
    );
    return '$_temp0';
  }

  @override
  String sportAvailMissingMinutes(String team, String minutes) {
    return '$team: $minutes Min. Ausfall';
  }

  @override
  String sportAvailNotSubmitted(String team) {
    return '$team hat keinen Bericht eingereicht';
  }

  @override
  String get sportAvailPending => 'Verletztenbericht ausstehend';

  @override
  String get sportBeta => 'Beta';

  @override
  String get sportDetailError =>
      'Die Spieldetails konnten nicht geladen werden.';

  @override
  String get sportFamilyOthers => 'Sonstige';

  @override
  String get sportFeaturedVip => 'Top-Tipp nur für VIP';

  @override
  String get sportFootball => 'Fußball';

  @override
  String sportH2hRecord(String home, String away, int homeWins, int awayWins) {
    return '$home $homeWins – $awayWins $away';
  }

  @override
  String sportHitWindow(int n) {
    return 'Basierend auf den letzten $n ausgewerteten';
  }

  @override
  String get sportMore => 'Mehr';

  @override
  String get sportNba => 'NBA';

  @override
  String get sportNoticeMore => 'Mehr erfahren';

  @override
  String sportPhotoCredit(String name, String author, String license) {
    return 'Foto von $name: $author · $license';
  }

  @override
  String get sportSelectorLabel => 'Sportart';

  @override
  String get sportStatAge => 'Alter';

  @override
  String get sportStatAway => 'Auswärts';

  @override
  String get sportStatBackToBack => 'Spiel an zwei Tagen in Folge';

  @override
  String get sportStatCareer => 'Karriere';

  @override
  String get sportStatFormIndex => 'Formindex';

  @override
  String get sportStatHome => 'Heim';

  @override
  String get sportStatLast6 => 'Letzte 6';

  @override
  String get sportStatPointsAgainst => 'Gegenpunkte';

  @override
  String get sportStatPointsFor => 'Erzielte Punkte';

  @override
  String get sportStatRank => 'Weltrangliste';

  @override
  String get sportStatRest => 'Ruhetage';

  @override
  String get sportStatSeason => 'Saison';

  @override
  String get sportStatStanding => 'Platz';

  @override
  String get sportStatStreak => 'Serie';

  @override
  String get sportStatSurface => 'Auf diesem Belag';

  @override
  String get sportStatsUnavailable =>
      'Für dieses Spiel gibt es noch keine Statistiken.';

  @override
  String get sportSurfaceClay => 'Sand';

  @override
  String get sportSurfaceGrass => 'Rasen';

  @override
  String get sportSurfaceHard => 'Hartplatz';

  @override
  String get sportTennis => 'Tennis';

  @override
  String get sportVipBadge => 'VIP';

  @override
  String get sportVipCall => 'Entdecke die Tarife, um mehr Analysen zu sehen.';

  @override
  String sportVipMarkets(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count weitere Märkte mit VIP',
      one: '1 weiterer Markt mit VIP',
    );
    return '$_temp0';
  }

  @override
  String get startupFailed =>
      'QuantFut konnte nicht gestartet werden. Bitte versuche es erneut.';

  @override
  String get startupLoading => 'QuantFut wird gestartet';

  @override
  String statAveragesNote(Object homeN, Object awayN) {
    return 'Durchschnitte aus $homeN Spielen des Heimteams und $awayN des Gastteams. Die Abdeckung von Schüssen, Ecken und xG kann unvollständig sein.';
  }

  @override
  String get statBestAway => 'Bester Auswärtssieg';

  @override
  String get statBestHome => 'Bester Heimsieg';

  @override
  String get statCleanSheet => 'Zu null';

  @override
  String get statCompareNote =>
      'Die Balken vergleichen die erfassten Werte; sie stellen keine Siegwahrscheinlichkeiten dar. Weniger Gegentore ist besser.';

  @override
  String get statCompareTitle => 'Teamvergleich';

  @override
  String get statDrawStreak => 'Unentschieden-Serie';

  @override
  String get statFormLegend =>
      'S: Sieg · U: Unentschieden · N: Niederlage. Neuestes links.';

  @override
  String get statFormNA => 'Form nicht verfügbar.';

  @override
  String get statFormTitle => 'Form der Teams';

  @override
  String get statGoalsAgainst => 'Gegentore';

  @override
  String get statGoalsAvgNote =>
      'Erzielte Tore pro Spiel; das ist nicht die Torprognose des Modells.';

  @override
  String get statGoalsAvgTitle => 'HISTORISCHER TORDURCHSCHNITT';

  @override
  String get statGoalsFor => 'Erzielte Tore';

  @override
  String statH2hSummary(
    Object n,
    Object home,
    Object homeWins,
    Object away,
    Object awayWins,
    Object draws,
  ) {
    return 'In $n erfassten Duellen: $home gewann $homeWins, $away gewann $awayWins und es gab $draws Unentschieden.';
  }

  @override
  String get statH2hTitle => 'Direktvergleich';

  @override
  String statLastMatches(int count) {
    return 'Letzte $count erfasste Spiele';
  }

  @override
  String get statMinutesNA =>
      'Die Verteilung nach Minuten ist für dieses Spiel nicht verfügbar.';

  @override
  String get statMinutesTitle => 'Tore pro Minute';

  @override
  String get statNeedsAccess =>
      'Die Prognose für dieses Spiel erfordert VIP-Zugang oder eine Freischaltung mit Münzen.';

  @override
  String get statOnTargetShort => 'Aufs Tor';

  @override
  String get statOver25 => 'Über 2,5 Tore';

  @override
  String statPickProbOdds(String percent, String odds) {
    return 'Wahrscheinlichkeit $percent · Quote @ $odds';
  }

  @override
  String statPlayed(Object played) {
    return '$played Spiele';
  }

  @override
  String statPoints(Object points) {
    return '$points Punkte';
  }

  @override
  String get statPoissonNA =>
      'Die Poisson-Verteilung und wahrscheinliche Ergebnisse sind in den Daten dieses Spiels noch nicht verfügbar.';

  @override
  String get statPoissonTitle => 'Poisson-Torverteilung';

  @override
  String statPosition(Object position) {
    return 'Platz $position';
  }

  @override
  String get statProbNA => 'Modellwahrscheinlichkeiten noch nicht verfügbar.';

  @override
  String get statProbTitle => 'SIEGWAHRSCHEINLICHKEIT · 1X2';

  @override
  String get statPublishedPick => 'VERÖFFENTLICHTE PROGNOSE';

  @override
  String get statRadarNeeds =>
      'Der grafische Vergleich benötigt mindestens drei verfügbare Kennzahlen beider Teams.';

  @override
  String get statRadarNote =>
      'Relative Skala pro Achse. Eine größere Fläche bedeutet keine höhere Siegwahrscheinlichkeit.';

  @override
  String get statResDraw => 'U';

  @override
  String get statResLoss => 'N';

  @override
  String get statResWin => 'S';

  @override
  String statResultsAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Ergebnisse verfügbar',
      one: '$count Ergebnis verfügbar',
    );
    return '$_temp0';
  }

  @override
  String get statSeasonTitle => 'Saison und aktuelle Ergebnisse';

  @override
  String get statShots => 'Schüsse';

  @override
  String get statShotsOnTarget => 'Schüsse aufs Tor';

  @override
  String get statStandingNA => 'Tabelle nicht verfügbar.';

  @override
  String get statSummaryTitle => 'Prognose-Zusammenfassung';

  @override
  String get statTeamStatsTitle => 'Teamstatistiken';

  @override
  String get statWinStreak => 'Siegesserie';

  @override
  String get statXgHistoric => 'Historisches xG';

  @override
  String get streamHighProb => 'Hohe Wahrscheinlichkeit';

  @override
  String get streamLadder => 'Treppen-Challenge';

  @override
  String get streamParley => 'Kombiwette';

  @override
  String tenAgeYears(int age, String country) {
    return '$age JAHRE · $country';
  }

  @override
  String get tenFormIndex => 'FORMINDEX';

  @override
  String get tenFormKicker => '// LETZTE MATCHES';

  @override
  String tenGapLeader(String player, int diff, String circuit) {
    return '$player liegt $diff Plätze vorn in der $circuit-Rangliste.';
  }

  @override
  String tenGapTied(String playerA, String playerB, String circuit) {
    return '$playerA und $playerB teilen sich denselben Platz in der $circuit-Rangliste.';
  }

  @override
  String get tenH2hFirstDuel => 'ERSTES DUELL';

  @override
  String tenH2hFirstDuelDesc(String surface) {
    return 'Sie sind noch nie aufeinandergetroffen. Ohne direkten Vergleich stützt sich das Modell auf aktuelle Form und Bilanz auf $surface.';
  }

  @override
  String tenLastMatchesCount(int count) {
    return 'LETZTE $count';
  }

  @override
  String tenModelGamesExpectedApprox(String line) {
    return '≈ $line';
  }

  @override
  String tenModelGamesExpectedCaption(
    String line1,
    int p1,
    String line2,
    int p2,
    String expected,
  ) {
    return 'Bei $line1 Spielen gibt das Modell $p1 %; bei $line2, $p2 %: erwartet ein Match um die $expected Spiele.';
  }

  @override
  String get tenModelGamesExpectedLabel => 'ERWARTETE SPIELE';

  @override
  String tenModelGamesExpectedSimple(String expected) {
    return 'Das Modell erwartet ein Spiel von etwa $expected Spielen.';
  }

  @override
  String tenModelHandicap(String player) {
    return 'SPIELE-HANDICAP · $player';
  }

  @override
  String tenModelIn2Sets(int pct) {
    return '$pct% in 2 Sätzen';
  }

  @override
  String tenModelIn3Sets(int pct) {
    return '$pct% in 3 Sätzen';
  }

  @override
  String get tenModelKicker => '// WAS DAS MODELL ERWARTET';

  @override
  String get tenModelMatchDuration => 'MATCHDAUER';

  @override
  String get tenModelSet1 => 'SATZ 1';

  @override
  String get tenModelSet2 => 'SATZ 2';

  @override
  String get tenModelSet3 => 'SATZ 3';

  @override
  String get tenModelSet3Footnote =>
      'Der 3. Satz wird nur bei Gleichstand von 1:1 gespielt.';

  @override
  String get tenModelSets => 'SÄTZE';

  @override
  String get tenModelTiebreak => 'TIE-BREAK FINDET STATT';

  @override
  String get tenModelTitle => 'MODELL';

  @override
  String get tenModelTotalGames => 'GESAMTE SPIELE · ÜBER-WAHRSCHEINLICHKEIT';

  @override
  String tenModelWinsEachSet(String player) {
    return '$player GEWINNT JEDEN SATZ';
  }

  @override
  String get tenNavModel => 'Modell';

  @override
  String get tenNavProb => 'Wahrscheinlichkeit';

  @override
  String get tenNavSurface => 'Belag';

  @override
  String get tenNoStats => 'Tennisstatistiken nicht verfügbar';

  @override
  String tenRankNumber(int rank) {
    return 'Nr. $rank';
  }

  @override
  String tenRankPts(String rank, String pts) {
    return '$rank · $pts Pkt.';
  }

  @override
  String get tenRoundFinal => 'Finale';

  @override
  String get tenRoundQ16 => 'Sechzehntelfinale';

  @override
  String get tenRoundQualFinal => 'Qualifikationsfinale';

  @override
  String get tenRoundQuarterfinals => 'Viertelfinale';

  @override
  String get tenRoundR128 => 'Runde der letzten 128';

  @override
  String get tenRoundR16 => 'Achtelfinale';

  @override
  String get tenRoundR32 => 'Runde der letzten 32';

  @override
  String get tenRoundR64 => 'Runde der letzten 64';

  @override
  String get tenRoundSemifinals => 'Halbfinale';

  @override
  String tenSurfaceCareer(String surface) {
    return '$surface · KARRIERE';
  }

  @override
  String get tenSurfaceClay => 'SANDPLATZ';

  @override
  String get tenSurfaceGrass => 'RASEN';

  @override
  String get tenSurfaceHard => 'HARTPLATZ';

  @override
  String get tenSurfaceKicker => '// LEISTUNG NACH BELAG';

  @override
  String tenSurfaceSeason(String surface) {
    return '$surface · DIESE SAISON';
  }

  @override
  String get tenSurfaceTitle => 'BELAG';

  @override
  String get tenSurfaceToday => 'HEUTE';

  @override
  String tenThreeSets(int pct) {
    return '$pct% über 3 Sätze';
  }

  @override
  String tenTiebreakPct(int pct) {
    return '$pct% mit Tie-Break';
  }

  @override
  String get tenWinProbTitle => 'GEWINNWAHRSCHEINLICHKEIT';

  @override
  String get tileAllSurfaces => 'alle Beläge';

  @override
  String get tileAttackDefense => 'Angriff gegen gegnerische Abwehr';

  @override
  String get tileAttackDefenseCaption =>
      'Punkte des Teams und Gegenpunkte des Gegners';

  @override
  String get tileBreak => 'Breaks erzielt';

  @override
  String get tileBtts => 'Beide treffen';

  @override
  String get tileBttsCaption => 'Spiele mit Toren beider Teams: Heim · Gast';

  @override
  String get tileConcedes => 'Gegentore des Gegners';

  @override
  String get tileDraws => 'Unentschieden';

  @override
  String tileDrawsCaption(String league) {
    return 'Heim und auswärts · Liga $league %';
  }

  @override
  String tileFairOdds(String value) {
    return 'Faire Quote $value';
  }

  @override
  String get tileFavorite => '1X2-Favorit';

  @override
  String tileFavoriteLead(String team, int pts) {
    return '$team · +$pts Pkt.';
  }

  @override
  String get tileFavoriteNA => 'Wahrscheinlichkeiten nicht verfügbar';

  @override
  String get tileFormCaption => 'Punkte: Heim · Gast';

  @override
  String tileFormLabel(int n) {
    return 'Form (letzte $n)';
  }

  @override
  String get tileGoalsMatch => 'Tore pro Spiel';

  @override
  String get tileGoalsMatchCaption => 'Gesamt in ihren Spielen: Heim · Gast';

  @override
  String get tileGoalsNA => 'Unzureichender Verlauf';

  @override
  String get tileGoalsTrend => 'Tor-Trend';

  @override
  String get tileH2h => 'Direktvergleich';

  @override
  String get tileH2hTotal => 'Durchschnitt im Direktvergleich';

  @override
  String get tileHold => 'Aufschlagspiele gewonnen';

  @override
  String get tileHomeAway => 'Siege Heim / Auswärts';

  @override
  String tileMatchesCount(int n) {
    return '$n Spiele';
  }

  @override
  String get tileOut => 'Bestätigte Ausfälle';

  @override
  String get tileOutCaption => 'Ausgefallene Spieler: Heim · Gast';

  @override
  String get tileOver25Model => 'Über 2,5 laut Modell';

  @override
  String get tileOver25Recent => 'Über 2,5 in ihren letzten Spielen';

  @override
  String get tilePace => 'Prognostiziertes Tempo';

  @override
  String get tilePaceCaption => 'Erwartete Ballbesitze im Spiel';

  @override
  String get tilePerMatch => 'Pro Spiel';

  @override
  String get tilePointDiff => 'Punktedifferenz pro Spiel';

  @override
  String get tilePointDiffCaption =>
      'Erzielte minus kassierte Punkte: Heim · Gast';

  @override
  String get tilePointsFor => 'Punkte pro Spiel';

  @override
  String get tilePointsForCaption => 'Erzielt in dieser Saison: Heim · Gast';

  @override
  String get tileProbability => 'Wahrscheinlichkeit';

  @override
  String get tileProjMargin => 'Prognostizierte Differenz';

  @override
  String get tileProjTeamPoints => 'Prognostizierte Punkte';

  @override
  String get tileProjTotal => 'Prognostizierte Summe';

  @override
  String get tileRank => 'Weltrangliste';

  @override
  String get tileRecordCaption => 'Bilanz: Heim · Gast';

  @override
  String get tileRest => 'Ruhetage';

  @override
  String get tileRestCaption => 'Ruhetage: Heim · Gast';

  @override
  String get tileScores => 'Spiele mit Tor';

  @override
  String get tileScoresCaption => 'Des Teams, in den letzten Spielen';

  @override
  String get tileSplitCaption => 'Heimteam zu Hause · Gast auswärts';

  @override
  String get tileSurfaceWins => 'Siege auf diesem Belag';

  @override
  String get tileThreeSets => 'Drei-Satz-Spiele';

  @override
  String get tileTrendCaption => 'Spiele mit über 2,5 Toren: Heim · Gast';

  @override
  String get tileXg => 'Prognostiziertes xG';

  @override
  String tileXgCaption(String home, String away) {
    return '$home Heim · $away Gast';
  }

  @override
  String get tileXgNA => 'Verfügbar bei Tormärkten';

  @override
  String get tileXgd => 'xG-Differenz';

  @override
  String get tileXgdCaption => 'Pro Spiel: Heim · Gast';

  @override
  String get titleAsianHandicap => 'Asiatisches Handicap';

  @override
  String get titleDrawNoBet => 'Wette ohne Unentschieden';

  @override
  String titleTeamGoals(String team) {
    return 'Tore von $team';
  }

  @override
  String get titleTotalCards => 'Karten insgesamt';

  @override
  String get titleTotalCorners => 'Ecken insgesamt';

  @override
  String get titleTotalGoals => 'Tore insgesamt';

  @override
  String get titleWinner => 'Spielsieger';

  @override
  String get tooltipVip => 'VIP';

  @override
  String get tourBack => 'Zurück';

  @override
  String get tourClose => 'Rundgang schließen';

  @override
  String get tourCoinsBody =>
      'Du verdienst Münzen mit dem täglichen Check-in, Angeboten und Einladungen und tauschst sie gegen gesperrte Prognosen.';

  @override
  String get tourCoinsLead => 'Zum Freischalten gesperrter Prognosen';

  @override
  String get tourCoinsTitle => 'Deine Münzen';

  @override
  String get tourFinish => 'Fertig';

  @override
  String get tourMarketsBody =>
      'Öffne ein Spiel, um die Wahrscheinlichkeit jedes Markts zu sehen, neben der Referenzquote, wenn es eine gibt.';

  @override
  String get tourMarketsLead => 'Spiel für Spiel';

  @override
  String get tourMarketsTitle => 'Alle Märkte';

  @override
  String get tourMenu => 'App-Rundgang';

  @override
  String get tourMenuBody =>
      'Hier findest du die Prognose-Leitfaden, Meine Sportarten und diesen Rundgang, falls du ihn wiederholen möchtest.';

  @override
  String get tourMenuLead => 'Anleitung und Hilfe';

  @override
  String get tourMenuSub => 'Noch einmal sehen, wo alles ist';

  @override
  String get tourMenuTitle => 'Menü';

  @override
  String get tourNext => 'Weiter';

  @override
  String get tourPicksBody =>
      'Jede Prognose zeigt die Wahrscheinlichkeit des Modells: 80 % sollten etwa 8 von 10 Mal eintreffen, nicht immer. Sie wird vor dem Spiel versiegelt.';

  @override
  String get tourPicksLead => 'Hohe Wahrscheinlichkeit, Kombi und Leiter';

  @override
  String get tourPicksTitle => 'Prognosen des Tages';

  @override
  String get tourProfileBody =>
      'Melde dich an oder erstelle dein Konto und ändere Sprache, Benachrichtigungen und Meine Sportarten.';

  @override
  String get tourProfileLead => 'Konto und Einstellungen';

  @override
  String get tourProfileTitle => 'Dein Profil';

  @override
  String get tourSkip => 'Überspringen';

  @override
  String get tourSportBody =>
      'Tippe auf eine Sportart und die ganze App wechselt dorthin. Im Profil unter Meine Sportarten legst du fest, welche du siehst und in welcher Reihenfolge.';

  @override
  String get tourSportLead => 'Fußball, NBA und Tennis';

  @override
  String get tourSportTag => 'Sportarten';

  @override
  String get tourSportTitle => 'Wähle die Sportart';

  @override
  String get tourStart => 'Los geht\'s';

  @override
  String tourStepOf(int current, int total) {
    return 'Schritt $current von $total';
  }

  @override
  String get tourVipBody =>
      'Mit VIP siehst du alle Prognosen und Märkte ohne Sperre.';

  @override
  String get tourVipLead => 'Alles freigeschaltet';

  @override
  String get tourVipTitle => 'VIP-Zugang';

  @override
  String get tourWelcomeBody =>
      'Wir zeigen dir, wo alles ist und wie man eine Prognose liest. Du kannst diesen Rundgang jederzeit über das Menü wiederholen.';

  @override
  String get tourWelcomeLead => 'Die App in einer Minute';

  @override
  String get tourWelcomeTag => 'Willkommen';

  @override
  String get tourWelcomeTitle => 'Willkommen bei QuantFut';

  @override
  String unlockActionCost(int cost) {
    return 'FREISCHALTEN · $cost MÜNZEN';
  }

  @override
  String get unlockBalanceHeader => 'DEIN GUTHABEN';

  @override
  String get unlockBullet1 =>
      'Die Prognose, ihre Wahrscheinlichkeit und die Quote';

  @override
  String get unlockBullet2 => 'Analyse, Head-to-Head und Spiel-Warnungen';

  @override
  String get unlockBullet3 => 'Bleibt für dieses Spiel freigeschaltet';

  @override
  String get unlockCoinsUnit => 'MÜNZEN';

  @override
  String get unlockCostHeader => 'KOSTEN';

  @override
  String unlockEarnAction(int count) {
    return '$count MÜNZEN VERDIENEN';
  }

  @override
  String get unlockFooterTerms =>
      'Münzen werden in der App verdient. Es wird kein Geld berechnet.';

  @override
  String get unlockMissingSub =>
      'Verdiene Münzen in wenigen Minuten oder werde VIP';

  @override
  String unlockMissingTitle(int count) {
    return 'DIR FEHLEN $count MÜNZEN';
  }

  @override
  String unlockNeedHave(int need, int have) {
    return 'Benötigt $need · du hast $have';
  }

  @override
  String unlockRemainingCoins(int count) {
    return 'Dir bleiben $count Münzen übrig';
  }

  @override
  String get unlockSheetSub => 'Öffnet sich sofort';

  @override
  String get unlockSheetTitle => 'PROGNOSE FREISCHALTEN';

  @override
  String get unlockShortcutAttendance => 'CHECK-IN';

  @override
  String get unlockShortcutOffers => 'ANGEBOTE';

  @override
  String get unlockShortcutVideo => 'VIDEO ANSEHEN';

  @override
  String get unlockVipSubNoPrice => 'Ohne Münzen auszugeben';

  @override
  String unlockVipSubPrice(String price) {
    return 'Ohne Münzen auszugeben · ab $price pro Monat';
  }

  @override
  String get unlockVipTitle => 'Oder schalte alles frei mit VIP';

  @override
  String get updateLater => 'Später';

  @override
  String get updateNow => 'Jetzt aktualisieren';

  @override
  String get updateOptional => 'Eine neue Version von QuantFut ist verfügbar.';

  @override
  String get updateRequired => 'Aktualisiere QuantFut, um fortzufahren.';

  @override
  String get updateRequiredTitle => 'Aktualisieren, um fortzufahren';

  @override
  String get updateStoreError =>
      'Der Store konnte nicht geöffnet werden. Versuche es erneut.';

  @override
  String get updateTitle => 'Update verfügbar';

  @override
  String get updateVersion => 'VERSION';

  @override
  String get vip7Days => '7 TAGE';

  @override
  String get vipAccessButton => 'VIP-Zugang';

  @override
  String get vipActivate => 'VIP-Zugang aktivieren';

  @override
  String get vipActive => 'Dein VIP-Zugang ist aktiv.';

  @override
  String get vipBadge => '✦  VIP-ZUGANG';

  @override
  String get vipBenefit1Body => 'Jede Prognose wird vor dem Spiel versiegelt';

  @override
  String get vipBenefit1Title => 'Überprüfbarer Verlauf';

  @override
  String vipBenefit2Body(int min, int max) {
    return 'Alle Prognosen von $min bis $max %, ohne Gratiskontingent';
  }

  @override
  String get vipBenefit2Title => 'Hohe Wahrscheinlichkeit komplett';

  @override
  String get vipBenefit3Body => 'Alle offenen Stufen, nicht nur eine';

  @override
  String get vipBenefit3Title => 'Treppen-Challenge komplett';

  @override
  String get vipBenefit4Body =>
      'Veröffentlichte Quote, Wahrscheinlichkeit und xG jeder Prognose';

  @override
  String get vipBenefit4Title => 'Quoten und Spielanalyse';

  @override
  String get vipBenefitAlertsSub =>
      'Ausfälle und fragliche Spieler vor dem Spiel';

  @override
  String get vipBenefitAlertsTitle => 'Analyse, H2H und Benachrichtigungen';

  @override
  String get vipBenefitAllPicksSub =>
      'Ohne Münzen auszugeben, in allen drei Sportarten';

  @override
  String get vipBenefitAllPicksTitle => 'Alle Tipps des Tages';

  @override
  String get vipBenefitCombosSub => 'Mit Verbundwahrscheinlichkeit und Quote';

  @override
  String get vipBenefitCombosTitle => 'Vollständige Ladder und Kombi';

  @override
  String get vipBenefitPropsSub => 'Wahrscheinlichkeit, Quote und Buchmacher';

  @override
  String get vipBenefitPropsTitle => 'NBA-Spieler-Props';

  @override
  String get vipBenefitSportsBody =>
      'Dieselben Siegel und derselbe Verlauf, ohne Abonnement';

  @override
  String get vipBenefitSportsTitle => 'NBA und Tennis für alle offen';

  @override
  String get vipBestPrice => '★ BESTER PREIS';

  @override
  String get vipCancelAnytime => 'Jederzeit kündbar';

  @override
  String get vipCheckAccess => 'Meinen Zugang prüfen';

  @override
  String get vipCheckSignIn =>
      'Melde dich im Profil an, um deinen Zugang zu prüfen.';

  @override
  String get vipChoosePlan => 'WÄHLE DEINEN PLAN';

  @override
  String get vipCompareFreeHeader => 'KOSTENLOS';

  @override
  String get vipCompareHide => 'VERGLEICH AUSBLENDEN';

  @override
  String get vipCompareRow1Free => '10 % des Tages';

  @override
  String get vipCompareRow1Label => 'Tipps mit hoher Wahrscheinlichkeit';

  @override
  String get vipCompareRow1Vip => 'Alle';

  @override
  String get vipCompareRow2Free => 'Teilweise';

  @override
  String get vipCompareRow2Label => 'Ladder und Kombi';

  @override
  String get vipCompareRow2Vip => 'Vollständig';

  @override
  String get vipCompareRow3Label => 'NBA-Spieler-Props';

  @override
  String get vipCompareRow4Label => 'Analyse, H2H und Benachrichtigungen';

  @override
  String get vipCompareRow5Label => 'Treffer-Historie';

  @override
  String get vipCompareRow6Free => '40 pro Tipp';

  @override
  String get vipCompareRow6Label => 'Freischalten mit Münzen';

  @override
  String get vipCompareRow6Vip => 'Nicht nötig';

  @override
  String get vipCompareToggle => 'KOSTENLOS VS VIP ANSEHEN';

  @override
  String get vipCompareVipHeader => 'VIP';

  @override
  String vipDays(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days Tage',
      one: '$days Tag',
    );
    return '$_temp0';
  }

  @override
  String get vipDisclaimer =>
      'Vorhersagen sind Wahrscheinlichkeiten eines statistischen Modells: jedes Spiel kann anders ausgehen. Eine Wahrscheinlichkeit ist keine Gewissheit.';

  @override
  String vipEquivMonth(String price) {
    return 'Entspricht $price pro Monat';
  }

  @override
  String vipEquivMonthDay(String month, String day) {
    return '$month pro Monat · $day pro Tag';
  }

  @override
  String get vipFaq1A =>
      'Über Google Play › Zahlungen & Abos (oder Einstellungen › Apple-ID auf iOS). VIP bleibt bis zum Ende des bezahlten Zeitraums aktiv.';

  @override
  String get vipFaq1Q => 'Wie kündige ich?';

  @override
  String get vipFaq2A =>
      'Nein. Es sind Wahrscheinlichkeiten eines statistischen Modells; jedes Spiel kann anders ausgehen. Deshalb ist die Historie öffentlich.';

  @override
  String get vipFaq2Q => 'Treffen die Vorhersagen immer zu?';

  @override
  String get vipFaq3A =>
      'Sie zeigen die vom Buchmacher veröffentlichte Quote als Referenz. In der App wird weder gewettet noch Geld bewegt.';

  @override
  String get vipFaq3Q => 'Zeigt ihr Quoten oder echtes Geld?';

  @override
  String get vipFaq4A =>
      'Melde dich mit demselben Konto an und tippe auf «Käufe wiederherstellen».';

  @override
  String get vipFaq4Q => 'Wie nutze ich VIP auf einem anderen Gerät?';

  @override
  String get vipFaq5A =>
      'Die von deinem Google Play- oder App Store-Konto unterstützten: Karte, Guthaben oder Mobilfunkanbieter.';

  @override
  String get vipFaq5Q => 'Welche Zahlungsmethoden kann ich verwenden?';

  @override
  String get vipFaqTitle => 'HÄUFIG GESTELLTE FRAGEN';

  @override
  String get vipFreeAccess => 'Dein Konto hat kostenlosen Zugang.';

  @override
  String get vipGranted => 'Fertig! Dein VIP-Zugang ist aktiv.';

  @override
  String get vipHeaderTitle => 'VIP-ZUGANG';

  @override
  String get vipHeroHighlight => 'FREIGESCHALTET.';

  @override
  String vipHeroSub(int count) {
    return '$count Tipps für Fußball, NBA und Tennis, jeweils vor dem Spiel versiegelt.';
  }

  @override
  String get vipHeroSubGeneric =>
      'Tipps für Fußball, NBA und Tennis, jeweils vor dem Spiel versiegelt.';

  @override
  String get vipHeroTitle => 'ALLE HEUTIGEN TIPPS, ';

  @override
  String get vipHistoryNote =>
      'Öffentlicher, versiegelter Verlauf; die Stichproben pro Markt sind klein und eine Prognose kann scheitern.';

  @override
  String get vipIntro =>
      'Schaltet die Prognosen für Hohe Wahrscheinlichkeit und die Treppen-Challenge im Fußball frei, solange dein Abonnement gültig ist. NBA und Tennis sind für alle offen.';

  @override
  String get vipLinked => '🔒  Dein VIP-Zugang ist mit deinem Konto verknüpft';

  @override
  String vipLostCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Fehlschläge',
      one: '1 Fehlschlag',
    );
    return '$_temp0';
  }

  @override
  String get vipManage =>
      'Du hast bereits Plus. Ändere oder kündige deinen Plan im Store.';

  @override
  String vipMonthly(String amount) {
    return '≈ $amount/Monat';
  }

  @override
  String vipMonths(int months) {
    String _temp0 = intl.Intl.pluralLogic(
      months,
      locale: localeName,
      other: '$months Monate',
      one: '$months Monat',
    );
    return '$_temp0';
  }

  @override
  String get vipNoExpiry => 'Ohne Ablaufdatum';

  @override
  String get vipPaymentRequired =>
      'Für den Abschluss ist ein eingerichteter Zahlungskanal erforderlich.';

  @override
  String get vipPending =>
      'Zahlung ausstehend. Du erhältst Zugang, sobald der Store sie bestätigt.';

  @override
  String get vipPerMonth => 'pro Monat';

  @override
  String vipPerMonths(int count) {
    return 'alle $count Monate';
  }

  @override
  String get vipPerYear => 'pro Jahr';

  @override
  String get vipPickLabel => 'VIP-Prognose';

  @override
  String get vipPlansSoon =>
      'Die Pläne werden angezeigt, sobald sie verfügbar sind.';

  @override
  String get vipPricesNote => 'Preise aus dem Serverkatalog.';

  @override
  String get vipPrivacyPolicy => 'Datenschutzerklärung';

  @override
  String get vipPurchasesPending =>
      'Käufe in Vorbereitung: Über die App wird noch nichts abgerechnet.';

  @override
  String vipRenewalPhrase(String price, String period, String store) {
    return 'Verlängert sich für $price $period. Jederzeit kündbar in $store › Abos.';
  }

  @override
  String get vipRestore => 'Käufe wiederherstellen';

  @override
  String vipSavingsBadge(int pct) {
    return 'SPARE $pct%';
  }

  @override
  String get vipSealAppStore => 'ZAHLUNG ÜBER DEN APP STORE';

  @override
  String get vipSealCancel => 'JEDERZEIT KÜNDBAR';

  @override
  String get vipSealGooglePlay => 'ZAHLUNG ÜBER GOOGLE PLAY';

  @override
  String get vipSealSealed => 'VOR DEM SPIEL VERSIEGELT';

  @override
  String get vipSportsNote =>
      'Jede Prognose wird vor dem Spiel versiegelt. „—“: noch keine Ergebnisse zur Berechnung.';

  @override
  String get vipSportsTitle => 'Erfasste Trefferquote je Sportart';

  @override
  String vipStartCta(String plan, String price) {
    return 'VIP STARTEN $plan · $price';
  }

  @override
  String get vipStoreAppStore => 'App Store';

  @override
  String get vipStoreFailed =>
      'Der Kauf konnte nicht bestätigt werden. Wir versuchen es beim nächsten Öffnen der App erneut.';

  @override
  String get vipStoreGooglePlay => 'Google Play';

  @override
  String get vipStoreTerms =>
      'Verlängert sich automatisch zum gleichen Preis, bis du im Store kündigst.';

  @override
  String get vipStoreUnavailable =>
      'Der Store ist auf diesem Gerät nicht verfügbar.';

  @override
  String get vipSubscribe => 'Abonnieren';

  @override
  String get vipVerifying => 'Kauf wird beim Store überprüft…';

  @override
  String get vipWhatYouUnlock => 'WAS DU FREISCHALTEST';

  @override
  String vipWonCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count Treffer',
      one: '1 Treffer',
    );
    return '$_temp0';
  }

  @override
  String get vipYesterday => 'GESTERN';

  @override
  String get welcome1Body =>
      'Entdecke die statistische Seite des Sports: Spiele, Analysen und Prognosen des Projekts, das du schon aus dem Web kennst.';

  @override
  String get welcome1Title => 'Fußball, NBA und Tennis,\nmit anderem Blick';

  @override
  String get welcome2Body =>
      'Aktuelle Form, direkte Duelle und Statistiken helfen zu verstehen, was passieren kann. Beginne mit den Daten.';

  @override
  String get welcome2Title => 'Jedes Spiel,\nmit mehr Kontext';

  @override
  String get welcome3Body =>
      'Tore, Ecken und Handicap im Fußball, Spieler-Props in der NBA und Spiele im Tennis. Erfahre, was jede Analyse misst, bevor du eine Auswahl interpretierst.';

  @override
  String get welcome3Title => 'Mehr Märkte.\nMehr Informationen.';

  @override
  String get welcome4Body =>
      'Eine Prognose versteht man auch nach dem Spiel. Der Verlauf erlaubt es, Schätzungen mit Ergebnissen zu vergleichen.';

  @override
  String get welcome4Title => 'Die Ergebnisse,\nauf einen Blick';

  @override
  String get welcome5Body =>
      'Eine Wahrscheinlichkeit ist keine Gewissheit. Erkunde die Inhalte, prüfe den Kontext und bilde dir dein eigenes Urteil.';

  @override
  String get welcome5Title => 'Alles beginnt\nmit Information';

  @override
  String welcomeGoTo(int number) {
    return 'Zum Willkommensbildschirm $number';
  }

  @override
  String get welcomeHistoryMatch1 => 'Mallorca – Córdoba · Über 1,5';

  @override
  String get welcomeHistoryMatch2 => 'Fritz – Musetti · Sieg Fritz';

  @override
  String get welcomeHistoryMatch3 => 'Heat – Lakers · Über 220,5';

  @override
  String get welcomeMarket1 => 'ECKBÄLLE';

  @override
  String get welcomeMarket2 => 'ASIATISCHES HANDICAP';

  @override
  String get welcomeMarket3 => 'DOPPELTE CHANCE';

  @override
  String get welcomeMarket4 => 'NBA SPIELER-PROPS';

  @override
  String get welcomeMarket5 => 'GESAMTSPIELE · TENNIS';

  @override
  String get welcomeMarket6 => 'BEIDE TEAMS TREFFEN';

  @override
  String get welcomeNext => 'Weiter';

  @override
  String welcomeScreenOf(int page, int total) {
    return 'Bildschirm $page von $total';
  }

  @override
  String get welcomeSkip => 'Überspringen';

  @override
  String get welcomeStart => 'Los geht\'s';
}
