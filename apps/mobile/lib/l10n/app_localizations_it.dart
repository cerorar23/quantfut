// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Italian (`it`).
class AppLocalizationsIt extends AppLocalizations {
  AppLocalizationsIt([String locale = 'it']) : super(locale);

  @override
  String get accessBody1 =>
      'Un modello statistico calcola le probabilità. Una probabilità non è una certezza.';

  @override
  String get accessBody2 =>
      'Ogni giorno, i più probabili, con il loro tasso di successo storico reale.';

  @override
  String get accessBody3 =>
      'Segui l\'avanzamento di ogni sfida e quanto manca per completarla.';

  @override
  String get accessBody4 =>
      'Con la sua quota e la probabilità congiunta, per sapere cosa rischi.';

  @override
  String get accessBody5 =>
      'Segna la presenza, completa le offerte e invita gli amici per sbloccare i pronostici.';

  @override
  String get accessCardBody =>
      'Conserva i tuoi progressi e le tue monete su tutti i dispositivi.';

  @override
  String get accessCardTitle => 'Accedi per continuare';

  @override
  String get accessConsent =>
      'Ho almeno 18 anni e accetto i termini e l\'informativa sulla privacy.';

  @override
  String get accessConsentRequired =>
      'Seleziona la casella per continuare con Google.';

  @override
  String accessConsentRich(String terms, String privacy) {
    return 'Ho almeno 18 anni e accetto: $terms e $privacy.';
  }

  @override
  String get accessContinueWithGoogle => 'Continua con Google';

  @override
  String get accessDisclaimer =>
      'Solo a scopo informativo e di intrattenimento. I pronostici non garantiscono risultati.';

  @override
  String get accessDocumentOpenError => 'Impossibile aprire il documento.';

  @override
  String get accessForgotLink => 'Recupera la password precedente';

  @override
  String get accessForgotSent =>
      'Se l\'account esiste, riceverai le istruzioni via e-mail.';

  @override
  String get accessFreeToStart => 'GRATIS PER INIZIARE';

  @override
  String get accessGenericError =>
      'Impossibile completare l\'accesso. Riprova.';

  @override
  String get accessGoogleError => 'Impossibile accedere con Google. Riprova.';

  @override
  String get accessKicker1 => 'PROBABILITÀ REALI';

  @override
  String get accessKicker2 => 'ALTA PROBABILITÀ';

  @override
  String get accessKicker3 => 'SFIDA SCALA';

  @override
  String get accessKicker4 => 'MULTIPLA';

  @override
  String get accessKicker5 => 'MONETE';

  @override
  String get accessLinkButton => 'Collega il mio account';

  @override
  String get accessLinkEmail => 'E-mail del tuo account precedente';

  @override
  String get accessLinkIntro =>
      'Collega il tuo account precedente per conservare saldo e accesso.';

  @override
  String get accessLinkPassword => 'Password precedente';

  @override
  String get accessNoCard => 'SENZA CARTA';

  @override
  String get accessOtherAccount => 'Usa un altro account';

  @override
  String get accessPreparingDocs => 'Stiamo preparando i documenti di accesso.';

  @override
  String get accessPrivacy => 'Informativa sulla privacy';

  @override
  String get accessRetry => 'Riprova l\'accesso';

  @override
  String get accessTagline =>
      'Partite, analisi e storico. Una probabilità non è una certezza.';

  @override
  String get accessTerms => 'Termini di utilizzo';

  @override
  String get accessTitle1 => 'Capisci ogni partita con i dati.';

  @override
  String get accessTitle2 => 'Pronostici con il tasso di successo in vista.';

  @override
  String get accessTitle3 => 'Sali gradino dopo gradino.';

  @override
  String get accessTitle4 => 'Un biglietto sigillato prima delle partite.';

  @override
  String get accessTitle5 => 'Guadagna monete e sblocca.';

  @override
  String get adsCardTitle => 'Video con ricompensa';

  @override
  String get adsFootnote =>
      'Le monete vengono accreditate alla fine del video. Se lo chiudi prima, non ricevi monete.';

  @override
  String get adsLimitReached =>
      'Limite di oggi raggiunto. Torna dopo le 00:00 UTC.';

  @override
  String get adsLoading => 'Caricamento del video…';

  @override
  String get adsPending => 'Le tue monete arriveranno tra poco.';

  @override
  String adsProgress(int used, int cap) {
    return 'Oggi: $used su $cap';
  }

  @override
  String get adsUnavailable =>
      'Nessun video disponibile al momento. Riprova più tardi.';

  @override
  String get adsVerifying => 'Verifica della tua ricompensa…';

  @override
  String adsWaitFor(String time) {
    return 'Prossimo video tra $time';
  }

  @override
  String adsWatchCta(int coins) {
    return 'Guarda il video · +$coins monete';
  }

  @override
  String alertsAbsencesOf(String team) {
    return 'Assenze di $team';
  }

  @override
  String get alertsAdvantage => 'Vantaggio';

  @override
  String get alertsAdvantageEmpty => 'Nessun vantaggio segnalato.';

  @override
  String get alertsBackTrainingDesc => 'Già in gruppo';

  @override
  String get alertsBadgeApplied => 'APPLICATO';

  @override
  String get alertsBadgeDoubt => 'DUBBIO';

  @override
  String get alertsBadgeDuty => 'NAZIONALE';

  @override
  String get alertsBadgeInjury => 'INFORTUNIO';

  @override
  String get alertsBadgeNone => 'NESSUN AVVISO';

  @override
  String get alertsBadgePending => 'IN SOSPESO';

  @override
  String get alertsBadgeReturns => 'RIENTRO';

  @override
  String get alertsBadgeSuspension => 'SQUALIFICA';

  @override
  String alertsChecked(String when) {
    return 'Verificato $when';
  }

  @override
  String alertsCheckedFooter(String when) {
    return 'VERIFICATO $when · aggiornato ogni ora';
  }

  @override
  String get alertsDisadvantage => 'Svantaggio';

  @override
  String get alertsDisadvantageEmpty => 'Nessuno svantaggio segnalato.';

  @override
  String get alertsDoubt => 'Dubbio';

  @override
  String alertsDutyReturns(String when) {
    return 'In nazionale · rientro a $when';
  }

  @override
  String alertsEarlyMonth(String month) {
    return 'inizio $month';
  }

  @override
  String alertsLastElevenVs(String rival, String date) {
    return 'ultimo undici, vs $rival · $date';
  }

  @override
  String alertsLateMonth(String month) {
    return 'fine $month';
  }

  @override
  String get alertsLineupsKicker => '// FORMAZIONI';

  @override
  String get alertsLineupsTitle => 'ULTIMO UNDICI NOTO';

  @override
  String alertsMidMonth(String month) {
    return 'metà $month';
  }

  @override
  String alertsNbaReportSummary(num count, num minutes) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count giocatori nel referto',
      one: '1 giocatore nel referto',
    );
    return '$_temp0 · $minutes min di assenze';
  }

  @override
  String get alertsNoAlertsBody =>
      'Nessun infortunato o giocatore in dubbio per questa partita.';

  @override
  String get alertsNoAlertsTitle => 'NESSUN AVVISO';

  @override
  String get alertsNoCheck =>
      'Non c\'è ancora un controllo delle assenze per questa partita. Se il suo campionato non ha questo dato, non significa che non ci siano infortunati.';

  @override
  String get alertsNoLineupDesc =>
      'L\'undici titolare viene confermato un\'ora prima della partita e apparirà qui con le foto.';

  @override
  String alertsNoLineupSaved(String team) {
    return '$team · nessuna formazione registrata';
  }

  @override
  String get alertsNote =>
      'Le assenze possono cambiare fino al calcio d\'inizio. La formazione ufficiale esce poco prima della partita.';

  @override
  String get alertsOut => 'Indisponibile';

  @override
  String get alertsReasonFoot => 'Infortunio a caviglia o piede';

  @override
  String get alertsReasonIllness => 'Malattia';

  @override
  String get alertsReasonInjury => 'Infortunio';

  @override
  String get alertsReasonKnee => 'Infortunio al ginocchio';

  @override
  String get alertsReasonKnock => 'Colpo';

  @override
  String get alertsReasonMuscle => 'Infortunio muscolare';

  @override
  String get alertsReasonSuspension => 'Squalifica';

  @override
  String get alertsReasonUnknown => 'Motivo non indicato';

  @override
  String alertsReturnsWhen(String when) {
    return 'Rientro a $when';
  }

  @override
  String get alertsSource => 'Fonte: API-Football';

  @override
  String alertsSummary(int out, int doubt) {
    String _temp0 = intl.Intl.pluralLogic(
      out,
      locale: localeName,
      other: '$out assenze',
      one: '1 assenza',
    );
    String _temp1 = intl.Intl.pluralLogic(
      doubt,
      locale: localeName,
      other: '$doubt dubbi',
      one: '1 dubbio',
    );
    return '$_temp0 · $_temp1';
  }

  @override
  String get alertsSuspended => 'Squalificato';

  @override
  String get alertsTennisNoIssues => 'Nessun problema negli ultimi 7 giorni';

  @override
  String get anAveragesLast10 => '// Medie · Ultime 10';

  @override
  String get anBttsShort => 'ENTRAMBE A SEGNO';

  @override
  String anDrawsCount(int count) {
    return '$count PAREGGI';
  }

  @override
  String anGoalsDiff(int gf, int gc) {
    return '$gf GF · $gc GS';
  }

  @override
  String get anGoalsPerMatchShort => 'GOL / PARTITA';

  @override
  String anH2hMatchCount(int n) {
    return '// $n PARTITE';
  }

  @override
  String get anHowTheyArrive => 'Come arrivano';

  @override
  String get anLast5Matches => '// ULTIME 5 PARTITE';

  @override
  String get anLastMatch => 'ULTIMA';

  @override
  String anLeagueRound(String league, String round) {
    return '// $league · GIORNATA $round';
  }

  @override
  String get anMetricBtts => 'GOL / GOL';

  @override
  String get anMetricCleanSheet => 'PORTA INVIOLATA';

  @override
  String get anMetricCorners => 'CORNER';

  @override
  String get anMetricGoalsAgainst => 'GOL SUBITI';

  @override
  String get anMetricGoalsFor => 'GOL FATTI';

  @override
  String get anMetricOver25 => 'OVER 2,5 GOL';

  @override
  String get anMetricShots => 'TIRI';

  @override
  String get anMetricShotsOnTarget => 'TIRI IN PORTA';

  @override
  String get anMetricXgAgainst => 'xG CONTRO';

  @override
  String get anMetricXgFor => 'xG A FAVORE';

  @override
  String get anNavForm => 'Forma';

  @override
  String get anNavH2h => 'Testa a testa';

  @override
  String get anNavStandings => 'Classifica';

  @override
  String get anNavSummary => 'Riepilogo';

  @override
  String get anNoForm => 'Forma non disponibile';

  @override
  String get anNoH2h => 'Nessun precedente registrato';

  @override
  String get anNoStandings => 'Classifica non disponibile';

  @override
  String get anOver25Short => 'OVER 2,5';

  @override
  String get anPlayoff => 'PLAY-OFF';

  @override
  String anPointsOutOf(int points) {
    return '$points PUNTI SU 15';
  }

  @override
  String get anPromotion => 'PROMOZIONE';

  @override
  String get anRadarAttack => 'ATTACCO';

  @override
  String get anRadarCorners => 'CORNER';

  @override
  String get anRadarCreation => 'CREAZIONE';

  @override
  String get anRadarDefense => 'DIFESA';

  @override
  String get anRadarFinishing => 'TIRO';

  @override
  String get anRelegation => 'RETROCESSIONE';

  @override
  String get anScopeAll => 'TUTTI';

  @override
  String get anScopeHomeAway => 'CASA · FUORI';

  @override
  String get anScopeHomeAwayCaption => 'IN CASA · IN TRASFERTA';

  @override
  String get anScopeLast10Caption => 'ULTIME 10 · 10';

  @override
  String anSeenFrom(String team) {
    return 'Dal punto di vista di $team';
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
    return '$teamA $posAº · $ptsA pt · +$diff su $teamB ($posBº, $ptsB pt)';
  }

  @override
  String anStandingsCalloutTied(String teamA, String teamB, int pts) {
    return '$teamA e $teamB pari merito a $pts pt';
  }

  @override
  String get anStandingsTitle => 'Classifica';

  @override
  String anStreakLosses(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count SCONFITTE CONSECUTIVE',
      one: '1 SCONFITTA',
    );
    return '$_temp0';
  }

  @override
  String anStreakUnbeaten(int count) {
    return '$count SENZA SCONFITTE';
  }

  @override
  String anStreakWins(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count VITTORIE CONSECUTIVE',
      one: '1 VITTORIA',
    );
    return '$_temp0';
  }

  @override
  String get anVenueAway => 'TRASFERTA';

  @override
  String get anVenueHome => 'CASA';

  @override
  String anViewAllMatches(int n) {
    return 'VEDI TUTTE LE $n PARTITE';
  }

  @override
  String anWinsTeam(int count, String team) {
    return '$count VITTORIE $team';
  }

  @override
  String get apiGoogleNotVerified =>
      'Google non è riuscito a verificare l\'accesso.';

  @override
  String get apiInvalidResponse => 'Risposta non valida dal server.';

  @override
  String get apiInvalidSession => 'Sessione non valida.';

  @override
  String apiLoadFailed(int status) {
    return 'Impossibile caricare le informazioni (HTTP $status).';
  }

  @override
  String get apiOffline =>
      'Impossibile connettersi. Controlla la connessione e riprova.';

  @override
  String get apiSessionExpired => 'Accedi di nuovo.';

  @override
  String get apiSignInWithGoogle => 'Accedi con Google.';

  @override
  String get artAnalyzeEach => 'ANALIZZA OGNI SELEZIONE';

  @override
  String get artCorners => 'CORNER';

  @override
  String get artFootball => 'CALCIO';

  @override
  String get artForm => 'FORMA';

  @override
  String get artGoals => 'GOL';

  @override
  String get artHeadToHead => 'TESTA A TESTA';

  @override
  String get artHeading0 => 'CALCIO + NBA';

  @override
  String get artHeading1 => 'IL CONTESTO CONTA';

  @override
  String get artHeading2 => 'ESPLORA I MERCATI';

  @override
  String get artHeading3 => 'STORICO A PORTATA';

  @override
  String get artHeading4 => 'DATI + IL TUO GIUDIZIO';

  @override
  String get artLost => 'PERSO';

  @override
  String get artNba => 'NBA';

  @override
  String get artNotCertainty => 'NON È UNA CERTEZZA';

  @override
  String get artProbability => 'PROBABILITÀ';

  @override
  String get artRegisteredRate => 'PRECISIONE REGISTRATA';

  @override
  String get artStats => 'STATISTICHE';

  @override
  String get artTagline => 'ANALIZZA. CONFRONTA. ESPLORA.';

  @override
  String get artTennis => 'TENNIS';

  @override
  String get artTransparency => 'TRASPARENZA';

  @override
  String get artWon => 'VINTO';

  @override
  String get bannerAwaiting =>
      'PARTITA GIOCATA · in attesa del risultato ufficiale';

  @override
  String get bannerLive =>
      'PARTITA IN CORSO · pronostico sigillato prima dell\'inizio';

  @override
  String bannerLost(String score) {
    return 'PERSO$score · pronostico sigillato prima dell\'inizio';
  }

  @override
  String bannerWon(String score) {
    return 'VINTO$score · pronostico sigillato prima dell\'inizio';
  }

  @override
  String get calendarEmpty => 'Nessun incontro per questi filtri.';

  @override
  String calendarMatchesCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count incontri',
      one: '$count incontro',
    );
    return '$_temp0';
  }

  @override
  String get calendarPickDate => 'Scegli la data';

  @override
  String get calendarSearchHint => 'Cerca squadre o campionati';

  @override
  String get calendarTitle => 'Calendario · ora locale';

  @override
  String casesCount(int count, String formatted) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$formatted casi',
      one: '$formatted caso',
    );
    return '$_temp0';
  }

  @override
  String get commonAll => 'Tutti';

  @override
  String get commonAway => 'Ospite';

  @override
  String get commonCancel => 'Annulla';

  @override
  String get commonClose => 'Chiudi';

  @override
  String get commonConfirm => 'Conferma';

  @override
  String get commonConnecting => 'Connessione…';

  @override
  String get commonDraw => 'Pareggio';

  @override
  String get commonHome => 'Casa';

  @override
  String get commonRefresh => 'Aggiorna';

  @override
  String get commonRetry => 'Riprova';

  @override
  String get commonSeeVip => 'Vedi accesso VIP';

  @override
  String get commonToday => 'Oggi';

  @override
  String get commonYesterday => 'Ieri';

  @override
  String countdownDays(int days, String time) {
    return '${days}g $time';
  }

  @override
  String detailChecked(String date) {
    return 'Verificato: $date';
  }

  @override
  String get detailFeaturedPickFree => 'PICK IN EVIDENZA · GRATIS';

  @override
  String get detailFeaturedPickUnlocked => 'PICK IN EVIDENZA · SBLOCCATO';

  @override
  String get detailFeaturedPickVip => 'PICK IN EVIDENZA · VIP';

  @override
  String get detailFormationPending => 'Modulo in attesa';

  @override
  String get detailH2hTitle => 'Scontri diretti (H2H)';

  @override
  String get detailInjuries => 'Assenze segnalate';

  @override
  String get detailLineups => 'Formazioni';

  @override
  String get detailLineupsPending => 'Formazioni non ancora confermate.';

  @override
  String get detailLockedWithCoinsOrVip => 'con monete o VIP';

  @override
  String get detailModelMarkets => 'MERCATI DEL MODELLO';

  @override
  String get detailNoFeatured =>
      'Nessun pronostico di questa partita rientra in evidenza (quota da 1,20 in su e probabilità dal 75% in su). Quelli aperti sono nell’elenco qui sotto.';

  @override
  String get detailNoH2h =>
      'Non ci sono scontri registrati per questa partita.';

  @override
  String get detailNoInjuries => 'Nessuna assenza nel rapporto disponibile.';

  @override
  String get detailNoInjuriesCheck =>
      'Non è disponibile alcun controllo delle assenze.';

  @override
  String get detailNoPicks =>
      'Non ci sono pronostici pubblicati per questa partita.';

  @override
  String get detailNoSealedModel =>
      'Non c\'è un pronostico sigillato per questa partita. Qui sotto trovi le stime del modello.';

  @override
  String get detailNoSealedModelVip =>
      'Non c\'è un pronostico sigillato per questa partita. Qui sotto ci sono le stime del modello, con il VIP.';

  @override
  String get detailNoStarters => 'Nessun titolare confermato.';

  @override
  String detailOddAtPublish(String odd) {
    return 'quota alla pubblicazione $odd';
  }

  @override
  String get detailReferee => 'Arbitro';

  @override
  String get detailRefereePending => 'Arbitro da confermare.';

  @override
  String get detailTabAlerts => 'Avvisi';

  @override
  String get detailTabH2h => 'H2H';

  @override
  String get detailTabPredictions => 'Pronostici';

  @override
  String get detailTabProps => 'Props';

  @override
  String get detailTabStats => 'Analisi';

  @override
  String detailUnlockAll(Object cost) {
    return 'SBLOCCA TUTTO · $cost';
  }

  @override
  String get detailVipPickNotice => 'Questa partita ha un pronostico VIP';

  @override
  String get dictAwayDefault => 'la squadra ospite';

  @override
  String get dictHomeDefault => 'la squadra di casa';

  @override
  String dictOddsAbove(String fair) {
    return 'La quota pubblicata supera la quota giusta ($fair).';
  }

  @override
  String dictOddsBelow(String fair) {
    return 'La quota pubblicata è inferiore alla quota giusta ($fair); il pregio sta nella probabilità, non nel prezzo.';
  }

  @override
  String dictPick(String pick, String percent) {
    return '$pick con probabilità calcolata del $percent.';
  }

  @override
  String get dictPickDefault => 'Il pronostico';

  @override
  String dictXg(
    String total,
    String home,
    String homeXg,
    String away,
    String awayXg,
  ) {
    return 'Le quote di mercato senza margine implicano $total gol attesi ($home $homeXg · $away $awayXg).';
  }

  @override
  String get disclaimerProbability =>
      'Una probabilità non è una certezza. Decidi con consapevolezza e gioca responsabilmente.';

  @override
  String get factsAbsences => 'Assenze';

  @override
  String get factsDrew => 'Pareggiò';

  @override
  String get factsHideLineup => 'Nascondi gli undici';

  @override
  String factsInCompetition(String competition) {
    return 'In $competition';
  }

  @override
  String get factsLastLineup => 'Ultima formazione nota';

  @override
  String get factsLastMatch => 'Ultima partita';

  @override
  String factsLineupMeta(String rival, String date) {
    return 'contro $rival · $date';
  }

  @override
  String get factsLineupNote =>
      'È la formazione di quella partita, non una previsione per quella di oggi.';

  @override
  String get factsLost => 'Perse';

  @override
  String get factsNoLineup => 'Nessuna formazione salvata per ora.';

  @override
  String get factsNoResult => 'Nessuna partita precedente registrata.';

  @override
  String get factsSeeAlerts => 'Vedi gli avvisi';

  @override
  String get factsShowLineup => 'Mostra gli undici';

  @override
  String get factsTitle => 'Dati della partita';

  @override
  String factsVs(String score, String rival) {
    return '$score contro $rival';
  }

  @override
  String get factsWon => 'Vinse';

  @override
  String get famCardsSubtitle =>
      'Linee di meno cartellini con supporto storico';

  @override
  String get famCardsTitle => 'Cartellini';

  @override
  String get famCornersSubtitle => 'Più e meno corner dell\'intera partita';

  @override
  String get famCornersTeamSubtitle =>
      'Casa e ospite, ciascuno con la propria linea';

  @override
  String get famCornersTeamTitle => 'Corner per squadra';

  @override
  String get famCornersTitle => 'Corner totali';

  @override
  String get famDoubleChanceSubtitle =>
      'Due risultati possibili in una selezione';

  @override
  String get famDoubleChanceTitle => 'Doppia chance';

  @override
  String get famGoalsSubtitle => 'Totali con linee valutate storicamente';

  @override
  String get famGoalsTitle => 'Gol della partita';

  @override
  String get famHandicapSubtitle =>
      'Linee di protezione e pareggio con rimborso';

  @override
  String get famHandicapTitle => 'Handicap asiatico';

  @override
  String get famNbaSubtitle =>
      'Valutazione esplorativa · in attesa di conferma';

  @override
  String get famNbaTeamTitle => 'NBA · Punti di squadra';

  @override
  String get famNbaTotalTitle => 'NBA · Totale della partita';

  @override
  String get famNbaWinnerTitle => 'NBA · Vincitore';

  @override
  String get famTeamGoalsSubtitle =>
      'Almeno un gol della squadra di casa o ospite';

  @override
  String get famTeamGoalsTitle => 'Segna una squadra';

  @override
  String get famWinnerSubtitle => 'Risultato 1X2 ad alta probabilità';

  @override
  String get famWinnerTitle => 'Vincitore della partita';

  @override
  String get featAgenda => 'Calendario temporaneamente non disponibile';

  @override
  String get featBalance => 'Monitoraggio in preparazione';

  @override
  String get featCommunity => 'Community in preparazione';

  @override
  String get featLanguages => 'Traduzioni in preparazione';

  @override
  String get featMatchData =>
      'Dati della partita temporaneamente non disponibili';

  @override
  String get featMeasurement => 'Misurazione in preparazione';

  @override
  String get featNba => 'Modello NBA in addestramento';

  @override
  String get featNotifications => 'Notifiche in preparazione';

  @override
  String get featPurchases => 'Acquisti in preparazione';

  @override
  String get featStats => 'Statistiche temporaneamente non disponibili';

  @override
  String get featVip => 'Accesso VIP temporaneamente non disponibile';

  @override
  String get featureTraining => 'Modello in addestramento';

  @override
  String get fixtureFinished => 'TERMINATA';

  @override
  String get fixtureLive => 'IN DIRETTA';

  @override
  String get fixtureLocalTime => 'ORA LOCALE';

  @override
  String get fixtureStartsIn => 'INIZIA TRA';

  @override
  String get fixtureTbd => 'DA CONFERMARE';

  @override
  String get forecastCanFail =>
      'Un pronostico può sbagliare; la probabilità non garantisce il risultato.';

  @override
  String get forecastFeatured => 'IN EVIDENZA';

  @override
  String get forecastFree => 'GRATUITO';

  @override
  String get forecastHalfTime => 'INTERVALLO';

  @override
  String get forecastInPlay => 'IN CORSO';

  @override
  String get forecastLiveScore => 'Risultato in diretta';

  @override
  String forecastLiveScoreAgo(int minutes) {
    return 'Risultato in diretta · aggiornato $minutes min fa';
  }

  @override
  String get forecastMarketNote =>
      'Probabilità calcolate con le quote di mercato senza margine: questo campionato non ha un modello proprio.';

  @override
  String get forecastOddsAtPublish => 'Quota alla pubblicazione';

  @override
  String forecastProbCalc(String percent) {
    return '$percent prob. calcolata';
  }

  @override
  String get forecastSeeStats => 'Vedi le statistiche della partita';

  @override
  String get forecastSourceMarket => 'QUOTE DI MERCATO';

  @override
  String get forecastSourceModel => 'MODELLO ALGORITMICO';

  @override
  String get forecastTitle => 'MODELLO ALGORITMICO';

  @override
  String get forecastUnlocked => 'SBLOCCATO';

  @override
  String get forecastVerdictTitle => '💡  RIEPILOGO DEL PRONOSTICO';

  @override
  String get formatScheduleUnavailable => 'Orario non disponibile';

  @override
  String get groupBtts => 'ENTRAMBE SEGNANO';

  @override
  String get groupCards => 'CARTELLINI';

  @override
  String get groupCorners => 'CORNER';

  @override
  String get groupDoubleChance => 'DOPPIA CHANCE';

  @override
  String get groupDrawNoBet => 'PAREGGIO RIMBORSATO';

  @override
  String get groupFirstHalf => '1º TEMPO';

  @override
  String get groupGoals => 'GOL';

  @override
  String get groupHandicap => 'HANDICAP';

  @override
  String get groupResult => 'RISULTATO';

  @override
  String get groupSpecials => 'SPECIALI';

  @override
  String get groupTeamGoals => 'GOL DI SQUADRA';

  @override
  String get guideBody1 =>
      'Se un pronostico ha il 75% di probabilità, il modello si aspetta che si avveri circa 3 volte su 4 quando una situazione simile si ripete. Significa che 1 volta su 4 non si avvererà. Nessun dato garantisce un risultato preciso.';

  @override
  String get guideBody2 =>
      'La quota è fissata da un bookmaker e include il suo margine. Confrontare la probabilità del modello con quella implicita nella quota aiuta a capire se il prezzo è ragionevole; non assicura il risultato.';

  @override
  String get guideBody3 =>
      'Vengono pubblicati con la loro probabilità e la quota di riferimento prima del calcio d\'inizio e non possono essere modificati. Per questo puoi confrontare il tasso di successo storico reale con quello promesso.';

  @override
  String get guideBody4 =>
      'In una multipla la probabilità congiunta è il prodotto di quella di ogni selezione, quindi scende in fretta aggiungendo partite. Una quota alta di solito riflette proprio questo.';

  @override
  String get guideBody5 =>
      'Ogni sfida procede per passi e il successivo conta solo se il precedente è stato rispettato. Guarda l\'avanzamento e lo storico, comprese le sfide fallite, prima di seguirne una.';

  @override
  String get guideBody6 =>
      'QuantFut non è un bookmaker e non assicura guadagni. Se decidi di scommettere, usa solo denaro che puoi permetterti di perdere e solo se sei maggiorenne. Se il gioco smette di essere un passatempo, chiedi aiuto.';

  @override
  String get guideHead1 => 'Una probabilità non è una certezza';

  @override
  String get guideHead2 => 'La quota è un prezzo, non l\'opinione del modello';

  @override
  String get guideHead3 => 'Ogni pronostico è sigillato prima della partita';

  @override
  String get guideHead4 => 'Più selezioni, meno probabilità';

  @override
  String get guideHead5 => 'Si sale un gradino alla volta';

  @override
  String get guideHead6 => 'È informazione e intrattenimento';

  @override
  String get guideNext => 'Avanti';

  @override
  String get guidePrevious => 'Precedente';

  @override
  String get guideRespRule1 =>
      'Solo con denaro che puoi permetterti di perdere';

  @override
  String get guideRespRule2 => 'Solo se sei maggiorenne';

  @override
  String get guideRespRule3 =>
      'Se smette di essere un passatempo, chiedi aiuto';

  @override
  String get guideSubtitle => 'Impara a leggere i dati prima di decidere.';

  @override
  String get guideTitle => 'Guida ai pronostici';

  @override
  String get guideTopic1 => 'PROBABILITÀ';

  @override
  String get guideTopic2 => 'QUOTA';

  @override
  String get guideTopic3 => 'ALTA PROBABILITÀ';

  @override
  String get guideTopic4 => 'MULTIPLA';

  @override
  String get guideTopic5 => 'SFIDA SCALA';

  @override
  String get guideTopic6 => 'RESPONSABILITÀ';

  @override
  String guideTopicCount(int count) {
    return '$count argomenti';
  }

  @override
  String get h2hDrawBadge => 'PAR';

  @override
  String get h2hDraws => 'PAREGGI';

  @override
  String get h2hFirstDuelRow => 'Primo scontro diretto';

  @override
  String get h2hRecentMatches => 'ULTIMI SCONTRI DIRETTI';

  @override
  String historyRange(int days, String from, String to) {
    return 'Ultimi $days giorni con partite: $from – $to';
  }

  @override
  String get homeAgendaTitle => 'Programma';

  @override
  String get homeBannerClose => 'Chiudi l\'avviso';

  @override
  String get homeByDate => 'Partite per data e orario';

  @override
  String homeCoinsUnlocks(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Abbastanza per $count sblocchi',
      one: 'Abbastanza per 1 sblocco',
    );
    return '$_temp0';
  }

  @override
  String get homeFeatured => 'In evidenza oggi';

  @override
  String get homeFeedError => 'Impossibile caricare i dati di questo sport.';

  @override
  String homeForecastAt(String when, String mexico) {
    return 'Pronostico il $when ($mexico ora del Messico)';
  }

  @override
  String get homeForecastPending => 'Pronostico in attesa';

  @override
  String get homeHitTitle => 'Percentuale di successo · 30 giorni';

  @override
  String get homeMenuTooltip => 'Menu';

  @override
  String get homeNoMatchesDay => 'Nessuna partita in questo giorno.';

  @override
  String get homePlayersWithPicks => 'Giocatori con pronostico';

  @override
  String get homeSeeAll => 'Vedi tutto';

  @override
  String homeTicketJoint(String percent) {
    return 'Prob. congiunta $percent';
  }

  @override
  String homeTicketLegs(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count selezioni',
      one: '$count selezione',
    );
    return '$_temp0';
  }

  @override
  String homeTicketOdds(String value) {
    return 'Quota $value';
  }

  @override
  String get homeTicketsEmpty => 'Ancora nessun biglietto oggi';

  @override
  String get homeTicketsTitle => 'Biglietti del giorno';

  @override
  String get homeToday => 'Oggi';

  @override
  String get homeTomorrow => 'Domani';

  @override
  String get homeViewFreePick => 'Vedi pronostico gratis';

  @override
  String get imageCredits =>
      'Foto: Wikimedia Commons (CC BY-SA). Autori nella scheda di ogni partita.';

  @override
  String get imageUnavailable => 'Immagine non disponibile';

  @override
  String get inboxEmpty => 'Non hai ancora avvisi.';

  @override
  String get inboxEmptySubtitle =>
      'Qui vedrai i nuovi pronostici, le assenze e i risultati dei tuoi sport.';

  @override
  String get inboxMatch => 'Partita';

  @override
  String inboxSportTag(String sport) {
    return 'Sport: $sport';
  }

  @override
  String get inboxTitle => 'Avvisi';

  @override
  String inboxUnread(int count) {
    return '$count non letti';
  }

  @override
  String ladderActiveCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count sfide in corso',
      one: '1 sfida in corso',
    );
    return '$_temp0';
  }

  @override
  String get ladderActiveReto => 'Scalata · Sfida attiva';

  @override
  String get ladderBalance => 'saldo attuale';

  @override
  String get ladderChance => 'di completarlo';

  @override
  String get ladderEmpty => 'Non ci sono sfide attive pubblicate.';

  @override
  String ladderEstimateNote(String avg) {
    return 'Stima: usa la probabilità del gradino in gioco e la media degli altri ($avg). Non è una garanzia.';
  }

  @override
  String get ladderEstimateNoteTarget =>
      'Stima: dipende dalla vincita che manca e dal margine del bookmaker. Non è una garanzia.';

  @override
  String get ladderFreeHint =>
      'Un gradino gratuito: quello a maggiore probabilità.';

  @override
  String get ladderHideSteps => 'Nascondi i gradini';

  @override
  String get ladderHistoryDone => 'Completata';

  @override
  String get ladderHistoryEmpty =>
      'Non ci sono ancora sfide chiuse. Quando una finisce, comparirà qui con il suo risultato.';

  @override
  String get ladderHistoryExpired => 'Scaduto senza essere completato';

  @override
  String ladderHistoryFailedAt(int step) {
    return 'Fallita al gradino $step';
  }

  @override
  String ladderHistoryRate(String rate) {
    return 'Tasso di completamento: $rate';
  }

  @override
  String ladderHistoryResult(String roi) {
    return 'Risultato cumulato: $roi';
  }

  @override
  String get ladderHistoryShown =>
      'Mostrate le ultime sfide completate e l\'ultima fallita.';

  @override
  String ladderHistorySummary(int done, int closed) {
    return '$done completate su $closed chiuse';
  }

  @override
  String get ladderHistoryTitle => 'Storico delle sfide';

  @override
  String get ladderNoteInPlay =>
      'Un gradino attende il risultato. La sfida è ancora viva.';

  @override
  String get ladderNoteToPick =>
      'Manca da scegliere il prossimo gradino; può richiedere giorni. La sfida è ancora viva.';

  @override
  String get ladderOddsAccumulated => 'Quota accumulata';

  @override
  String ladderRemaining(int remaining) {
    String _temp0 = intl.Intl.pluralLogic(
      remaining,
      locale: localeName,
      other: 'ne mancano $remaining',
      one: 'ne manca 1',
    );
    return '$_temp0';
  }

  @override
  String get ladderRestartHint =>
      'Se un gradino fallisce, la scalata ricomincia.';

  @override
  String get ladderShowSteps => 'Mostra i gradini';

  @override
  String get ladderStatusInPlay => 'In gioco';

  @override
  String get ladderStatusToPick => 'Da scegliere';

  @override
  String ladderStepOf(int current, int goal) {
    return 'Gradino $current di $goal';
  }

  @override
  String get ladderStepProb => 'Prob. di questo gradino';

  @override
  String ladderTitle(Object id, int steps) {
    String _temp0 = intl.Intl.pluralLogic(
      steps,
      locale: localeName,
      other: '$steps gradini',
      one: '$steps gradino',
    );
    return 'Sfida #$id · $_temp0';
  }

  @override
  String ladderWonOf(int won, int goal) {
    return '$won su $goal vinti';
  }

  @override
  String get languageChangeLater =>
      'Puoi cambiarlo in seguito dal tuo Profilo.';

  @override
  String get languageDetected => 'RILEVATO';

  @override
  String get languageFirstBadge => 'Configurazione della lingua';

  @override
  String get languageFirstHint =>
      'Imposta la lingua dell\'analisi per un\'esperienza migliore';

  @override
  String get languageFirstTitle => 'Seleziona la tua lingua';

  @override
  String get languageHint =>
      'Scegli la lingua. Viene salvata su questo dispositivo e nel tuo account.';

  @override
  String get languageTitle => 'Lingua dell\'app';

  @override
  String get ledgerAd => 'Video con ricompensa';

  @override
  String get ledgerAttendance => 'Presenza';

  @override
  String get ledgerInvitee => 'Premio di benvenuto';

  @override
  String get ledgerOffer => 'Offerta completata';

  @override
  String get ledgerReferralReversal => 'Premio invito annullato';

  @override
  String get ledgerReferrer => 'Premio per l\'invito';

  @override
  String get ledgerReversal => 'Offerta annullata';

  @override
  String get ledgerUnlock => 'Pronostico sbloccato';

  @override
  String get levelHigh => 'ALTA PROB.';

  @override
  String get levelModerate => 'MODERATA';

  @override
  String get levelSolid => 'SOLIDA';

  @override
  String get lineAwayScores => 'Segna la squadra ospite · più di 0,5 gol';

  @override
  String get lineDoubleChance => 'Doppia chance · 1X / X2 / 12';

  @override
  String lineHandicap(String line) {
    return 'Handicap $line';
  }

  @override
  String get lineHomeScores => 'Segna la squadra di casa · più di 0,5 gol';

  @override
  String lineTeamCorners(String team, String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'più di $line corner',
      'other': 'meno di $line corner',
    });
    return '$team: $_temp0';
  }

  @override
  String get lineWinner => 'Vincitore · selezione ad alta probabilità';

  @override
  String get maintenanceNotice =>
      'Stiamo eseguendo la manutenzione. Alcune funzioni potrebbero richiedere più tempo.';

  @override
  String get marketAwayScores => 'Segna la squadra ospite';

  @override
  String get marketBtts => 'Entrambe segnano';

  @override
  String get marketCards => 'Cartellini';

  @override
  String get marketCorners => 'Corner';

  @override
  String get marketCornersAway => 'Corner della squadra ospite';

  @override
  String get marketCornersHome => 'Corner della squadra di casa';

  @override
  String get marketDoubleChance => 'Doppia chance';

  @override
  String get marketGoals => 'Gol';

  @override
  String get marketGoalsAway => 'Gol della squadra ospite';

  @override
  String get marketGoalsHome => 'Gol della squadra di casa';

  @override
  String get marketHandicap => 'Handicap';

  @override
  String get marketHomeScores => 'Segna la squadra di casa';

  @override
  String get marketHtBtts => 'Entrambe segnano nel 1º tempo';

  @override
  String get marketHtGoal => 'Gol nel 1º tempo';

  @override
  String get marketNo => 'No';

  @override
  String marketOverLine(String line) {
    return 'Più di $line';
  }

  @override
  String get marketResult1x2 => 'Risultato 1X2';

  @override
  String marketUnderLine(String line) {
    return 'Meno di $line';
  }

  @override
  String get marketUnknown => 'Mercato';

  @override
  String get marketWinToNil => 'Vince senza subire gol';

  @override
  String get marketYes => 'Sì';

  @override
  String get marketsAndResults => 'Mercati e risultati';

  @override
  String marketsEvidenceAt(String date) {
    return 'Evidenza al $date';
  }

  @override
  String get marketsFamiliesRadar => 'famiglie di mercato nel radar';

  @override
  String marketsHistoricHit(String percent) {
    return 'successo storico $percent';
  }

  @override
  String marketsHitCount(int won, int resolved) {
    return '$won/$resolved pubblicati';
  }

  @override
  String get marketsInReview => 'In revisione: nessuna linea confermata';

  @override
  String get marketsModelActive => 'MODELLO ATTIVO';

  @override
  String get marketsNoLineLabel => 'nessuna linea confermata';

  @override
  String get marketsNoPublications => 'Ancora nessuna pubblicazione';

  @override
  String get marketsNoResolved => 'Nessun pronostico risolto';

  @override
  String marketsPublished(int won, int cases) {
    return 'Vinti $won/$cases';
  }

  @override
  String marketsPublishedWon(int won, int cases, String percent) {
    return '$won/$cases pronostici vinti · $percent';
  }

  @override
  String get marketsRadarNote =>
      'L\'anello è la percentuale storica di successo della migliore linea convalidata di ogni mercato; «Pubblicati» sono i pronostici già risolti. Sono pronostici pre-partita, non avvisi in diretta, e nessuna probabilità garantisce un risultato.';

  @override
  String get marketsTabGame => 'Partita';

  @override
  String get marketsTabGames => 'Giochi';

  @override
  String get marketsTabPlayers => 'Giocatori';

  @override
  String get matchAwaitingResult => 'Risultato in attesa';

  @override
  String mdCornersTotal(Object total) {
    return 'corner · totale $total';
  }

  @override
  String get mdEmptyHistory =>
      'Non ci sono ancora pronostici risolti in questo mercato.';

  @override
  String get mdEmptyToday =>
      'Non ci sono pronostici disponibili ora per questo mercato. Compaiono quando il modello li pubblica, prima della partita.';

  @override
  String get mdHitRate => 'Percentuale di successo';

  @override
  String get mdLineConfirmed => 'Confermata';

  @override
  String get mdLineNotDeployed => 'Non distribuita';

  @override
  String get mdLineReview => 'In revisione';

  @override
  String get mdLineShort => 'Campione ridotto';

  @override
  String get mdLoadError => 'Impossibile caricare lo storico.';

  @override
  String get mdModel => 'MODELLO';

  @override
  String get mdNoDate => 'Senza data';

  @override
  String get mdOverall => 'Generale';

  @override
  String get mdTabPrevious => 'Precedenti';

  @override
  String mdTabToday(int count) {
    return 'Oggi ($count)';
  }

  @override
  String get mdValidatedLines => 'Linee convalidate';

  @override
  String get mmChance => 'OPPORTUNITÀ';

  @override
  String get mmDisclaimer =>
      'È un\'analisi del modello, non un consiglio di scommessa. La «quota giusta» è 1/probabilità: non è una quota da bookmaker. Un pronostico può sbagliare.';

  @override
  String get mmFairOdds => 'quota giusta';

  @override
  String mmGroupCount(String group, int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count mercati',
      one: '$count mercato',
    );
    return '$group · $_temp0';
  }

  @override
  String mmLocked(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count bloccati',
      one: '$count bloccato',
    );
    return '$_temp0';
  }

  @override
  String mmOpen(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count aperti',
      one: '$count aperto',
    );
    return '$_temp0';
  }

  @override
  String get mmOrderSettled =>
      'Prima i centrati, dalla quota più alta alla più bassa';

  @override
  String mmProb(int value) {
    return '$value% prob.';
  }

  @override
  String get mmPublishedOdds => 'quota pubblicata';

  @override
  String get mmResultLoss => 'Sbagliato';

  @override
  String get mmResultPush => 'Rimborso';

  @override
  String get mmResultWin => 'Centrato';

  @override
  String get mmScoresTitle => 'Risultati più probabili';

  @override
  String get mmScoresVip => 'I risultati più probabili sono per i VIP.';

  @override
  String get mmTitle => 'Mercati della partita';

  @override
  String get moreApp => 'App';

  @override
  String get moreGuide => 'Guida ai pronostici';

  @override
  String get moreGuideSub => 'Come leggere probabilità, quote e sfide';

  @override
  String get moreLearn => 'Impara';

  @override
  String get moreLegal => 'Note legali';

  @override
  String get moreMySportsSub => 'Ordina e scegli quali sport vedere';

  @override
  String get moreRate => 'Valuta l\'app';

  @override
  String get moreRateSub => 'Condividi la tua opinione';

  @override
  String get moreShare => 'Condividi l\'app';

  @override
  String get moreShareMessage =>
      'Scopri QuantFut: probabilità di calcio basate sui dati, senza promesse. https://pronosticosdeportivos.pro';

  @override
  String get moreShareSub => 'Invita i tuoi amici';

  @override
  String get moreStoreError => 'Impossibile aprire lo store delle app.';

  @override
  String get moreVipSubtitle => 'Tutti i pronostici, senza monete';

  @override
  String get navCoins => 'Coins';

  @override
  String get navHome => 'Home';

  @override
  String get navMarkets => 'Mercati';

  @override
  String get navPicks => 'Picks';

  @override
  String get navPredictions => 'Pronostici';

  @override
  String get navProfile => 'Profilo';

  @override
  String get nbaAvailFootnote =>
      'I minuti di assenza sommano i minuti medi dei giocatori presenti nel referto. Se una squadra non invia il referto, viene segnalato qui.';

  @override
  String get nbaAvailKicker => '// REPORT UFFICIALE INFORTUNI';

  @override
  String get nbaAvailTitle => 'DISPONIBILITÀ';

  @override
  String nbaAwayRecord(String record) {
    return 'TRASFERTA · $record';
  }

  @override
  String get nbaBackToBackYesterday => 'BACK-TO-BACK · GIOCATO IERI';

  @override
  String nbaCompDom(String team, int n, int total) {
    return '$team migliore in $n su $total';
  }

  @override
  String nbaCompTied(int n, int total) {
    return 'Metriche in parità ($n su $total)';
  }

  @override
  String get nbaCompTitle => 'CONFRONTO';

  @override
  String get nbaConfEast => 'East';

  @override
  String nbaConfStandingsKicker(String conf, int n) {
    return '// CONFERENCE $conf · $n SQUADRE';
  }

  @override
  String get nbaConfWest => 'West';

  @override
  String get nbaFactorAwayForm => 'Forte in trasferta';

  @override
  String get nbaFactorHomeForm => 'Forte in casa';

  @override
  String get nbaFactorRecordBest => 'Miglior record';

  @override
  String get nbaFactorRecordTied => 'Record pari';

  @override
  String get nbaFactorRestAdvantage => 'Più riposo';

  @override
  String get nbaFactorRestTied => 'Pari riposo';

  @override
  String get nbaFactorStreakBest => 'Miglior striscia';

  @override
  String get nbaFactorStreakTied => 'Strisce pari';

  @override
  String get nbaFormLast6 => '// ULTIME 6 PARTITE';

  @override
  String nbaH2hLastN(int n) {
    return '// ULTIME $n PARTITE';
  }

  @override
  String nbaHomeRecord(String record) {
    return 'CASA · $record';
  }

  @override
  String nbaInjuriesBadgeBajasDudas(int bajas, int dudas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas assenti',
      one: '$bajas assente',
    );
    return '$_temp0 · $dudas in dubbio';
  }

  @override
  String nbaInjuriesBadgeBajasOnly(int bajas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas assenti',
      one: '$bajas assente',
    );
    return '$_temp0';
  }

  @override
  String nbaInjuriesBadgeDudasOnly(int dudas) {
    return '$dudas in dubbio';
  }

  @override
  String get nbaInjuriesClean =>
      'Nessuna squalifica o assenza per infortunio nel report ufficiale.';

  @override
  String get nbaInjuriesFullRoster => 'Rosa al completo';

  @override
  String nbaInjuriesImpactMinutes(String team) {
    return 'Minuti · $team';
  }

  @override
  String nbaInjuriesImpactPoints(String team) {
    return 'Punti · $team';
  }

  @override
  String get nbaInjuriesImpactTitle =>
      'Impatto stimato sul modelo dovuto alle assenze';

  @override
  String get nbaInjuriesNoReason => 'Nessun motivo riportato';

  @override
  String get nbaInjuriesNotYetSubmitted =>
      'Report non ancora inviato alla lega dalla squadra.';

  @override
  String get nbaInjuriesPdfLink => 'Referto ufficiale NBA (PDF)';

  @override
  String get nbaInjuriesSub =>
      'Report ufficiale di disponibilità emesso dalla NBA prima della partita.';

  @override
  String get nbaInjuriesTitle => 'Infortuni e squalifiche';

  @override
  String get nbaInjuryStatusAvailable => 'Disponibile';

  @override
  String get nbaInjuryStatusDoubtful => 'Poco probabile';

  @override
  String get nbaInjuryStatusOut => 'Infortunato';

  @override
  String get nbaInjuryStatusProbable => 'Probabile';

  @override
  String get nbaInjuryStatusQuestionable => 'In dubbio';

  @override
  String get nbaInjuryStatusSuspended => 'Squalificato';

  @override
  String nbaLastSeason(String record) {
    return 'Stag. passata $record';
  }

  @override
  String get nbaLegendOut => 'FUORI (11–15)';

  @override
  String get nbaLegendPlayIn => 'PLAY-IN (7–10)';

  @override
  String get nbaLegendPlayoffs => 'PLAYOFF DIRETTI (1–6)';

  @override
  String get nbaMarginLoss => 'MARGINE IN SCONFITTA';

  @override
  String get nbaMarginWin => 'MARGINE IN VITTORIA';

  @override
  String get nbaMatchFactors => 'FATTORI DELLA PARTITA';

  @override
  String get nbaMetricAwayHome => 'TRASFERTA · CASA';

  @override
  String get nbaMetricDiff => 'DIFFERENZIALE';

  @override
  String get nbaMetricLast6 => 'ULTIME 6';

  @override
  String get nbaMetricPointsAgainst => 'PUNTI SUBITI';

  @override
  String get nbaMetricPointsFor => 'PUNTI SEGNATI';

  @override
  String get nbaMetricRecord => 'RECORD';

  @override
  String get nbaMetricRestDays => 'RIPOSO (GIORNI)';

  @override
  String nbaMinutesMissing(int minutes) {
    return '$minutes min di assenze';
  }

  @override
  String get nbaNavAvail => 'Disponibilità';

  @override
  String get nbaNavComp => 'Confronto';

  @override
  String get nbaNavProb => 'Probabilità';

  @override
  String get nbaNoH2h => 'Nessun precedente registrato in questa stagione';

  @override
  String get nbaNoStats => 'Statistiche NBA non disponibili';

  @override
  String nbaPlayedYesterday(String team) {
    return '$team ha giocato ieri (back-to-back)';
  }

  @override
  String nbaPtsAvg(String pf, String pa) {
    return '$pf – $pa pts';
  }

  @override
  String nbaRankOf(int rank, int total) {
    return '$rank° su $total';
  }

  @override
  String nbaRestedDays(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count GIORNI DI RIPOSO',
      one: '1 GIORNO DI RIPOSO',
    );
    return '$_temp0';
  }

  @override
  String get nbaSealHeading => 'QUANDO VIENE AGGIUNTO IL PRONOSTICO';

  @override
  String get nbaSealMissedBody =>
      'Questa partita è iniziata senza un pronostico sigillato. QuantFut non calcola pronostici a posteriori né li aggiunge dopo l\'inizio.';

  @override
  String get nbaSealMissedTitle => 'Nessun pronostico precedente';

  @override
  String nbaSealPendingBody(String when) {
    return 'Verrà aggiunto il $when, prima dell\'inizio.';
  }

  @override
  String get nbaSealPendingSoon => 'Verrà aggiunto poco prima dell\'inizio.';

  @override
  String get nbaSealPendingTitle => 'Pronostico in attesa';

  @override
  String nbaSeasonKicker(String season) {
    return '// STAGIONE $season';
  }

  @override
  String nbaStandingsCallout(
    String teamA,
    int diff,
    String teamB,
    String conf,
  ) {
    return '$teamA è $diff posizioni avanti a $teamB a $conf.';
  }

  @override
  String nbaStandingsCalloutTied(String teamA, String teamB, String conf) {
    return '$teamA e $teamB sono pari a $conf.';
  }

  @override
  String nbaStreakLabel(String text) {
    return 'STRISCIA: $text';
  }

  @override
  String nbaStreakSummary(String teamA, int countA, String teamB, int countB) {
    return '$teamA ha $countA di fila · $teamB $countB';
  }

  @override
  String get nbaTotalPtsPerGame => 'PUNTI TOTALI PER PARTITA';

  @override
  String get nbaViewAllH2h => 'VEDI TUTTI IN H2H';

  @override
  String get nbaWinProbTitle => 'PROBABILITÀ DI VITTORIA';

  @override
  String get nbaWinsLabel => 'VITTORIE';

  @override
  String noteExpectedAverage(String value) {
    return 'Media attesa: $value';
  }

  @override
  String noteExpectedGoals(String value) {
    return 'Gol attesi: $value';
  }

  @override
  String noteXg(String home, String homeValue, String away, String awayValue) {
    return 'xG: $home $homeValue · $away $awayValue';
  }

  @override
  String get notificationIosPending =>
      'Le notifiche iOS attendono la configurazione di Apple.';

  @override
  String get notificationPermissionDenied =>
      'Attiva l\'autorizzazione dalle impostazioni del dispositivo.';

  @override
  String get outcomeLoss => 'Perso';

  @override
  String get outcomePush => 'Rimborso';

  @override
  String get outcomeWin => 'Vinto';

  @override
  String parleyChipLine(int count, String min, String max) {
    return 'Fino a $count multiple · quota $min–$max';
  }

  @override
  String get parleyCombOddsLabel => 'Quota combinata';

  @override
  String parleyDayCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count multiple',
      one: '$count multipla',
    );
    return '$_temp0';
  }

  @override
  String parleyDaySelections(int count) {
    return 'Multipla del giorno · $count selezioni';
  }

  @override
  String parleyDaySettled(int won, int settled) {
    return '$won/$settled vinte';
  }

  @override
  String get parleyDisclaimer =>
      'Viene scelta per probabilità, non per valore, e ogni selezione riduce il margine. Una multipla può sbagliare: moltiplicare le quote moltiplica anche il rischio.';

  @override
  String get parleyFewNote =>
      'Con poche multiple il tasso reale non dimostra ancora nulla.';

  @override
  String get parleyFreeChip => '1 gratis al giorno';

  @override
  String get parleyFreeNote =>
      'Una gratis al giorno (quella a quota più bassa); le altre, VIP.';

  @override
  String get parleyHistoryTitle => 'Storico della Multipla';

  @override
  String get parleyInactiveBody =>
      'Quando sarà attivata vedrai qui le multiple del giorno, sigillate prima dell\'inizio delle partite.';

  @override
  String get parleyInactiveTitle => 'La Multipla non è ancora attiva';

  @override
  String get parleyInfoTitle => 'Come viene scelta una multipla';

  @override
  String parleyJointProb(String percent, int legs) {
    String _temp0 = intl.Intl.pluralLogic(
      legs,
      locale: localeName,
      other: '$legs selezioni',
      one: '$legs selezione',
    );
    return '$percent di probabilità congiunta · $_temp0';
  }

  @override
  String get parleyJointProbLabel => 'Prob. congiunta';

  @override
  String get parleyLoadError => 'Impossibile caricare la Multipla.';

  @override
  String get parleyNoHistory =>
      'Non c\'è ancora uno storico delle multiple. Comparirà qui quando la prima sarà liquidata.';

  @override
  String get parleyNoneBody =>
      'Il modello non pubblica una multipla se non ne trova una entro le regole.';

  @override
  String get parleyNoneTitle => 'Oggi non ci sono multiple';

  @override
  String get parleyNotCertaintyHint =>
      'Una probabilità non è una certezza: il 60% fallisce 4 volte su 10.';

  @override
  String parleyOddsBetween(String min, String max) {
    return 'Quota tra $min e $max';
  }

  @override
  String get parleyOutcomeLoss => 'Perso';

  @override
  String get parleyOutcomePending => 'In sospeso';

  @override
  String get parleyOutcomeVoid => 'Annullato';

  @override
  String get parleyOutcomeWin => 'Vinto';

  @override
  String get parleyPastDays => 'Giorni precedenti';

  @override
  String parleyRange(int count, String min, String max) {
    return 'Da 1 a $count multiple · quota tra $min e $max · la più probabile di ogni gradino';
  }

  @override
  String parleyResultScore(Object score) {
    return 'Risultato $score';
  }

  @override
  String get parleySealed => 'Multiple sigillate prima delle partite';

  @override
  String parleyStep(Object step) {
    return 'GRADINO $step';
  }

  @override
  String parleySummary(Object hits, Object total) {
    return '$hits/$total multiple vinte';
  }

  @override
  String parleySummaryPromised(String value) {
    return ' contro $value% promesso';
  }

  @override
  String parleySummaryReal(String value) {
    return ' · $value% reale';
  }

  @override
  String get parleyV2Heading => 'Multipla v2 · calcio, tennis e NBA';

  @override
  String get parleyV2Reference => 'Solo riferimento';

  @override
  String get parleyV2SameGame => 'Una sola partita';

  @override
  String pickOddsAtPublish(Object book) {
    return 'Quota alla pubblicazione · $book';
  }

  @override
  String pickProbability(String percent) {
    return 'Probabilità $percent';
  }

  @override
  String get pickSeeAnalysis => 'Vedi l\'analisi della partita';

  @override
  String get pickSourceNA => 'Fonte non disponibile';

  @override
  String pickUnlockCoins(Object cost) {
    return 'Sblocca per $cost monete';
  }

  @override
  String get pickUnlockPrompt => 'Sblocca il pronostico e la sua quota.';

  @override
  String get pickUnlockVip => 'Sblocca il pronostico VIP';

  @override
  String picksAllHeading(int count) {
    return 'Pronostici · $count';
  }

  @override
  String get picksBestProb => 'Probabilità più alta';

  @override
  String picksCoinsShort(Object cost) {
    return '$cost monete';
  }

  @override
  String get picksEmpty =>
      'Non ci sono pronostici pubblicati in attesa in questo intervallo.';

  @override
  String picksFreeHeading(int count) {
    return 'Gratis · $count';
  }

  @override
  String get picksLockedHide => 'Nascondi l\'elenco';

  @override
  String get picksLockedHint =>
      'Con VIP vedi il pronostico, la probabilità e l\'analisi';

  @override
  String get picksLockedShow => 'Mostra l\'elenco';

  @override
  String picksLockedTitle(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count pronostici in più con VIP',
      one: '1 pronostico in più con VIP',
    );
    return '$_temp0';
  }

  @override
  String picksRangeHint(int min, int max, int free) {
    return '$min–$max% di probabilità · $free% gratis';
  }

  @override
  String get picksSeeAnalysis => 'Vedi l\'analisi';

  @override
  String get picksTomorrow => 'Domani';

  @override
  String picksTrainingReasons(String reasons) {
    return 'Modello in addestramento · $reasons';
  }

  @override
  String picksTrustDetail(int hits, int total) {
    return '$hits su $total pronostici';
  }

  @override
  String get picksTrustMonthTitle => 'Percentuale di successo del mese';

  @override
  String picksTrustPromised(String percent) {
    return 'Promesso: $percent';
  }

  @override
  String get picksTrustTitle => 'Tasso di successo storico';

  @override
  String predictionsSealedAt(String when) {
    return 'Sigillato $when';
  }

  @override
  String get prefsAdsBody =>
      'Condivide con Meta dati cifrati del tuo account, del dispositivo e dei tuoi acquisti per misurare quali annunci funzionano. In California, disattivarlo equivale a «Non condividere i miei dati».';

  @override
  String get prefsAdsTitle => 'Misurazione degli annunci (Meta)';

  @override
  String get prefsAnalyticsBody =>
      'Aiuta a migliorare l\'app con dati sulle schermate utilizzate. È facoltativo.';

  @override
  String get prefsAnalyticsTitle => 'Misurazione dell\'uso';

  @override
  String get prefsDeleteAccount => 'Richiedi l\'eliminazione del mio account';

  @override
  String get prefsDeleteAccountHint =>
      'Consulta i passaggi e il contatto di Saptain LTD.';

  @override
  String get prefsDiagnosticsBody =>
      'Invia informazioni tecniche a Firebase e a Sentry per diagnosticare i guasti. È facoltativo.';

  @override
  String get prefsDiagnosticsTitle => 'Segnalazioni di errori e prestazioni';

  @override
  String get prefsInbox => 'Casella degli avvisi';

  @override
  String get prefsLanguageNote =>
      'La lingua si applica a tutta l\'app e viene salvata come preferenza.';

  @override
  String get prefsNote =>
      'Puoi usare le funzioni di base senza attivare misurazione o diagnostica. Modificare queste opzioni non elimina automaticamente i dati già inviati.';

  @override
  String get prefsNotificationsOff =>
      'Disponibile quando l\'accesso con Google sarà completato.';

  @override
  String get prefsNotificationsOn =>
      'Puoi disattivarle quando vuoi. Gli avvisi possono comparire sulla schermata di blocco.';

  @override
  String get prefsNotificationsTitle => 'Notifiche di QuantFut';

  @override
  String get prefsPrivacyRights => 'Privacy e i tuoi diritti';

  @override
  String get prefsTitle => 'Privacy e preferenze';

  @override
  String get privacyBullet1 => 'Abbonamenti con Google Play o App Store';

  @override
  String get privacyBullet2 =>
      'Misurazione dell\'uso, diagnostica e annunci (Meta): abilitati';

  @override
  String get privacyReadAndAdjust => 'Leggi l\'informativa · regola preferenze';

  @override
  String get privacyUpdateBody =>
      'Ora puoi abbonarti con Google Play o App Store, e la misurazione dell\'uso, la diagnostica e la misurazione degli annunci di Meta sono attive. Puoi disattivarle in Preferenze.';

  @override
  String get privacyUpdateOk => 'Ho capito';

  @override
  String get privacyUpdateRead => 'Leggi l\'informativa';

  @override
  String get privacyUpdateTitle => 'Abbiamo aggiornato la privacy';

  @override
  String get probBarAway => 'Osp.';

  @override
  String get probBarDraw => 'Pari';

  @override
  String get probBarHome => 'Casa';

  @override
  String get profileAppVersion => 'Versione dell\'app';

  @override
  String get profileBalance => 'Saldo e monitoraggio';

  @override
  String get profileCheckUpdate => 'Cerca aggiornamenti';

  @override
  String get profileConnected => 'QuantFut · Connesso al server';

  @override
  String get profileCreateAccount => 'Crea account';

  @override
  String get profileCreateOne => 'Crea un account';

  @override
  String get profileEmail => 'E-mail';

  @override
  String get profileEmailPending => 'E-mail in attesa di verifica';

  @override
  String get profileEmailVerified => 'E-mail verificata';

  @override
  String get profileForgot => 'Ho dimenticato la password';

  @override
  String get profileForgotSent =>
      'Se l\'account esiste, riceverai le istruzioni via e-mail.';

  @override
  String get profileFreePlan => 'Piano gratuito';

  @override
  String get profileGeneral => 'Generale';

  @override
  String get profileHaveAccount => 'Ho già un account';

  @override
  String get profileLanguage => 'Lingua';

  @override
  String get profileMeasurement => 'Misurazione ed errori';

  @override
  String get profileMySports => 'I miei sport';

  @override
  String get profileMySportsDefault => 'predefinito';

  @override
  String profileMySportsDown(String sport) {
    return 'Sposta giù $sport';
  }

  @override
  String get profileMySportsHint =>
      'Usa le frecce per ordinare · il primo si apre come predefinito';

  @override
  String get profileMySportsLastVisible => 'Lascia almeno uno sport visibile.';

  @override
  String get profileMySportsSaveError =>
      'Non è stato possibile salvare la modifica. Riprova.';

  @override
  String profileMySportsShow(String sport) {
    return 'Mostra $sport';
  }

  @override
  String profileMySportsUp(String sport) {
    return 'Sposta su $sport';
  }

  @override
  String get profileNotifications => 'Notifiche';

  @override
  String get profileOddsFormat => 'Formato delle quote';

  @override
  String get profileOddsFormatValue =>
      'Decimale · Quote registrate alla pubblicazione';

  @override
  String get profilePassword => 'Password';

  @override
  String get profilePreferences => 'Preferenze';

  @override
  String get profileRefreshAccess => 'Aggiorna il mio accesso';

  @override
  String get profileSeePlans => 'Vedi i piani VIP';

  @override
  String get profileSendVerification => 'Invia e-mail di verifica';

  @override
  String get profileSignIn => 'Accedi';

  @override
  String get profileSignOut => 'Esci';

  @override
  String get profileTitle => 'Profilo e impostazioni';

  @override
  String get profileUpToDate => 'Hai già l\'ultima versione.';

  @override
  String get profileUpdateCheckFailed =>
      'Impossibile verificare gli aggiornamenti. Riprova più tardi.';

  @override
  String profileValidUntil(String date) {
    return 'Validità: $date';
  }

  @override
  String get profileVerificationSent => 'E-mail di verifica inviata.';

  @override
  String get profileVipActive => 'Accesso VIP attivo';

  @override
  String get profileYourAccount => 'Il tuo account QuantFut';

  @override
  String get propStatAssists => 'assist';

  @override
  String get propStatPoints => 'punti';

  @override
  String get propStatRebounds => 'rimbalzi';

  @override
  String get propStatThrees => 'triple';

  @override
  String get propsEmptyFilter => 'Nessun prop disponible in questa categoria.';

  @override
  String get propsFilterAssists => 'ASSIST';

  @override
  String get propsFilterPoints => 'PUNTI';

  @override
  String get propsFilterRebounds => 'RIMBALZI';

  @override
  String get propsFilterThrees => 'TRIPLE';

  @override
  String propsLastFive(int count) {
    return '$count degli ultimi 5';
  }

  @override
  String get pushAskBody =>
      'Il pronostico gratuito al mattino, la multipla, la Scala e i risultati. Massimo 7 avvisi al giorno e nessuno di notte.';

  @override
  String get pushAskDenied =>
      'Il telefono non consente gli avvisi di QuantFut. Attivali nelle impostazioni del telefono.';

  @override
  String get pushAskDone =>
      'Avvisi attivati. Scegli quali in Profilo › Notifiche.';

  @override
  String get pushAskNo => 'Non ora';

  @override
  String get pushAskTitle => 'Vuoi un avviso al giorno?';

  @override
  String get pushAskYes => 'Sì, avvisami';

  @override
  String get pushKindCoins => 'Ricordami di segnare la presenza (monete)';

  @override
  String get pushKindFree => 'Pronostico gratuito del giorno';

  @override
  String get pushKindKickoff => 'Inizia una partita che hai sbloccato';

  @override
  String get pushKindLadder => 'Sfida Scala';

  @override
  String get pushKindParley => 'Multipla del giorno';

  @override
  String get pushKindResults => 'Risultati del giorno';

  @override
  String get pushKindVip => 'Pronostici VIP pronti';

  @override
  String get pushKindsTitle => 'Cosa vuoi ricevere';

  @override
  String get pushProfileValue => 'Per tipo e sport';

  @override
  String get pushQuietNote =>
      'Massimo 7 avvisi al giorno. Nessuno tra le 22:00 e le 08:00.';

  @override
  String get pushSportsTitle => 'Di quali sport';

  @override
  String quoteBookAt(String book, String time) {
    return '$book · $time';
  }

  @override
  String get quoteNone => 'Nessuna quota';

  @override
  String get quoteReference =>
      'Quota di riferimento della rilevazione usata al sigillo del pronostico';

  @override
  String get radarAttack => 'ATTACCO';

  @override
  String get radarCreation => 'CREAZIONE';

  @override
  String get radarDefense => 'DIFESA';

  @override
  String get radarFinishing => 'TIRO';

  @override
  String resultLabel(String score) {
    return 'Risultato: $score';
  }

  @override
  String get rewardsAttendanceSub =>
      'Una volta al giorno · si azzera alle 00:00 UTC';

  @override
  String get rewardsAttendanceTitle => 'Presenza giornaliera';

  @override
  String get rewardsAvailable => 'Disponibile';

  @override
  String get rewardsCheckIn => 'Segna la presenza';

  @override
  String get rewardsCheckInNote =>
      'Una volta al giorno UTC. Se salti un giorno, la serie ricomincia.';

  @override
  String rewardsChipRate(Object cost) {
    return '$cost monete = 1 pronostico';
  }

  @override
  String rewardsChipStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: 'Serie di $days giorni',
      one: 'Serie di 1 giorno',
    );
    return '$_temp0';
  }

  @override
  String rewardsClaimCta(Object coins) {
    return 'Segna la presenza · +$coins';
  }

  @override
  String rewardsClaimed(Object coins) {
    return '+$coins monete';
  }

  @override
  String get rewardsClaimedToday => 'Riscattata oggi';

  @override
  String get rewardsCodeCopied => 'Codice copiato.';

  @override
  String get rewardsCodeRegistered => 'Codice invito registrato.';

  @override
  String rewardsComingSoon(String names) {
    return 'Prossimamente: $names';
  }

  @override
  String get rewardsCopy => 'Copia';

  @override
  String rewardsCopyCode(Object code) {
    return 'Copia il mio codice · $code';
  }

  @override
  String rewardsDay(int number) {
    return 'Giorno $number';
  }

  @override
  String get rewardsDebt => 'Saldo in sospeso per ricompense annullate.';

  @override
  String get rewardsEarnTitle => 'Guadagna monete oggi';

  @override
  String get rewardsEnough => 'Hai monete per uno sblocco.';

  @override
  String get rewardsGo => 'Vai';

  @override
  String rewardsInviteChip(Object coins) {
    return '+$coins per te';
  }

  @override
  String rewardsInviteCondition(Object min) {
    return 'Dopo aver verificato l\'e-mail e completato $min monete in offerte confermate.';
  }

  @override
  String rewardsInviteFriend(Object coins) {
    return 'Il tuo amico riceve +$coins registrando il tuo codice';
  }

  @override
  String rewardsInviteReward(Object referrer, Object invitee) {
    return 'Tu +$referrer · Il tuo amico +$invitee monete';
  }

  @override
  String get rewardsInviteTitle => 'Invita i tuoi amici';

  @override
  String get rewardsInviterCode => 'Codice di chi ti ha invitato';

  @override
  String get rewardsLedgerBalance => 'Saldo';

  @override
  String get rewardsLedgerEarlier => 'Precedenti';

  @override
  String get rewardsLedgerEarned => 'Guadagnate';

  @override
  String get rewardsLedgerEmpty => 'Non ci sono ancora movimenti.';

  @override
  String get rewardsLedgerLess => 'Mostra meno';

  @override
  String get rewardsLedgerMore => 'Mostra altro';

  @override
  String get rewardsLedgerSpent => 'Spese';

  @override
  String get rewardsLedgerTitle => 'I miei movimenti';

  @override
  String rewardsMissing(int missing) {
    String _temp0 = intl.Intl.pluralLogic(
      missing,
      locale: localeName,
      other: 'Mancano $missing monete per il prossimo sblocco.',
      one: 'Manca $missing moneta per il prossimo sblocco.',
    );
    return '$_temp0';
  }

  @override
  String get rewardsMissingUnknown =>
      'Mancano — monete per il prossimo sblocco.';

  @override
  String get rewardsMyCoins => 'Le mie monete';

  @override
  String rewardsNextIn(String time) {
    return 'Prossima presenza tra $time';
  }

  @override
  String get rewardsOfferAvailable =>
      'Offerte in base al tuo paese e dispositivo';

  @override
  String get rewardsOfferPending => 'In attesa di attivazione';

  @override
  String get rewardsOffersConfig =>
      'Questo fornitore non è ancora pronto. Riprova più tardi.';

  @override
  String get rewardsOffersCta => 'Vedi le offerte';

  @override
  String get rewardsOffersLead => 'Completa le offerte e ricevi monete.';

  @override
  String get rewardsOffersLoadFailed =>
      'Impossibile aprire le offerte. Controlla la connessione e riprova.';

  @override
  String get rewardsOffersTimeout =>
      'Il caricamento delle offerte ha richiesto troppo tempo. Riprova.';

  @override
  String get rewardsOffersTitle => 'Offerte per guadagnare monete';

  @override
  String get rewardsOffersUnavailable =>
      'Nessuna offerta disponibile al momento. Riprova più tardi.';

  @override
  String get rewardsOperationDone => 'Operazione confermata.';

  @override
  String get rewardsPaste => 'Incolla codice';

  @override
  String get rewardsPasteEmpty =>
      'Non c\'è nessun codice invito negli appunti.';

  @override
  String rewardsReferralStats(Object registered, Object qualified) {
    return '$registered registrati · $qualified convalidati';
  }

  @override
  String get rewardsRefreshBalance => 'Aggiorna il saldo';

  @override
  String get rewardsRegisterCode => 'Registra il codice';

  @override
  String get rewardsShare => 'Condividi il mio codice';

  @override
  String rewardsShareMessage(String code, String link) {
    return 'Usa il mio codice invito $code in QuantFut: in Coins scrivilo in «Codice di chi ti ha invitato». Tutto spiegato qui: $link';
  }

  @override
  String get rewardsSignIn => 'Accedi';

  @override
  String get rewardsSignInHint =>
      'Accedi da Profilo per salvare il saldo, segnare la presenza e usare un codice invito.';

  @override
  String rewardsStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days giorni',
      one: '$days giorno',
    );
    return 'Serie di presenze · $_temp0';
  }

  @override
  String get rewardsTermsTitle => 'Regole e condizioni';

  @override
  String rewardsUnlockFor(Object cost) {
    return 'Sblocca un pronostico per $cost monete';
  }

  @override
  String rewardsUnlocksAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Hai monete per $count sblocchi.',
      one: 'Hai monete per 1 sblocco.',
    );
    return '$_temp0';
  }

  @override
  String get sealLabel => 'SIGILLO';

  @override
  String get sealPublished => 'PUBBLICATO';

  @override
  String get sealVerified => 'VERIFICATO';

  @override
  String get selBttsNo => 'Non segnano entrambe';

  @override
  String get selBttsYes => 'Segnano entrambe';

  @override
  String selCards(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Più di $line cartellini',
      'other': 'Meno di $line cartellini',
    });
    return '$_temp0';
  }

  @override
  String selCorners(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Più di $line corner',
      'other': 'Meno di $line corner',
    });
    return '$_temp0';
  }

  @override
  String selCornersTeam(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Più di $line corner di $team',
      'other': 'Meno di $line corner di $team',
    });
    return '$_temp0';
  }

  @override
  String selDrawNoBet(String team) {
    return '$team vince (il pareggio rimborsa)';
  }

  @override
  String selEitherNoDraw(String home, String away) {
    return '$home o $away (senza pareggio)';
  }

  @override
  String selGamesHandicap(String team, String line) {
    return '$team $line game';
  }

  @override
  String selGamesOver(String line) {
    return 'Più di $line game';
  }

  @override
  String selGamesUnder(String line) {
    return 'Meno di $line game';
  }

  @override
  String selGoals(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Più di $line gol',
      'other': 'Meno di $line gol',
    });
    return '$_temp0';
  }

  @override
  String selHandicapLong(String team, String line) {
    return '$team $line (handicap asiatico)';
  }

  @override
  String selHandicapShort(String team, String line) {
    return '$team $line';
  }

  @override
  String selHomeWins(String team) {
    return 'Vince $team';
  }

  @override
  String get selHtBttsNo => 'Non segnano entrambe nel 1T';

  @override
  String get selHtGoalYes => 'Ci sarà un gol nel 1T';

  @override
  String selPlayerOver(String player, String line, String stat) {
    return '$player: più di $line $stat';
  }

  @override
  String selPlayerUnder(String player, String line, String stat) {
    return '$player: meno di $line $stat';
  }

  @override
  String selPointsOver(String line) {
    return 'Più di $line punti';
  }

  @override
  String selPointsUnder(String line) {
    return 'Meno di $line punti';
  }

  @override
  String selSpreadPoints(String team, String line) {
    return '$team $line punti';
  }

  @override
  String selTeamGoalsLine(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Più di $line gol di $team',
      'other': 'Meno di $line gol di $team',
    });
    return '$_temp0';
  }

  @override
  String selTeamOrDraw(String team) {
    return '$team o pareggio';
  }

  @override
  String selTeamScores(String team) {
    return 'Segna $team';
  }

  @override
  String selWinToNil(String team) {
    return '$team vince senza subire gol';
  }

  @override
  String sfCounts(int open, int resolved) {
    return 'Aperti $open · Risolti $resolved';
  }

  @override
  String get sfNbaGameTotal => 'Totale punti della partita';

  @override
  String get sfNbaHandicap => 'Handicap della partita';

  @override
  String get sfNbaPlayerAssists => 'Assist del giocatore';

  @override
  String get sfNbaPlayerPoints => 'Punti del giocatore';

  @override
  String get sfNbaPlayerRebounds => 'Rimbalzi del giocatore';

  @override
  String get sfNbaPlayerThrees => 'Triple del giocatore';

  @override
  String get sfNbaTeamPoints => 'Punti per squadra';

  @override
  String get sfRangeNote => 'Pronostici con probabilità dal 60% al 95%';

  @override
  String get sfTennisGamesHandicap => 'Handicap di game';

  @override
  String get sfTennisGamesTotal => 'Totale game';

  @override
  String get sfTennisSetWinner => 'Vincitore del set';

  @override
  String get sfTennisSetsHandicap => 'Handicap di set';

  @override
  String get sfTennisSetsTotal => 'Totale set';

  @override
  String get sfTennisTiebreak => 'Tie-break';

  @override
  String get shellNeedCoinsBody =>
      'Guadagna monete con la presenza giornaliera e le offerte per sbloccare questo pronostico.';

  @override
  String get shellNeedCoinsCta => 'Guadagna monete';

  @override
  String get shellNeedCoinsTitle => 'Ti mancano delle monete';

  @override
  String get shellNewAlert => 'Nuovo avviso di QuantFut';

  @override
  String get shellSignInForCoins =>
      'Accedi da Profilo per usare le tue monete.';

  @override
  String shellUnlockAction(Object cost) {
    return 'Sblocca · $cost';
  }

  @override
  String shellUnlockBody(Object cost) {
    return 'Verranno scalate $cost monete dal tuo saldo. L\'accesso riguarda questo pronostico.';
  }

  @override
  String get shellUnlockTitle => 'Sblocca il pronostico';

  @override
  String get shellView => 'Vedi';

  @override
  String get splashTagline => 'CALCIO · NBA · STATISTICA';

  @override
  String get sportAlertsNone => 'Nessun avviso per questa partita.';

  @override
  String get sportAvailApplied => 'Report infortuni applicato';

  @override
  String sportAvailListed(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count giocatori nel report',
      one: '$count giocatore nel report',
    );
    return '$_temp0';
  }

  @override
  String sportAvailMissingMinutes(String team, String minutes) {
    return '$team: $minutes min di assenze';
  }

  @override
  String sportAvailNotSubmitted(String team) {
    return '$team non ha inviato il report';
  }

  @override
  String get sportAvailPending => 'Report infortuni in attesa';

  @override
  String get sportBeta => 'Beta';

  @override
  String get sportDetailError =>
      'Impossibile caricare i dettagli della partita.';

  @override
  String get sportFamilyOthers => 'Altri';

  @override
  String get sportFeaturedVip => 'Pronostico in evidenza riservato ai VIP';

  @override
  String get sportFootball => 'Calcio';

  @override
  String sportH2hRecord(String home, String away, int homeWins, int awayWins) {
    return '$home $homeWins – $awayWins $away';
  }

  @override
  String sportHitWindow(int n) {
    return 'Sugli ultimi $n risolti';
  }

  @override
  String get sportMore => 'Altro';

  @override
  String get sportNba => 'NBA';

  @override
  String get sportNoticeMore => 'Scopri di più';

  @override
  String sportPhotoCredit(String name, String author, String license) {
    return 'Foto di $name: $author · $license';
  }

  @override
  String get sportSelectorLabel => 'Sport';

  @override
  String get sportStatAge => 'Età';

  @override
  String get sportStatAway => 'In trasferta';

  @override
  String get sportStatBackToBack => 'Gioca due giorni di fila';

  @override
  String get sportStatCareer => 'Carriera';

  @override
  String get sportStatFormIndex => 'Indice di forma';

  @override
  String get sportStatHome => 'In casa';

  @override
  String get sportStatLast6 => 'Ultime 6';

  @override
  String get sportStatPointsAgainst => 'Punti subiti';

  @override
  String get sportStatPointsFor => 'Punti fatti';

  @override
  String get sportStatRank => 'Ranking';

  @override
  String get sportStatRest => 'Giorni di riposo';

  @override
  String get sportStatSeason => 'Stagione';

  @override
  String get sportStatStanding => 'Posizione';

  @override
  String get sportStatStreak => 'Serie';

  @override
  String get sportStatSurface => 'Su questa superficie';

  @override
  String get sportStatsUnavailable =>
      'Non ci sono ancora statistiche per questa partita.';

  @override
  String get sportSurfaceClay => 'Terra rossa';

  @override
  String get sportSurfaceGrass => 'Erba';

  @override
  String get sportSurfaceHard => 'Cemento';

  @override
  String get sportTennis => 'Tennis';

  @override
  String get sportVipBadge => 'VIP';

  @override
  String get sportVipCall => 'Scopri i piani per vedere più analisi.';

  @override
  String sportVipMarkets(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Altri $count mercati con VIP',
      one: '1 altro mercato con VIP',
    );
    return '$_temp0';
  }

  @override
  String get startupFailed => 'Impossibile avviare QuantFut. Riprova.';

  @override
  String get startupLoading => 'Avvio di QuantFut';

  @override
  String statAveragesNote(Object homeN, Object awayN) {
    return 'Medie di $homeN partite della squadra di casa e $awayN di quella ospite. La copertura di tiri, corner e xG può essere parziale.';
  }

  @override
  String get statBestAway => 'Miglior vittoria in trasferta';

  @override
  String get statBestHome => 'Miglior vittoria in casa';

  @override
  String get statCleanSheet => 'Porta inviolata';

  @override
  String get statCompareNote =>
      'Le barre confrontano i valori registrati; non rappresentano probabilità di vittoria. Meno gol subiti è meglio.';

  @override
  String get statCompareTitle => 'Confronto tra squadre';

  @override
  String get statDrawStreak => 'Serie di pareggi';

  @override
  String get statFormLegend =>
      'V: vittoria · P: pareggio · S: sconfitta. Più recente a sinistra.';

  @override
  String get statFormNA => 'Forma non disponibile.';

  @override
  String get statFormTitle => 'Forma delle squadre';

  @override
  String get statGoalsAgainst => 'Gol subiti';

  @override
  String get statGoalsAvgNote =>
      'Gol fatti per partita; non è la proiezione dei gol del modello.';

  @override
  String get statGoalsAvgTitle => 'MEDIA STORICA DEI GOL';

  @override
  String get statGoalsFor => 'Gol fatti';

  @override
  String statH2hSummary(
    Object n,
    Object home,
    Object homeWins,
    Object away,
    Object awayWins,
    Object draws,
  ) {
    return 'In $n scontri registrati: $home ha vinto $homeWins, $away ha vinto $awayWins e ci sono stati $draws pareggi.';
  }

  @override
  String get statH2hTitle => 'Testa a testa';

  @override
  String statLastMatches(int count) {
    return 'Ultime $count partite registrate';
  }

  @override
  String get statMinutesNA =>
      'La distribuzione per minuti non è disponibile per questa partita.';

  @override
  String get statMinutesTitle => 'Gol per minuto';

  @override
  String get statNeedsAccess =>
      'Il pronostico di questa partita richiede l\'accesso VIP o uno sblocco con monete.';

  @override
  String get statOnTargetShort => 'In porta';

  @override
  String get statOver25 => 'Più di 2,5 gol';

  @override
  String statPickProbOdds(String percent, String odds) {
    return 'Probabilità $percent · Quota @ $odds';
  }

  @override
  String statPlayed(Object played) {
    return '$played partite';
  }

  @override
  String statPoints(Object points) {
    return '$points punti';
  }

  @override
  String get statPoissonNA =>
      'La distribuzione di Poisson e i risultati probabili non sono ancora disponibili nei dati di questa partita.';

  @override
  String get statPoissonTitle => 'Distribuzione dei gol di Poisson';

  @override
  String statPosition(Object position) {
    return 'Posizione $position';
  }

  @override
  String get statProbNA => 'Probabilità del modello non ancora disponibili.';

  @override
  String get statProbTitle => 'PROBABILITÀ DI VITTORIA · 1X2';

  @override
  String get statPublishedPick => 'PRONOSTICO PUBBLICATO';

  @override
  String get statRadarNeeds =>
      'Il confronto grafico richiede almeno tre metriche disponibili per entrambe le squadre.';

  @override
  String get statRadarNote =>
      'Scala relativa per asse. Un\'area maggiore non implica una maggiore probabilità di vincere.';

  @override
  String get statResDraw => 'P';

  @override
  String get statResLoss => 'S';

  @override
  String get statResWin => 'V';

  @override
  String statResultsAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count risultati disponibili',
      one: '$count risultato disponibile',
    );
    return '$_temp0';
  }

  @override
  String get statSeasonTitle => 'Stagione e risultati recenti';

  @override
  String get statShots => 'Tiri';

  @override
  String get statShotsOnTarget => 'Tiri in porta';

  @override
  String get statStandingNA => 'Classifica non disponibile.';

  @override
  String get statSummaryTitle => 'Riepilogo del pronostico';

  @override
  String get statTeamStatsTitle => 'Statistiche della squadra';

  @override
  String get statWinStreak => 'Serie di vittorie';

  @override
  String get statXgHistoric => 'xG storico';

  @override
  String get streamHighProb => 'Alta probabilità';

  @override
  String get streamLadder => 'Sfida Scala';

  @override
  String get streamParley => 'Multipla';

  @override
  String tenAgeYears(int age, String country) {
    return '$age ANNI · $country';
  }

  @override
  String get tenFormIndex => 'INDICE DI FORMA';

  @override
  String get tenFormKicker => '// ULTIME PARTITE';

  @override
  String tenGapLeader(String player, int diff, String circuit) {
    return '$player è $diff posizioni avanti nel ranking $circuit.';
  }

  @override
  String tenGapTied(String playerA, String playerB, String circuit) {
    return '$playerA e $playerB occupano la stessa posizione nel ranking $circuit.';
  }

  @override
  String get tenH2hFirstDuel => 'PRIMO DUELLO';

  @override
  String tenH2hFirstDuelDesc(String surface) {
    return 'Non si sono mai affrontati. Senza precedenti diretti, il modello si basa sullo stato di forma e sul rendimento su $surface.';
  }

  @override
  String tenLastMatchesCount(int count) {
    return 'ULTIMI $count';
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
    return 'Con $line1 game il modello dà il $p1%; con $line2, il $p2%: prevede un match di circa $expected game.';
  }

  @override
  String get tenModelGamesExpectedLabel => 'GAME ATTESI';

  @override
  String tenModelGamesExpectedSimple(String expected) {
    return 'Il modello prevede un match di circa $expected game.';
  }

  @override
  String tenModelHandicap(String player) {
    return 'HANDICAP GAME · $player';
  }

  @override
  String tenModelIn2Sets(int pct) {
    return '$pct% in 2 set';
  }

  @override
  String tenModelIn3Sets(int pct) {
    return '$pct% in 3 set';
  }

  @override
  String get tenModelKicker => '// COSA PREVEDE IL MODELLO';

  @override
  String get tenModelMatchDuration => 'DURATA DEL MATCH';

  @override
  String get tenModelSet1 => 'SET 1';

  @override
  String get tenModelSet2 => 'SET 2';

  @override
  String get tenModelSet3 => 'SET 3';

  @override
  String get tenModelSet3Footnote =>
      'Il 3° set si gioca solo in caso di parità 1–1.';

  @override
  String get tenModelSets => 'SET';

  @override
  String get tenModelTiebreak => 'CI SARÀ TIE-BREAK';

  @override
  String get tenModelTitle => 'MODELLO';

  @override
  String get tenModelTotalGames => 'GIOCHI TOTALI · PROBABILITÀ DI «OVER»';

  @override
  String tenModelWinsEachSet(String player) {
    return '$player VINCE OGNI SET';
  }

  @override
  String get tenNavModel => 'Modello';

  @override
  String get tenNavProb => 'Probabilità';

  @override
  String get tenNavSurface => 'Superficie';

  @override
  String get tenNoStats => 'Statistiche di tennis non disponibili';

  @override
  String tenRankNumber(int rank) {
    return 'N. $rank';
  }

  @override
  String tenRankPts(String rank, String pts) {
    return '$rank · $pts pts';
  }

  @override
  String get tenRoundFinal => 'Finale';

  @override
  String get tenRoundQ16 => 'Sedicesimi';

  @override
  String get tenRoundQualFinal => 'Finale qualificazioni';

  @override
  String get tenRoundQuarterfinals => 'Quarti';

  @override
  String get tenRoundR128 => 'Sessantaquattresimi';

  @override
  String get tenRoundR16 => 'Ottavi';

  @override
  String get tenRoundR32 => 'Sedicesimi';

  @override
  String get tenRoundR64 => 'Trentaduesimi';

  @override
  String get tenRoundSemifinals => 'Semifinale';

  @override
  String tenSurfaceCareer(String surface) {
    return '$surface · CARRIERA';
  }

  @override
  String get tenSurfaceClay => 'TERRA ROSSA';

  @override
  String get tenSurfaceGrass => 'ERBA';

  @override
  String get tenSurfaceHard => 'CEMENTO';

  @override
  String get tenSurfaceKicker => '// RENDIMENTO PER SUPERFICIE';

  @override
  String tenSurfaceSeason(String surface) {
    return '$surface · QUESTA STAGIONE';
  }

  @override
  String get tenSurfaceTitle => 'SUPERFICIE';

  @override
  String get tenSurfaceToday => 'OGGI';

  @override
  String tenThreeSets(int pct) {
    return '$pct% a 3 set';
  }

  @override
  String tenTiebreakPct(int pct) {
    return '$pct% con tie-break';
  }

  @override
  String get tenWinProbTitle => 'PROBABILITÀ DI VITTORIA';

  @override
  String get tileAllSurfaces => 'tutte le superfici';

  @override
  String get tileAttackDefense => 'Attacco contro difesa avversaria';

  @override
  String get tileAttackDefenseCaption =>
      'Punti della squadra e punti subiti dall\'avversario';

  @override
  String get tileBreak => 'Break ottenuti';

  @override
  String get tileBtts => 'Entrambe segnano';

  @override
  String get tileBttsCaption => 'Partite con entrambe a segno: casa · ospite';

  @override
  String get tileConcedes => 'Gol subiti dall\'avversario';

  @override
  String get tileDraws => 'Pareggi';

  @override
  String tileDrawsCaption(String league) {
    return 'In casa e fuori · campionato $league %';
  }

  @override
  String tileFairOdds(String value) {
    return 'Quota giusta $value';
  }

  @override
  String get tileFavorite => 'Favorito 1X2';

  @override
  String tileFavoriteLead(String team, int pts) {
    return '$team · +$pts pt';
  }

  @override
  String get tileFavoriteNA => 'Probabilità non disponibili';

  @override
  String get tileFormCaption => 'Punti: casa · ospite';

  @override
  String tileFormLabel(int n) {
    return 'Forma (ultime $n)';
  }

  @override
  String get tileGoalsMatch => 'Gol a partita';

  @override
  String get tileGoalsMatchCaption =>
      'Totali nelle loro partite: casa · ospite';

  @override
  String get tileGoalsNA => 'Storico insufficiente';

  @override
  String get tileGoalsTrend => 'Tendenza gol';

  @override
  String get tileH2h => 'Scontri diretti';

  @override
  String get tileH2hTotal => 'Totale medio degli scontri';

  @override
  String get tileHold => 'Giochi di servizio vinti';

  @override
  String get tileHomeAway => 'Vittorie casa / fuori';

  @override
  String tileMatchesCount(int n) {
    return '$n partite';
  }

  @override
  String get tileOut => 'Assenze confermate';

  @override
  String get tileOutCaption => 'Giocatori fuori: casa · ospite';

  @override
  String get tileOver25Model => 'Più di 2,5 secondo il modello';

  @override
  String get tileOver25Recent => 'Più di 2,5 nelle ultime partite';

  @override
  String get tilePace => 'Ritmo previsto';

  @override
  String get tilePaceCaption => 'Possessi attesi nella partita';

  @override
  String get tilePerMatch => 'A partita';

  @override
  String get tilePointDiff => 'Differenza punti a partita';

  @override
  String get tilePointDiffCaption => 'Punti fatti meno subiti: casa · ospite';

  @override
  String get tilePointsFor => 'Punti a partita';

  @override
  String get tilePointsForCaption =>
      'Segnati in questa stagione: casa · ospite';

  @override
  String get tileProbability => 'Probabilità';

  @override
  String get tileProjMargin => 'Margine previsto';

  @override
  String get tileProjTeamPoints => 'Punti previsti';

  @override
  String get tileProjTotal => 'Totale previsto';

  @override
  String get tileRank => 'Ranking';

  @override
  String get tileRecordCaption => 'Bilancio: casa · ospite';

  @override
  String get tileRest => 'Riposo';

  @override
  String get tileRestCaption => 'Giorni di riposo: casa · ospite';

  @override
  String get tileScores => 'Partite con gol';

  @override
  String get tileScoresCaption => 'Della squadra, nelle ultime partite';

  @override
  String get tileSplitCaption => 'Squadra di casa in casa · ospite fuori';

  @override
  String get tileSurfaceWins => 'Vittorie su questa superficie';

  @override
  String get tileThreeSets => 'Partite al terzo set';

  @override
  String get tileTrendCaption => 'Partite con più di 2,5 gol: casa · ospite';

  @override
  String get tileXg => 'xG previsto';

  @override
  String tileXgCaption(String home, String away) {
    return '$home casa · $away ospite';
  }

  @override
  String get tileXgNA => 'Disponibile nei mercati dei gol';

  @override
  String get tileXgd => 'Diff. xG';

  @override
  String get tileXgdCaption => 'A partita: casa · ospite';

  @override
  String get titleAsianHandicap => 'Handicap asiatico';

  @override
  String get titleDrawNoBet => 'Pareggio rimborsato';

  @override
  String titleTeamGoals(String team) {
    return 'Gol di $team';
  }

  @override
  String get titleTotalCards => 'Cartellini totali';

  @override
  String get titleTotalCorners => 'Corner totali';

  @override
  String get titleTotalGoals => 'Gol totali';

  @override
  String get titleWinner => 'Vincitore della partita';

  @override
  String get tooltipVip => 'VIP';

  @override
  String get tourBack => 'Indietro';

  @override
  String get tourClose => 'Chiudi il tour';

  @override
  String get tourCoinsBody =>
      'Guadagni monete con la presenza giornaliera, le offerte e gli inviti, e le scambi con pronostici bloccati.';

  @override
  String get tourCoinsLead => 'Per sbloccare i pronostici con lucchetto';

  @override
  String get tourCoinsTitle => 'Le tue monete';

  @override
  String get tourFinish => 'Fine';

  @override
  String get tourMarketsBody =>
      'Apri una partita per vedere la probabilità di ogni mercato, accanto alla quota di riferimento quando c\'è.';

  @override
  String get tourMarketsLead => 'Partita per partita';

  @override
  String get tourMarketsTitle => 'Tutti i mercati';

  @override
  String get tourMenu => 'Tour dell\'app';

  @override
  String get tourMenuBody =>
      'Qui trovi la guida ai pronostici, I miei sport e questo tour, se vuoi ripeterlo.';

  @override
  String get tourMenuLead => 'Guida e aiuto';

  @override
  String get tourMenuSub => 'Rivedi dove si trova ogni cosa';

  @override
  String get tourMenuTitle => 'Menu';

  @override
  String get tourNext => 'Avanti';

  @override
  String get tourPicksBody =>
      'Ogni pronostico mostra la probabilità del modello: un 80% dovrebbe avverarsi circa 8 volte su 10, non sempre. Viene sigillato prima della partita.';

  @override
  String get tourPicksLead => 'Alta probabilità, multipla e scala';

  @override
  String get tourPicksTitle => 'Pronostici del giorno';

  @override
  String get tourProfileBody =>
      'Accedi o crea il tuo account, e cambia lingua, notifiche e I miei sport.';

  @override
  String get tourProfileLead => 'Account e preferenze';

  @override
  String get tourProfileTitle => 'Il tuo profilo';

  @override
  String get tourSkip => 'Salta';

  @override
  String get tourSportBody =>
      'Tocca uno sport e tutta l\'app passa a quello sport. In Profilo, nella sezione I miei sport, scegli quali vedere e in che ordine.';

  @override
  String get tourSportLead => 'Calcio, NBA e tennis';

  @override
  String get tourSportTag => 'Sport';

  @override
  String get tourSportTitle => 'Scegli lo sport';

  @override
  String get tourStart => 'Inizia';

  @override
  String tourStepOf(int current, int total) {
    return 'Passo $current di $total';
  }

  @override
  String get tourVipBody =>
      'Con il VIP vedi tutti i pronostici e i mercati senza lucchetto.';

  @override
  String get tourVipLead => 'Tutto sbloccato';

  @override
  String get tourVipTitle => 'Accesso VIP';

  @override
  String get tourWelcomeBody =>
      'Ti mostriamo dove si trova ogni cosa e come leggere un pronostico. Puoi ripetere questo tour quando vuoi dal menu.';

  @override
  String get tourWelcomeLead => 'L\'app in un minuto';

  @override
  String get tourWelcomeTag => 'Benvenuto';

  @override
  String get tourWelcomeTitle => 'Benvenuto in QuantFut';

  @override
  String unlockActionCost(int cost) {
    return 'SBLOCCA · $cost MONETE';
  }

  @override
  String get unlockBalanceHeader => 'IL TUO SALDO';

  @override
  String get unlockBullet1 => 'Il pronostico, la sua probabilità e la quota';

  @override
  String get unlockBullet2 => 'Analisi, testa a testa e avvisi della partita';

  @override
  String get unlockBullet3 => 'Rimane sbloccato per questa partita';

  @override
  String get unlockCoinsUnit => 'MONETE';

  @override
  String get unlockCostHeader => 'COSTO';

  @override
  String unlockEarnAction(int count) {
    return 'GUADAGNA $count MONETE';
  }

  @override
  String get unlockFooterTerms =>
      'Le monete si guadagnano dentro l\'app. Nessun addebito di denaro.';

  @override
  String get unlockMissingSub =>
      'Guadagna monete in pochi minuti o passa a VIP';

  @override
  String unlockMissingTitle(int count) {
    return 'TI MANCANO $count MONETE';
  }

  @override
  String unlockNeedHave(int need, int have) {
    return 'Servono $need · hai $have';
  }

  @override
  String unlockRemainingCoins(int count) {
    return 'Ti rimarranno $count monete';
  }

  @override
  String get unlockSheetSub => 'Si apre all\'istante';

  @override
  String get unlockSheetTitle => 'SBLOCCA PRONOSTICO';

  @override
  String get unlockShortcutAttendance => 'PRESENZA';

  @override
  String get unlockShortcutOffers => 'OFFERTE';

  @override
  String get unlockShortcutVideo => 'GUARDA UN VIDEO';

  @override
  String get unlockVipSubNoPrice => 'Senza spendere monete';

  @override
  String unlockVipSubPrice(String price) {
    return 'Senza spendere monete · da $price al mese';
  }

  @override
  String get unlockVipTitle => 'O sblocca tutto con VIP';

  @override
  String get updateLater => 'Più tardi';

  @override
  String get updateNow => 'Aggiorna ora';

  @override
  String get updateOptional => 'È disponibile una nuova versione di QuantFut.';

  @override
  String get updateRequired => 'Aggiorna QuantFut per continuare.';

  @override
  String get updateRequiredTitle => 'Aggiorna per continuare';

  @override
  String get updateStoreError => 'Impossibile aprire lo store. Riprova.';

  @override
  String get updateTitle => 'Aggiornamento disponibile';

  @override
  String get updateVersion => 'VERSIONE';

  @override
  String get vip7Days => '7 GIORNI';

  @override
  String get vipAccessButton => 'Accesso VIP';

  @override
  String get vipActivate => 'Attiva l\'accesso VIP';

  @override
  String get vipActive => 'Il tuo accesso VIP è attivo.';

  @override
  String get vipBadge => '✦  ACCESSO VIP';

  @override
  String get vipBenefit1Body =>
      'Ogni pronostico viene sigillato prima della partita';

  @override
  String get vipBenefit1Title => 'Storico verificabile';

  @override
  String vipBenefit2Body(int min, int max) {
    return 'Tutti i pronostici da $min a $max%, senza quota gratuita';
  }

  @override
  String get vipBenefit2Title => 'Alta probabilità completa';

  @override
  String get vipBenefit3Body => 'Tutti i gradini in sospeso, non solo uno';

  @override
  String get vipBenefit3Title => 'Sfida Scala completa';

  @override
  String get vipBenefit4Body =>
      'Quota pubblicata, probabilità e xG di ogni pronostico';

  @override
  String get vipBenefit4Title => 'Quote e analisi della partita';

  @override
  String get vipBenefitAlertsSub => 'Assenze e dubbi prima della partita';

  @override
  String get vipBenefitAlertsTitle => 'Analisi, H2H e avvisi';

  @override
  String get vipBenefitAllPicksSub =>
      'Senza spendere monete, in tutti e tre gli sport';

  @override
  String get vipBenefitAllPicksTitle => 'Tutti i pronostici del giorno';

  @override
  String get vipBenefitCombosSub => 'Con probabilità congiunta e quota';

  @override
  String get vipBenefitCombosTitle => 'Scalata e Parley completi';

  @override
  String get vipBenefitPropsSub => 'Probabilità, quota e bookmaker';

  @override
  String get vipBenefitPropsTitle => 'Props giocatori NBA';

  @override
  String get vipBenefitSportsBody =>
      'Gli stessi sigilli e lo stesso storico, senza abbonamento';

  @override
  String get vipBenefitSportsTitle => 'NBA e tennis aperti a tutti';

  @override
  String get vipBestPrice => '★ MIGLIOR PREZZO';

  @override
  String get vipCancelAnytime => 'Annulla in qualsiasi momento';

  @override
  String get vipCheckAccess => 'Verifica il mio accesso';

  @override
  String get vipCheckSignIn =>
      'Accedi da Profilo per verificare il tuo accesso.';

  @override
  String get vipChoosePlan => 'SCEGLI IL TUO PIANO';

  @override
  String get vipCompareFreeHeader => 'GRATIS';

  @override
  String get vipCompareHide => 'NASCONDI CONFRONTO';

  @override
  String get vipCompareRow1Free => '10% del giorno';

  @override
  String get vipCompareRow1Label => 'Pronostici ad alta probabilità';

  @override
  String get vipCompareRow1Vip => 'Tutti';

  @override
  String get vipCompareRow2Free => 'Parziale';

  @override
  String get vipCompareRow2Label => 'Scalata e Parley';

  @override
  String get vipCompareRow2Vip => 'Completi';

  @override
  String get vipCompareRow3Label => 'Props giocatori NBA';

  @override
  String get vipCompareRow4Label => 'Analisi, H2H e avvisi';

  @override
  String get vipCompareRow5Label => 'Storico dei risultati';

  @override
  String get vipCompareRow6Free => '40 per pronostico';

  @override
  String get vipCompareRow6Label => 'Sblocco con monete';

  @override
  String get vipCompareRow6Vip => 'Non necessario';

  @override
  String get vipCompareToggle => 'VEDI GRATIS VS VIP';

  @override
  String get vipCompareVipHeader => 'VIP';

  @override
  String vipDays(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days giorni',
      one: '$days giorno',
    );
    return '$_temp0';
  }

  @override
  String get vipDisclaimer =>
      'I pronostici sono probabilità di un modello statistico: ogni partita può concludersi diversamente. Una probabilità non è una certezza.';

  @override
  String vipEquivMonth(String price) {
    return 'Equivale a $price al mese';
  }

  @override
  String vipEquivMonthDay(String month, String day) {
    return '$month al mese · $day al giorno';
  }

  @override
  String get vipFaq1A =>
      'Da Google Play › Pagamenti e abbonamenti (o Impostazioni › ID Apple su iOS). Il VIP resta attivo fino alla fine del periodo pagato.';

  @override
  String get vipFaq1Q => 'Come annullo?';

  @override
  String get vipFaq2A =>
      'No. Sono probabilità generate da un modello statistico; ogni partita può finire diversamente. Per questo lo storico è pubblico.';

  @override
  String get vipFaq2Q => 'I pronostici indovinano sempre?';

  @override
  String get vipFaq3A =>
      'Mostrano la quota pubblicata da un bookmaker come riferimento. Nell\'app non si scommette né si gestisce denaro.';

  @override
  String get vipFaq3Q => 'Mostrate quote o denaro?';

  @override
  String get vipFaq4A =>
      'Accedi con lo stesso account e tocca «Ripristina acquisti».';

  @override
  String get vipFaq4Q => 'Come uso il VIP su un altro dispositivo?';

  @override
  String get vipFaq5A =>
      'Quelli supportati dal tuo account Google Play o App Store: carta, saldo o addebito telefonico.';

  @override
  String get vipFaq5Q => 'Quali metodi di pagamento posso usare?';

  @override
  String get vipFaqTitle => 'DOMANDE FREQUENTI';

  @override
  String get vipFreeAccess => 'Il tuo account ha accesso gratuito.';

  @override
  String get vipGranted => 'Fatto! Il tuo accesso VIP è attivo.';

  @override
  String get vipHeaderTitle => 'ACCESSO VIP';

  @override
  String get vipHeroHighlight => 'SBLOCCATI.';

  @override
  String vipHeroSub(int count) {
    return '$count pronostici di calcio, NBA e tennis, ciascuno sigillato prima della partita.';
  }

  @override
  String get vipHeroSubGeneric =>
      'Pronostici di calcio, NBA e tennis, ciascuno sigillato prima della partita.';

  @override
  String get vipHeroTitle => 'TUTTI I PRONOSTICI DI OGGI, ';

  @override
  String get vipHistoryNote =>
      'Storico pubblico e sigillato; i campioni per mercato sono piccoli e un pronostico può sbagliare.';

  @override
  String get vipIntro =>
      'Sblocca i pronostici Alta probabilità e della Sfida Scala nel calcio finché il tuo abbonamento è attivo. NBA e tennis sono aperti a tutti.';

  @override
  String get vipLinked => '🔒  Il tuo accesso VIP è collegato al tuo account';

  @override
  String vipLostCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count errori',
      one: '1 errore',
    );
    return '$_temp0';
  }

  @override
  String get vipManage =>
      'Hai già Plus. Cambia o annulla il tuo piano nello store.';

  @override
  String vipMonthly(String amount) {
    return '≈ $amount/mese';
  }

  @override
  String vipMonths(int months) {
    String _temp0 = intl.Intl.pluralLogic(
      months,
      locale: localeName,
      other: '$months mesi',
      one: '$months mese',
    );
    return '$_temp0';
  }

  @override
  String get vipNoExpiry => 'Senza scadenza';

  @override
  String get vipPaymentRequired =>
      'La sottoscrizione richiede un canale di pagamento configurato.';

  @override
  String get vipPending =>
      'Pagamento in sospeso. Avrai accesso appena lo store lo conferma.';

  @override
  String get vipPerMonth => 'al mese';

  @override
  String vipPerMonths(int count) {
    return 'ogni $count mesi';
  }

  @override
  String get vipPerYear => 'all\'anno';

  @override
  String get vipPickLabel => 'Pronostico VIP';

  @override
  String get vipPlansSoon =>
      'I piani verranno mostrati quando saranno disponibili.';

  @override
  String get vipPricesNote => 'Prezzi dal catalogo del server.';

  @override
  String get vipPrivacyPolicy => 'Informativa sulla privacy';

  @override
  String get vipPurchasesPending =>
      'Acquisti in preparazione: dall\'app non viene ancora addebitato nulla.';

  @override
  String vipRenewalPhrase(String price, String period, String store) {
    return 'Si rinnova per $price $period. Annulla quando vuoi in $store › Abbonamenti.';
  }

  @override
  String get vipRestore => 'Ripristina acquisti';

  @override
  String vipSavingsBadge(int pct) {
    return 'RISPARMIA $pct%';
  }

  @override
  String get vipSealAppStore => 'PAGAMENTO VIA APP STORE';

  @override
  String get vipSealCancel => 'ANNULLA QUANDO VUOI';

  @override
  String get vipSealGooglePlay => 'PAGAMENTO VIA GOOGLE PLAY';

  @override
  String get vipSealSealed => 'SIGILLATO PRIMA DELLA PARTITA';

  @override
  String get vipSportsNote =>
      'Ogni pronostico è sigillato prima della partita. «—»: ancora nessun risultato per calcolarlo.';

  @override
  String get vipSportsTitle => 'Precisione registrata per sport';

  @override
  String vipStartCta(String plan, String price) {
    return 'INIZIA VIP $plan · $price';
  }

  @override
  String get vipStoreAppStore => 'App Store';

  @override
  String get vipStoreFailed =>
      'Impossibile confermare l\'acquisto. Riproveremo quando riaprirai l\'app.';

  @override
  String get vipStoreGooglePlay => 'Google Play';

  @override
  String get vipStoreTerms =>
      'Si rinnova automaticamente allo stesso prezzo finché non lo annulli nello store.';

  @override
  String get vipStoreUnavailable =>
      'Lo store non è disponibile su questo dispositivo.';

  @override
  String get vipSubscribe => 'Abbonati';

  @override
  String get vipVerifying => 'Verifica dell\'acquisto con lo store…';

  @override
  String get vipWhatYouUnlock => 'COSA SBLOCCHI';

  @override
  String vipWonCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count vincenti',
      one: '1 vincente',
    );
    return '$_temp0';
  }

  @override
  String get vipYesterday => 'IERI';

  @override
  String get welcome1Body =>
      'Scopri il lato statistico dello sport: partite, analisi e pronostici del progetto che già conosci sul web.';

  @override
  String get welcome1Title =>
      'Calcio, NBA e tennis,\ncon un\'altra prospettiva';

  @override
  String get welcome2Body =>
      'La forma recente, gli scontri diretti e le statistiche aiutano a capire cosa può succedere. Parti dai dati.';

  @override
  String get welcome2Title => 'Ogni partita,\ncon più contesto';

  @override
  String get welcome3Body =>
      'Gol, corner e handicap nel calcio, prop dei giocatori in NBA e game nel tennis. Scopri cosa misura ogni analisi prima di interpretare una selezione.';

  @override
  String get welcome3Title => 'Più mercati.\nPiù informazioni.';

  @override
  String get welcome4Body =>
      'Un pronostico si capisce anche dopo la partita. Lo storico permette di confrontare le stime con i risultati.';

  @override
  String get welcome4Title => 'I risultati,\nsott\'occhio';

  @override
  String get welcome5Body =>
      'Una probabilità non è una certezza. Esplora i contenuti, rivedi il contesto e forma il tuo giudizio.';

  @override
  String get welcome5Title => 'Tutto inizia\ndall\'informarsi';

  @override
  String welcomeGoTo(int number) {
    return 'Vai alla schermata di benvenuto $number';
  }

  @override
  String get welcomeHistoryMatch1 => 'Maiorca – Córdoba · Over 1,5';

  @override
  String get welcomeHistoryMatch2 => 'Fritz – Musetti · Vince Fritz';

  @override
  String get welcomeHistoryMatch3 => 'Heat – Lakers · Over 220,5';

  @override
  String get welcomeMarket1 => 'CALCI D\'ANGOLO';

  @override
  String get welcomeMarket2 => 'HANDICAP ASIATICO';

  @override
  String get welcomeMarket3 => 'DOPPIA CHANCE';

  @override
  String get welcomeMarket4 => 'PROP GIOCATORI NBA';

  @override
  String get welcomeMarket5 => 'GIOCHI TOTALI · TENNIS';

  @override
  String get welcomeMarket6 => 'ENTRAMBE SEGNANO';

  @override
  String get welcomeNext => 'Avanti';

  @override
  String welcomeScreenOf(int page, int total) {
    return 'Schermata $page di $total';
  }

  @override
  String get welcomeSkip => 'Salta';

  @override
  String get welcomeStart => 'Inizia';
}
