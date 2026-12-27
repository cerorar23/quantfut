// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get accessBody1 =>
      'A statistical model calculates the probabilities. A probability is not a certainty.';

  @override
  String get accessBody2 =>
      'Every day, the most likely ones, with their real historical hit rate.';

  @override
  String get accessBody3 =>
      'Follow each challenge\'s progress and how much is left to complete it.';

  @override
  String get accessBody4 =>
      'With its odds and joint probability, so you know what you risk.';

  @override
  String get accessBody5 =>
      'Check in, complete offers and invite friends to unlock predictions.';

  @override
  String get accessCardBody =>
      'Keep your progress and coins on all your devices.';

  @override
  String get accessCardTitle => 'Sign in to continue';

  @override
  String get accessConsent =>
      'I am at least 18 years old and I accept the terms and the privacy policy.';

  @override
  String get accessConsentRequired => 'Tick the box to continue with Google.';

  @override
  String accessConsentRich(String terms, String privacy) {
    return 'I am 18 or older and I accept the $terms and the $privacy.';
  }

  @override
  String get accessContinueWithGoogle => 'Continue with Google';

  @override
  String get accessDisclaimer =>
      'For information and entertainment only. Predictions do not guarantee results.';

  @override
  String get accessDocumentOpenError => 'The document could not be opened.';

  @override
  String get accessForgotLink => 'Recover previous password';

  @override
  String get accessForgotSent =>
      'If the account exists, you will receive instructions by email.';

  @override
  String get accessFreeToStart => 'FREE TO START';

  @override
  String get accessGenericError =>
      'Sign-in could not be completed. Please try again.';

  @override
  String get accessGoogleError =>
      'Could not sign in with Google. Please try again.';

  @override
  String get accessKicker1 => 'REAL PROBABILITIES';

  @override
  String get accessKicker2 => 'HIGH PROBABILITY';

  @override
  String get accessKicker3 => 'LADDER CHALLENGE';

  @override
  String get accessKicker4 => 'PARLAY';

  @override
  String get accessKicker5 => 'COINS';

  @override
  String get accessLinkButton => 'Link my account';

  @override
  String get accessLinkEmail => 'Email of your previous account';

  @override
  String get accessLinkIntro =>
      'Link your previous account to keep your balance and access.';

  @override
  String get accessLinkPassword => 'Previous password';

  @override
  String get accessNoCard => 'NO CARD';

  @override
  String get accessOtherAccount => 'Use another account';

  @override
  String get accessPreparingDocs => 'We are preparing the sign-in documents.';

  @override
  String get accessPrivacy => 'Privacy policy';

  @override
  String get accessRetry => 'Retry sign-in';

  @override
  String get accessTagline =>
      'Matches, analysis and history. A probability is not a certainty.';

  @override
  String get accessTerms => 'Terms of use';

  @override
  String get accessTitle1 => 'Understand every match with data.';

  @override
  String get accessTitle2 => 'Predictions with their hit rate in view.';

  @override
  String get accessTitle3 => 'Climb step by step.';

  @override
  String get accessTitle4 => 'A ticket sealed before the matches.';

  @override
  String get accessTitle5 => 'Earn coins and unlock.';

  @override
  String get adsCardTitle => 'Rewarded videos';

  @override
  String get adsFootnote =>
      'Coins are credited when the video ends. If you close it early, you get no coins.';

  @override
  String get adsLimitReached =>
      'Today\'s limit reached. Come back after 00:00 UTC.';

  @override
  String get adsLoading => 'Loading video…';

  @override
  String get adsPending => 'Your coins will arrive shortly.';

  @override
  String adsProgress(int used, int cap) {
    return 'Today: $used of $cap';
  }

  @override
  String get adsUnavailable =>
      'No videos are available right now. Try again later.';

  @override
  String get adsVerifying => 'Verifying your reward…';

  @override
  String adsWaitFor(String time) {
    return 'Next video in $time';
  }

  @override
  String adsWatchCta(int coins) {
    return 'Watch video · +$coins coins';
  }

  @override
  String alertsAbsencesOf(String team) {
    return '$team absences';
  }

  @override
  String get alertsAdvantage => 'Advantage';

  @override
  String get alertsAdvantageEmpty => 'No advantages reported.';

  @override
  String get alertsBackTrainingDesc => 'Back in training with the group';

  @override
  String get alertsBadgeApplied => 'APPLIED';

  @override
  String get alertsBadgeDoubt => 'DOUBTFUL';

  @override
  String get alertsBadgeDuty => 'INT. DUTY';

  @override
  String get alertsBadgeInjury => 'INJURY';

  @override
  String get alertsBadgeNone => 'NO ALERTS';

  @override
  String get alertsBadgePending => 'PENDING';

  @override
  String get alertsBadgeReturns => 'RETURNING';

  @override
  String get alertsBadgeSuspension => 'SUSPENDED';

  @override
  String alertsChecked(String when) {
    return 'Checked $when';
  }

  @override
  String alertsCheckedFooter(String when) {
    return 'CHECKED $when · updates hourly';
  }

  @override
  String get alertsDisadvantage => 'Disadvantage';

  @override
  String get alertsDisadvantageEmpty => 'No disadvantages reported.';

  @override
  String get alertsDoubt => 'Doubtful';

  @override
  String alertsDutyReturns(String when) {
    return 'On international duty · back in $when';
  }

  @override
  String alertsEarlyMonth(String month) {
    return 'early $month';
  }

  @override
  String alertsLastElevenVs(String rival, String date) {
    return 'last XI, vs $rival · $date';
  }

  @override
  String alertsLateMonth(String month) {
    return 'late $month';
  }

  @override
  String get alertsLineupsKicker => '// LINEUPS';

  @override
  String get alertsLineupsTitle => 'LAST KNOWN STARTING XI';

  @override
  String alertsMidMonth(String month) {
    return 'mid-$month';
  }

  @override
  String alertsNbaReportSummary(num count, num minutes) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count players on the report',
      one: '1 player on the report',
    );
    return '$_temp0 · $minutes min of absences';
  }

  @override
  String get alertsNoAlertsBody =>
      'No injuries or doubtful players reported for this match.';

  @override
  String get alertsNoAlertsTitle => 'NO ALERTS';

  @override
  String get alertsNoCheck =>
      'There is no absence check for this match yet. If its league has no data, that does not mean nobody is injured.';

  @override
  String get alertsNoLineupDesc =>
      'The starting XI is confirmed one hour before kickoff and will appear here with photos.';

  @override
  String alertsNoLineupSaved(String team) {
    return '$team · no saved lineup';
  }

  @override
  String get alertsNote =>
      'Absences can change until kickoff. The official lineup is published shortly before the match.';

  @override
  String get alertsOut => 'Unavailable';

  @override
  String get alertsReasonFoot => 'Ankle or foot injury';

  @override
  String get alertsReasonIllness => 'Illness';

  @override
  String get alertsReasonInjury => 'Injury';

  @override
  String get alertsReasonKnee => 'Knee injury';

  @override
  String get alertsReasonKnock => 'Knock';

  @override
  String get alertsReasonMuscle => 'Muscle injury';

  @override
  String get alertsReasonSuspension => 'Suspension';

  @override
  String get alertsReasonUnknown => 'Reason not given';

  @override
  String alertsReturnsWhen(String when) {
    return 'Back in $when';
  }

  @override
  String get alertsSource => 'Source: API-Football';

  @override
  String alertsSummary(int out, int doubt) {
    String _temp0 = intl.Intl.pluralLogic(
      out,
      locale: localeName,
      other: '$out absences',
      one: '1 absence',
    );
    String _temp1 = intl.Intl.pluralLogic(
      doubt,
      locale: localeName,
      other: '$doubt doubts',
      one: '1 doubt',
    );
    return '$_temp0 · $_temp1';
  }

  @override
  String get alertsSuspended => 'Suspended';

  @override
  String get alertsTennisNoIssues => 'No issues in the last 7 days';

  @override
  String get anAveragesLast10 => '// Averages · Last 10';

  @override
  String get anBttsShort => 'BOTH TEAMS SCORE';

  @override
  String anDrawsCount(int count) {
    return '$count DRAWS';
  }

  @override
  String anGoalsDiff(int gf, int gc) {
    return '$gf GF · $gc GA';
  }

  @override
  String get anGoalsPerMatchShort => 'GOALS / MATCH';

  @override
  String anH2hMatchCount(int n) {
    return '// $n MATCHES';
  }

  @override
  String get anHowTheyArrive => 'How they arrive';

  @override
  String get anLast5Matches => '// LAST 5 MATCHES';

  @override
  String get anLastMatch => 'LAST';

  @override
  String anLeagueRound(String league, String round) {
    return '// $league · ROUND $round';
  }

  @override
  String get anMetricBtts => 'BOTH TEAMS SCORE';

  @override
  String get anMetricCleanSheet => 'CLEAN SHEET';

  @override
  String get anMetricCorners => 'CORNERS';

  @override
  String get anMetricGoalsAgainst => 'GOALS AGAINST';

  @override
  String get anMetricGoalsFor => 'GOALS FOR';

  @override
  String get anMetricOver25 => 'OVER 2.5 GOALS';

  @override
  String get anMetricShots => 'SHOTS';

  @override
  String get anMetricShotsOnTarget => 'SHOTS ON TARGET';

  @override
  String get anMetricXgAgainst => 'xG AGAINST';

  @override
  String get anMetricXgFor => 'xG FOR';

  @override
  String get anNavForm => 'Form';

  @override
  String get anNavH2h => 'Head to head';

  @override
  String get anNavStandings => 'Standings';

  @override
  String get anNavSummary => 'Summary';

  @override
  String get anNoForm => 'Form unavailable';

  @override
  String get anNoH2h => 'No recorded head-to-head matches';

  @override
  String get anNoStandings => 'Standings unavailable';

  @override
  String get anOver25Short => 'OVER 2.5';

  @override
  String get anPlayoff => 'PLAY-OFF';

  @override
  String anPointsOutOf(int points) {
    return '$points PTS OUT OF 15';
  }

  @override
  String get anPromotion => 'PROMOTION';

  @override
  String get anRadarAttack => 'ATTACK';

  @override
  String get anRadarCorners => 'CORNERS';

  @override
  String get anRadarCreation => 'CREATION';

  @override
  String get anRadarDefense => 'DEFENSE';

  @override
  String get anRadarFinishing => 'FINISHING';

  @override
  String get anRelegation => 'RELEGATION';

  @override
  String get anScopeAll => 'ALL';

  @override
  String get anScopeHomeAway => 'HOME · AWAY';

  @override
  String get anScopeHomeAwayCaption => 'AT HOME · AWAY';

  @override
  String get anScopeLast10Caption => 'LAST 10 · 10';

  @override
  String anSeenFrom(String team) {
    return 'Seen from $team';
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
    return '$teamA #$posA · $ptsA pts · +$diff ahead of $teamB (#$posB, $ptsB pts)';
  }

  @override
  String anStandingsCalloutTied(String teamA, String teamB, int pts) {
    return '$teamA and $teamB tied on $pts pts';
  }

  @override
  String get anStandingsTitle => 'Standings';

  @override
  String anStreakLosses(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count LOSSES IN A ROW',
      one: '1 LOSS',
    );
    return '$_temp0';
  }

  @override
  String anStreakUnbeaten(int count) {
    return '$count UNBEATEN';
  }

  @override
  String anStreakWins(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count WINS IN A ROW',
      one: '1 WIN',
    );
    return '$_temp0';
  }

  @override
  String get anVenueAway => 'AWAY';

  @override
  String get anVenueHome => 'HOME';

  @override
  String anViewAllMatches(int n) {
    return 'VIEW ALL $n MATCHES';
  }

  @override
  String anWinsTeam(int count, String team) {
    return '$count WINS $team';
  }

  @override
  String get apiGoogleNotVerified => 'Google could not verify the sign-in.';

  @override
  String get apiInvalidResponse => 'Invalid response from the server.';

  @override
  String get apiInvalidSession => 'Invalid session.';

  @override
  String apiLoadFailed(int status) {
    return 'The information could not be loaded (HTTP $status).';
  }

  @override
  String get apiOffline =>
      'Could not connect. Check your connection and try again.';

  @override
  String get apiSessionExpired => 'Please sign in again.';

  @override
  String get apiSignInWithGoogle => 'Sign in with Google.';

  @override
  String get artAnalyzeEach => 'ANALYZE EACH PICK';

  @override
  String get artCorners => 'CORNERS';

  @override
  String get artFootball => 'FOOTBALL';

  @override
  String get artForm => 'FORM';

  @override
  String get artGoals => 'GOALS';

  @override
  String get artHeadToHead => 'HEAD TO HEAD';

  @override
  String get artHeading0 => 'FOOTBALL + NBA';

  @override
  String get artHeading1 => 'CONTEXT MATTERS';

  @override
  String get artHeading2 => 'EXPLORE THE MARKETS';

  @override
  String get artHeading3 => 'HISTORY AT A GLANCE';

  @override
  String get artHeading4 => 'DATA + YOUR JUDGMENT';

  @override
  String get artLost => 'LOST';

  @override
  String get artNba => 'NBA';

  @override
  String get artNotCertainty => 'NOT A CERTAINTY';

  @override
  String get artProbability => 'PROBABILITY';

  @override
  String get artRegisteredRate => 'RECORDED HIT RATE';

  @override
  String get artStats => 'STATISTICS';

  @override
  String get artTagline => 'ANALYZE. COMPARE. EXPLORE.';

  @override
  String get artTennis => 'TENNIS';

  @override
  String get artTransparency => 'TRANSPARENCY';

  @override
  String get artWon => 'WON';

  @override
  String get bannerAwaiting => 'MATCH PLAYED · awaiting the official result';

  @override
  String get bannerLive => 'MATCH IN PLAY · prediction sealed before kickoff';

  @override
  String bannerLost(String score) {
    return 'LOST$score · prediction sealed before kickoff';
  }

  @override
  String bannerWon(String score) {
    return 'WON$score · prediction sealed before kickoff';
  }

  @override
  String get calendarEmpty => 'There are no matches for these filters.';

  @override
  String calendarMatchesCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count matches',
      one: '$count match',
    );
    return '$_temp0';
  }

  @override
  String get calendarPickDate => 'Choose date';

  @override
  String get calendarSearchHint => 'Search teams or leagues';

  @override
  String get calendarTitle => 'Calendar · local time';

  @override
  String casesCount(int count, String formatted) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$formatted cases',
      one: '$formatted case',
    );
    return '$_temp0';
  }

  @override
  String get commonAll => 'All';

  @override
  String get commonAway => 'Away';

  @override
  String get commonCancel => 'Cancel';

  @override
  String get commonClose => 'Close';

  @override
  String get commonConfirm => 'Confirm';

  @override
  String get commonConnecting => 'Connecting…';

  @override
  String get commonDraw => 'Draw';

  @override
  String get commonHome => 'Home';

  @override
  String get commonRefresh => 'Refresh';

  @override
  String get commonRetry => 'Retry';

  @override
  String get commonSeeVip => 'View VIP access';

  @override
  String get commonToday => 'Today';

  @override
  String get commonYesterday => 'Yesterday';

  @override
  String countdownDays(int days, String time) {
    return '${days}d $time';
  }

  @override
  String detailChecked(String date) {
    return 'Checked: $date';
  }

  @override
  String get detailFeaturedPickFree => 'FEATURED PICK · FREE';

  @override
  String get detailFeaturedPickUnlocked => 'FEATURED PICK · UNLOCKED';

  @override
  String get detailFeaturedPickVip => 'FEATURED PICK · VIP';

  @override
  String get detailFormationPending => 'Formation pending';

  @override
  String get detailH2hTitle => 'Head-to-head history (H2H)';

  @override
  String get detailInjuries => 'Reported absences';

  @override
  String get detailLineups => 'Lineups';

  @override
  String get detailLineupsPending => 'Lineups not confirmed yet.';

  @override
  String get detailLockedWithCoinsOrVip => 'with coins or VIP';

  @override
  String get detailModelMarkets => 'MODEL MARKETS';

  @override
  String get detailNoFeatured =>
      'No prediction for this match qualifies as featured (odds of 1.20 or higher and probability of 75% or higher). The open ones are in the list below.';

  @override
  String get detailNoH2h => 'There are no recorded meetings for this match.';

  @override
  String get detailNoInjuries => 'No absences in the available report.';

  @override
  String get detailNoInjuriesCheck => 'No absence check is available.';

  @override
  String get detailNoPicks =>
      'There are no published predictions for this match.';

  @override
  String get detailNoSealedModel =>
      'There is no sealed prediction for this match. The model\'s estimates are below.';

  @override
  String get detailNoSealedModelVip =>
      'There is no sealed prediction for this match. The model\'s estimates are below, with VIP.';

  @override
  String get detailNoStarters => 'No confirmed starters.';

  @override
  String detailOddAtPublish(String odd) {
    return 'odds at publish $odd';
  }

  @override
  String get detailReferee => 'Referee';

  @override
  String get detailRefereePending => 'Referee to be confirmed.';

  @override
  String get detailTabAlerts => 'Alerts';

  @override
  String get detailTabH2h => 'H2H';

  @override
  String get detailTabPredictions => 'Predictions';

  @override
  String get detailTabProps => 'Props';

  @override
  String get detailTabStats => 'Analysis';

  @override
  String detailUnlockAll(Object cost) {
    return 'UNLOCK ALL · $cost';
  }

  @override
  String get detailVipPickNotice => 'This match has a VIP prediction';

  @override
  String get dictAwayDefault => 'the away side';

  @override
  String get dictHomeDefault => 'the home side';

  @override
  String dictOddsAbove(String fair) {
    return 'The published odds are above the fair odds ($fair).';
  }

  @override
  String dictOddsBelow(String fair) {
    return 'The published odds are below the fair odds ($fair); the appeal is in the probability, not the price.';
  }

  @override
  String dictPick(String pick, String percent) {
    return '$pick with a calculated probability of $percent.';
  }

  @override
  String get dictPickDefault => 'The prediction';

  @override
  String dictXg(
    String total,
    String home,
    String homeXg,
    String away,
    String awayXg,
  ) {
    return 'Margin-free market odds imply $total expected goals ($home $homeXg · $away $awayXg).';
  }

  @override
  String get disclaimerProbability =>
      'A probability is not a certainty. Decide with information and play responsibly.';

  @override
  String get factsAbsences => 'Absences';

  @override
  String get factsDrew => 'Drew';

  @override
  String get factsHideLineup => 'Hide the eleven';

  @override
  String factsInCompetition(String competition) {
    return 'In $competition';
  }

  @override
  String get factsLastLineup => 'Last known lineup';

  @override
  String get factsLastMatch => 'Last match';

  @override
  String factsLineupMeta(String rival, String date) {
    return 'vs $rival · $date';
  }

  @override
  String get factsLineupNote =>
      'This is that match\'s lineup, not a prediction for today\'s.';

  @override
  String get factsLost => 'Lost';

  @override
  String get factsNoLineup => 'No lineup saved yet.';

  @override
  String get factsNoResult => 'No previous matches recorded.';

  @override
  String get factsSeeAlerts => 'See alerts';

  @override
  String get factsShowLineup => 'Show the eleven';

  @override
  String get factsTitle => 'Match facts';

  @override
  String factsVs(String score, String rival) {
    return '$score vs $rival';
  }

  @override
  String get factsWon => 'Won';

  @override
  String get famCardsSubtitle => 'Under-cards lines with historical backing';

  @override
  String get famCardsTitle => 'Cards';

  @override
  String get famCornersSubtitle => 'Over and under corners for the whole match';

  @override
  String get famCornersTeamSubtitle => 'Home and away, each with its own line';

  @override
  String get famCornersTeamTitle => 'Corners by team';

  @override
  String get famCornersTitle => 'Total corners';

  @override
  String get famDoubleChanceSubtitle =>
      'Two possible outcomes in one selection';

  @override
  String get famDoubleChanceTitle => 'Double chance';

  @override
  String get famGoalsSubtitle => 'Totals with historically evaluated lines';

  @override
  String get famGoalsTitle => 'Match goals';

  @override
  String get famHandicapSubtitle => 'Protection lines and draw with refund';

  @override
  String get famHandicapTitle => 'Asian handicap';

  @override
  String get famNbaSubtitle => 'Exploratory evaluation · pending confirmation';

  @override
  String get famNbaTeamTitle => 'NBA · Team points';

  @override
  String get famNbaTotalTitle => 'NBA · Game total';

  @override
  String get famNbaWinnerTitle => 'NBA · Winner';

  @override
  String get famTeamGoalsSubtitle =>
      'At least one goal by the home or away side';

  @override
  String get famTeamGoalsTitle => 'A team scores';

  @override
  String get famWinnerSubtitle => 'High-probability 1X2 result';

  @override
  String get famWinnerTitle => 'Match winner';

  @override
  String get featAgenda => 'Schedule temporarily unavailable';

  @override
  String get featBalance => 'Tracking in preparation';

  @override
  String get featCommunity => 'Community in preparation';

  @override
  String get featLanguages => 'Translations in preparation';

  @override
  String get featMatchData => 'Match data temporarily unavailable';

  @override
  String get featMeasurement => 'Measurement in preparation';

  @override
  String get featNba => 'NBA model in training';

  @override
  String get featNotifications => 'Notifications in preparation';

  @override
  String get featPurchases => 'Purchases in preparation';

  @override
  String get featStats => 'Statistics temporarily unavailable';

  @override
  String get featVip => 'VIP access temporarily unavailable';

  @override
  String get featureTraining => 'Model in training';

  @override
  String get fixtureFinished => 'FINISHED';

  @override
  String get fixtureLive => 'LIVE';

  @override
  String get fixtureLocalTime => 'LOCAL TIME';

  @override
  String get fixtureStartsIn => 'STARTS IN';

  @override
  String get fixtureTbd => 'TO BE CONFIRMED';

  @override
  String get forecastCanFail =>
      'A prediction can fail; probability does not guarantee the result.';

  @override
  String get forecastFeatured => 'FEATURED';

  @override
  String get forecastFree => 'FREE';

  @override
  String get forecastHalfTime => 'HALF-TIME';

  @override
  String get forecastInPlay => 'IN PLAY';

  @override
  String get forecastLiveScore => 'Live score';

  @override
  String forecastLiveScoreAgo(int minutes) {
    return 'Live score · updated $minutes min ago';
  }

  @override
  String get forecastMarketNote =>
      'Probabilities calculated from margin-free market odds: this league has no model of its own.';

  @override
  String get forecastOddsAtPublish => 'Odds at publication';

  @override
  String forecastProbCalc(String percent) {
    return '$percent calculated prob.';
  }

  @override
  String get forecastSeeStats => 'View match statistics';

  @override
  String get forecastSourceMarket => 'MARKET ODDS';

  @override
  String get forecastSourceModel => 'ALGORITHMIC MODEL';

  @override
  String get forecastTitle => 'ALGORITHMIC MODEL';

  @override
  String get forecastUnlocked => 'UNLOCKED';

  @override
  String get forecastVerdictTitle => '💡  FORECAST SUMMARY';

  @override
  String get formatScheduleUnavailable => 'Time not available';

  @override
  String get groupBtts => 'BOTH TEAMS TO SCORE';

  @override
  String get groupCards => 'CARDS';

  @override
  String get groupCorners => 'CORNERS';

  @override
  String get groupDoubleChance => 'DOUBLE CHANCE';

  @override
  String get groupDrawNoBet => 'DRAW NO BET';

  @override
  String get groupFirstHalf => '1ST HALF';

  @override
  String get groupGoals => 'GOALS';

  @override
  String get groupHandicap => 'HANDICAP';

  @override
  String get groupResult => 'RESULT';

  @override
  String get groupSpecials => 'SPECIALS';

  @override
  String get groupTeamGoals => 'TEAM GOALS';

  @override
  String get guideBody1 =>
      'If a prediction has a 75% probability, the model expects it to come true about 3 times out of 4 when a similar situation repeats. That means 1 in 4 will not. No data guarantees a specific result.';

  @override
  String get guideBody2 =>
      'Odds are set by a bookmaker and include its margin. Comparing the model\'s probability with the one implied by the odds helps you judge whether the price is reasonable; it does not ensure the result.';

  @override
  String get guideBody3 =>
      'They are published with their probability and reference odds before kickoff and cannot be edited. That is why you can compare the real historical hit rate with the promised one.';

  @override
  String get guideBody4 =>
      'In a parlay, the joint probability is the product of each selection\'s, so it drops quickly as you add matches. A high price usually reflects exactly that.';

  @override
  String get guideBody5 =>
      'Each challenge goes in steps and the next one only counts if the previous one is met. Check the progress and the history, failed challenges included, before following one.';

  @override
  String get guideBody6 =>
      'QuantFut is not a bookmaker and does not ensure profits. If you decide to bet, only use money you can afford to lose and only if you are of legal age. If gambling stops being a pastime, ask for help.';

  @override
  String get guideHead1 => 'A probability is not a certainty';

  @override
  String get guideHead2 => 'Odds are a price, not the model\'s opinion';

  @override
  String get guideHead3 => 'Every prediction is sealed before the match';

  @override
  String get guideHead4 => 'More selections, lower probability';

  @override
  String get guideHead5 => 'You move up one step at a time';

  @override
  String get guideHead6 => 'It is information and entertainment';

  @override
  String get guideNext => 'Next';

  @override
  String get guidePrevious => 'Previous';

  @override
  String get guideRespRule1 => 'Only with money you can afford to lose';

  @override
  String get guideRespRule2 => 'Only if you are of legal age';

  @override
  String get guideRespRule3 => 'If it stops being a hobby, ask for help';

  @override
  String get guideSubtitle => 'Learn to read the data before you decide.';

  @override
  String get guideTitle => 'Predictions guide';

  @override
  String get guideTopic1 => 'PROBABILITY';

  @override
  String get guideTopic2 => 'ODDS';

  @override
  String get guideTopic3 => 'HIGH PROBABILITY';

  @override
  String get guideTopic4 => 'PARLAY';

  @override
  String get guideTopic5 => 'LADDER CHALLENGE';

  @override
  String get guideTopic6 => 'RESPONSIBILITY';

  @override
  String guideTopicCount(int count) {
    return '$count topics';
  }

  @override
  String get h2hDrawBadge => 'DRAW';

  @override
  String get h2hDraws => 'DRAWS';

  @override
  String get h2hFirstDuelRow => 'First head-to-head matchup';

  @override
  String get h2hRecentMatches => 'RECENT MATCHUPS';

  @override
  String historyRange(int days, String from, String to) {
    return 'Last $days days with matches: $from – $to';
  }

  @override
  String get homeAgendaTitle => 'Schedule';

  @override
  String get homeBannerClose => 'Dismiss notice';

  @override
  String get homeByDate => 'Matches by date and time';

  @override
  String homeCoinsUnlocks(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'Enough for $count unlocks',
      one: 'Enough for 1 unlock',
    );
    return '$_temp0';
  }

  @override
  String get homeFeatured => 'Pick of the day';

  @override
  String get homeFeedError => 'We couldn\'t load this sport\'s data.';

  @override
  String homeForecastAt(String when, String mexico) {
    return 'Forecast on $when ($mexico Mexico time)';
  }

  @override
  String get homeForecastPending => 'Forecast pending';

  @override
  String get homeHitTitle => 'Hit rate · 30 days';

  @override
  String get homeMenuTooltip => 'Menu';

  @override
  String get homeNoMatchesDay => 'No matches on this day.';

  @override
  String get homePlayersWithPicks => 'Players with forecasts';

  @override
  String get homeSeeAll => 'See all';

  @override
  String homeTicketJoint(String percent) {
    return 'Joint prob. $percent';
  }

  @override
  String homeTicketLegs(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count selections',
      one: '$count selection',
    );
    return '$_temp0';
  }

  @override
  String homeTicketOdds(String value) {
    return 'Odds $value';
  }

  @override
  String get homeTicketsEmpty => 'No tickets yet today';

  @override
  String get homeTicketsTitle => 'Tickets of the day';

  @override
  String get homeToday => 'Today';

  @override
  String get homeTomorrow => 'Tomorrow';

  @override
  String get homeViewFreePick => 'View free pick';

  @override
  String get imageCredits =>
      'Photos: Wikimedia Commons (CC BY-SA). Authors are listed on each match page.';

  @override
  String get imageUnavailable => 'Image unavailable';

  @override
  String get inboxEmpty => 'You have no alerts yet.';

  @override
  String get inboxEmptySubtitle =>
      'Here you will see new predictions, absences and results for your sports.';

  @override
  String get inboxMatch => 'Match';

  @override
  String inboxSportTag(String sport) {
    return 'Sport: $sport';
  }

  @override
  String get inboxTitle => 'Alerts';

  @override
  String inboxUnread(int count) {
    return '$count unread';
  }

  @override
  String ladderActiveCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count challenges in progress',
      one: '1 challenge in progress',
    );
    return '$_temp0';
  }

  @override
  String get ladderActiveReto => 'Ladder · Active challenge';

  @override
  String get ladderBalance => 'current balance';

  @override
  String get ladderChance => 'to complete';

  @override
  String get ladderEmpty => 'There are no active challenges published.';

  @override
  String ladderEstimateNote(String avg) {
    return 'Estimate: uses the probability of the step in play and the average of the rest ($avg). Not a guarantee.';
  }

  @override
  String get ladderEstimateNoteTarget =>
      'Estimate: based on the payout still needed and the bookmaker\'s margin. Not a guarantee.';

  @override
  String get ladderFreeHint =>
      'One free step: the one with the highest probability.';

  @override
  String get ladderHideSteps => 'Hide steps';

  @override
  String get ladderHistoryDone => 'Completed';

  @override
  String get ladderHistoryEmpty =>
      'No challenges have closed yet. When one ends, it will show up here with its result.';

  @override
  String get ladderHistoryExpired => 'Expired before completion';

  @override
  String ladderHistoryFailedAt(int step) {
    return 'Failed at step $step';
  }

  @override
  String ladderHistoryRate(String rate) {
    return 'Completion rate: $rate';
  }

  @override
  String ladderHistoryResult(String roi) {
    return 'Cumulative result: $roi';
  }

  @override
  String get ladderHistoryShown =>
      'Showing the latest completed challenges and the latest failed one.';

  @override
  String ladderHistorySummary(int done, int closed) {
    return '$done completed of $closed closed';
  }

  @override
  String get ladderHistoryTitle => 'Challenge history';

  @override
  String get ladderNoteInPlay =>
      'A step is waiting for its result. The challenge is still alive.';

  @override
  String get ladderNoteToPick =>
      'The next step is yet to be picked; it can take days. The challenge is still alive.';

  @override
  String get ladderOddsAccumulated => 'Accumulated odds';

  @override
  String ladderRemaining(int remaining) {
    String _temp0 = intl.Intl.pluralLogic(
      remaining,
      locale: localeName,
      other: '$remaining to go',
      one: '1 to go',
    );
    return '$_temp0';
  }

  @override
  String get ladderRestartHint => 'If a step fails, the ladder starts over.';

  @override
  String get ladderShowSteps => 'Show steps';

  @override
  String get ladderStatusInPlay => 'In play';

  @override
  String get ladderStatusToPick => 'Pick pending';

  @override
  String ladderStepOf(int current, int goal) {
    return 'Step $current of $goal';
  }

  @override
  String get ladderStepProb => 'Prob. of this step';

  @override
  String ladderTitle(Object id, int steps) {
    String _temp0 = intl.Intl.pluralLogic(
      steps,
      locale: localeName,
      other: '$steps steps',
      one: '$steps step',
    );
    return 'Challenge #$id · $_temp0';
  }

  @override
  String ladderWonOf(int won, int goal) {
    return '$won of $goal won';
  }

  @override
  String get languageChangeLater =>
      'You can change it later from your Profile.';

  @override
  String get languageDetected => 'DETECTED';

  @override
  String get languageFirstBadge => 'Language setup';

  @override
  String get languageFirstHint =>
      'Set the language of your analysis for a better experience';

  @override
  String get languageFirstTitle => 'Select your language';

  @override
  String get languageHint =>
      'Choose your language. It is saved on this device and in your account.';

  @override
  String get languageTitle => 'App language';

  @override
  String get ledgerAd => 'Rewarded video';

  @override
  String get ledgerAttendance => 'Check-in';

  @override
  String get ledgerInvitee => 'Welcome reward';

  @override
  String get ledgerOffer => 'Offer completed';

  @override
  String get ledgerReferralReversal => 'Referral reward reversed';

  @override
  String get ledgerReferrer => 'Referral reward';

  @override
  String get ledgerReversal => 'Offer voided';

  @override
  String get ledgerUnlock => 'Prediction unlocked';

  @override
  String get levelHigh => 'HIGH PROB.';

  @override
  String get levelModerate => 'MODERATE';

  @override
  String get levelSolid => 'SOLID';

  @override
  String get lineAwayScores => 'Away team scores · over 0.5 goals';

  @override
  String get lineDoubleChance => 'Double chance · 1X / X2 / 12';

  @override
  String lineHandicap(String line) {
    return 'Handicap $line';
  }

  @override
  String get lineHomeScores => 'Home team scores · over 0.5 goals';

  @override
  String lineTeamCorners(String team, String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'over $line corners',
      'other': 'under $line corners',
    });
    return '$team: $_temp0';
  }

  @override
  String get lineWinner => 'Winner · high-probability selection';

  @override
  String get maintenanceNotice =>
      'We are performing maintenance. Some features may take longer.';

  @override
  String get marketAwayScores => 'Away team scores';

  @override
  String get marketBtts => 'Both teams to score';

  @override
  String get marketCards => 'Cards';

  @override
  String get marketCorners => 'Corners';

  @override
  String get marketCornersAway => 'Away corners';

  @override
  String get marketCornersHome => 'Home corners';

  @override
  String get marketDoubleChance => 'Double chance';

  @override
  String get marketGoals => 'Goals';

  @override
  String get marketGoalsAway => 'Away goals';

  @override
  String get marketGoalsHome => 'Home goals';

  @override
  String get marketHandicap => 'Handicap';

  @override
  String get marketHomeScores => 'Home team scores';

  @override
  String get marketHtBtts => 'Both teams to score in the 1st half';

  @override
  String get marketHtGoal => 'Goal in the 1st half';

  @override
  String get marketNo => 'No';

  @override
  String marketOverLine(String line) {
    return 'Over $line';
  }

  @override
  String get marketResult1x2 => '1X2 result';

  @override
  String marketUnderLine(String line) {
    return 'Under $line';
  }

  @override
  String get marketUnknown => 'Market';

  @override
  String get marketWinToNil => 'Win to nil';

  @override
  String get marketYes => 'Yes';

  @override
  String get marketsAndResults => 'Markets and results';

  @override
  String marketsEvidenceAt(String date) {
    return 'Evidence as of $date';
  }

  @override
  String get marketsFamiliesRadar => 'market families on the radar';

  @override
  String marketsHistoricHit(String percent) {
    return 'historical hit rate $percent';
  }

  @override
  String marketsHitCount(int won, int resolved) {
    return '$won/$resolved published';
  }

  @override
  String get marketsInReview => 'Under review: no confirmed line';

  @override
  String get marketsModelActive => 'MODEL ACTIVE';

  @override
  String get marketsNoLineLabel => 'no confirmed line';

  @override
  String get marketsNoPublications => 'No publications yet';

  @override
  String get marketsNoResolved => 'No resolved predictions';

  @override
  String marketsPublished(int won, int cases) {
    return 'Won $won/$cases';
  }

  @override
  String marketsPublishedWon(int won, int cases, String percent) {
    return '$won/$cases predictions won · $percent';
  }

  @override
  String get marketsRadarNote =>
      'The ring is the historical hit rate of each market\'s best validated line; “Published” are the predictions already resolved. They are pre-match predictions, not live alerts, and no probability guarantees a result.';

  @override
  String get marketsTabGame => 'Match';

  @override
  String get marketsTabGames => 'Games';

  @override
  String get marketsTabPlayers => 'Players';

  @override
  String get matchAwaitingResult => 'Awaiting result';

  @override
  String mdCornersTotal(Object total) {
    return 'corners · total $total';
  }

  @override
  String get mdEmptyHistory =>
      'There are no resolved predictions in this market yet.';

  @override
  String get mdEmptyToday =>
      'There are no predictions available right now for this market. They appear when the model publishes them, before the match.';

  @override
  String get mdHitRate => 'Hit rate';

  @override
  String get mdLineConfirmed => 'Confirmed';

  @override
  String get mdLineNotDeployed => 'Not deployed';

  @override
  String get mdLineReview => 'Under review';

  @override
  String get mdLineShort => 'Small sample';

  @override
  String get mdLoadError => 'The history could not be loaded.';

  @override
  String get mdModel => 'MODEL';

  @override
  String get mdNoDate => 'No date';

  @override
  String get mdOverall => 'Overall';

  @override
  String get mdTabPrevious => 'Previous';

  @override
  String mdTabToday(int count) {
    return 'Today ($count)';
  }

  @override
  String get mdValidatedLines => 'Validated lines';

  @override
  String get mmChance => 'VALUE';

  @override
  String get mmDisclaimer =>
      'This is model analysis, not a betting recommendation. “Fair odds” is 1/probability: it is not a bookmaker\'s price. A prediction can fail.';

  @override
  String get mmFairOdds => 'fair odds';

  @override
  String mmGroupCount(String group, int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count markets',
      one: '$count market',
    );
    return '$group · $_temp0';
  }

  @override
  String mmLocked(int count) {
    return '$count locked';
  }

  @override
  String mmOpen(int count) {
    return '$count open';
  }

  @override
  String get mmOrderSettled => 'Hits first, from highest to lowest odds';

  @override
  String mmProb(int value) {
    return '$value% prob.';
  }

  @override
  String get mmPublishedOdds => 'published odds';

  @override
  String get mmResultLoss => 'Missed';

  @override
  String get mmResultPush => 'Push';

  @override
  String get mmResultWin => 'Hit';

  @override
  String get mmScoresTitle => 'Most likely scores';

  @override
  String get mmScoresVip => 'The most likely scores are for VIP.';

  @override
  String get mmTitle => 'Match markets';

  @override
  String get moreApp => 'App';

  @override
  String get moreGuide => 'Predictions guide';

  @override
  String get moreGuideSub => 'How to read probabilities, odds and challenges';

  @override
  String get moreLearn => 'Learn';

  @override
  String get moreLegal => 'Legal';

  @override
  String get moreMySportsSub => 'Reorder and choose which sports you see';

  @override
  String get moreRate => 'Rate the app';

  @override
  String get moreRateSub => 'Share your opinion';

  @override
  String get moreShare => 'Share the app';

  @override
  String get moreShareMessage =>
      'Check out QuantFut: football probabilities backed by data, no promises. https://pronosticosdeportivos.pro';

  @override
  String get moreShareSub => 'Invite your friends';

  @override
  String get moreStoreError => 'Could not open the app store.';

  @override
  String get moreVipSubtitle => 'All predictions, without coins';

  @override
  String get navCoins => 'Coins';

  @override
  String get navHome => 'Home';

  @override
  String get navMarkets => 'Markets';

  @override
  String get navPicks => 'Picks';

  @override
  String get navPredictions => 'Predictions';

  @override
  String get navProfile => 'Profile';

  @override
  String get nbaAvailFootnote =>
      'Missing minutes sum the average minutes of players on the report. If a team has not submitted its report, it is noted here.';

  @override
  String get nbaAvailKicker => '// OFFICIAL INJURY REPORT';

  @override
  String get nbaAvailTitle => 'AVAILABILITY';

  @override
  String nbaAwayRecord(String record) {
    return 'AWAY · $record';
  }

  @override
  String get nbaBackToBackYesterday => 'BACK-TO-BACK · PLAYED YESTERDAY';

  @override
  String nbaCompDom(String team, int n, int total) {
    return '$team better in $n of $total';
  }

  @override
  String nbaCompTied(int n, int total) {
    return 'Metrics tied ($n of $total)';
  }

  @override
  String get nbaCompTitle => 'COMPARISON';

  @override
  String get nbaConfEast => 'East';

  @override
  String nbaConfStandingsKicker(String conf, int n) {
    return '// $conf CONFERENCE · $n TEAMS';
  }

  @override
  String get nbaConfWest => 'West';

  @override
  String get nbaFactorAwayForm => 'Strong on the road';

  @override
  String get nbaFactorHomeForm => 'Strong at home';

  @override
  String get nbaFactorRecordBest => 'Better record';

  @override
  String get nbaFactorRecordTied => 'Tied record';

  @override
  String get nbaFactorRestAdvantage => 'More rest';

  @override
  String get nbaFactorRestTied => 'Equal rest';

  @override
  String get nbaFactorStreakBest => 'Better streak';

  @override
  String get nbaFactorStreakTied => 'Equal streak';

  @override
  String get nbaFormLast6 => '// LAST 6 MATCHES';

  @override
  String nbaH2hLastN(int n) {
    return '// LAST $n MATCHES';
  }

  @override
  String nbaHomeRecord(String record) {
    return 'HOME · $record';
  }

  @override
  String nbaInjuriesBadgeBajasDudas(int bajas, int dudas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas out',
      one: '$bajas out',
    );
    return '$_temp0 · $dudas questionable';
  }

  @override
  String nbaInjuriesBadgeBajasOnly(int bajas) {
    String _temp0 = intl.Intl.pluralLogic(
      bajas,
      locale: localeName,
      other: '$bajas out',
      one: '$bajas out',
    );
    return '$_temp0';
  }

  @override
  String nbaInjuriesBadgeDudasOnly(int dudas) {
    return '$dudas questionable';
  }

  @override
  String get nbaInjuriesClean =>
      'No suspensions or injury absences on the official report.';

  @override
  String get nbaInjuriesFullRoster => 'Full roster';

  @override
  String nbaInjuriesImpactMinutes(String team) {
    return 'Minutes · $team';
  }

  @override
  String nbaInjuriesImpactPoints(String team) {
    return 'Points · $team';
  }

  @override
  String get nbaInjuriesImpactTitle => 'Estimated model impact from absences';

  @override
  String get nbaInjuriesNoReason => 'No reason reported';

  @override
  String get nbaInjuriesNotYetSubmitted =>
      'Report not yet submitted to the league by the team.';

  @override
  String get nbaInjuriesPdfLink => 'Official NBA report (PDF)';

  @override
  String get nbaInjuriesSub =>
      'Official NBA availability report issued before the game.';

  @override
  String get nbaInjuriesTitle => 'Injuries and suspensions';

  @override
  String get nbaInjuryStatusAvailable => 'Available';

  @override
  String get nbaInjuryStatusDoubtful => 'Doubtful';

  @override
  String get nbaInjuryStatusOut => 'Out';

  @override
  String get nbaInjuryStatusProbable => 'Probable';

  @override
  String get nbaInjuryStatusQuestionable => 'Questionable';

  @override
  String get nbaInjuryStatusSuspended => 'Suspended';

  @override
  String nbaLastSeason(String record) {
    return 'Last season $record';
  }

  @override
  String get nbaLegendOut => 'OUT (11–15)';

  @override
  String get nbaLegendPlayIn => 'PLAY-IN (7–10)';

  @override
  String get nbaLegendPlayoffs => 'DIRECT PLAYOFFS (1–6)';

  @override
  String get nbaMarginLoss => 'MARGIN IN LOSS';

  @override
  String get nbaMarginWin => 'MARGIN IN WIN';

  @override
  String get nbaMatchFactors => 'MATCH FACTORS';

  @override
  String get nbaMetricAwayHome => 'AWAY · HOME';

  @override
  String get nbaMetricDiff => 'DIFFERENTIAL';

  @override
  String get nbaMetricLast6 => 'LAST 6';

  @override
  String get nbaMetricPointsAgainst => 'POINTS AGAINST';

  @override
  String get nbaMetricPointsFor => 'POINTS FOR';

  @override
  String get nbaMetricRecord => 'RECORD';

  @override
  String get nbaMetricRestDays => 'REST (DAYS)';

  @override
  String nbaMinutesMissing(int minutes) {
    return '$minutes min missing';
  }

  @override
  String get nbaNavAvail => 'Availability';

  @override
  String get nbaNavComp => 'Comparison';

  @override
  String get nbaNavProb => 'Probability';

  @override
  String get nbaNoH2h => 'No head-to-head matches recorded this season';

  @override
  String get nbaNoStats => 'NBA statistics unavailable';

  @override
  String nbaPlayedYesterday(String team) {
    return '$team played yesterday (back-to-back)';
  }

  @override
  String nbaPtsAvg(String pf, String pa) {
    return '$pf – $pa pts';
  }

  @override
  String nbaRankOf(int rank, int total) {
    return '#$rank of $total';
  }

  @override
  String nbaRestedDays(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'RESTED $count DAYS',
      one: 'RESTED 1 DAY',
    );
    return '$_temp0';
  }

  @override
  String get nbaSealHeading => 'WHEN THE PREDICTION IS ADDED';

  @override
  String get nbaSealMissedBody =>
      'This game started without a sealed prediction. QuantFut does not calculate predictions after the fact or add them once the game has started.';

  @override
  String get nbaSealMissedTitle => 'No prior prediction';

  @override
  String nbaSealPendingBody(String when) {
    return 'It will be added on $when, before tip-off.';
  }

  @override
  String get nbaSealPendingSoon => 'It will be added shortly before tip-off.';

  @override
  String get nbaSealPendingTitle => 'Prediction pending';

  @override
  String nbaSeasonKicker(String season) {
    return '// $season SEASON';
  }

  @override
  String nbaStandingsCallout(
    String teamA,
    int diff,
    String teamB,
    String conf,
  ) {
    return '$teamA is $diff spots ahead of $teamB in the $conf.';
  }

  @override
  String nbaStandingsCalloutTied(String teamA, String teamB, String conf) {
    return '$teamA and $teamB are tied in the $conf.';
  }

  @override
  String nbaStreakLabel(String text) {
    return 'STREAK: $text';
  }

  @override
  String nbaStreakSummary(String teamA, int countA, String teamB, int countB) {
    return '$teamA on $countA in a row · $teamB $countB';
  }

  @override
  String get nbaTotalPtsPerGame => 'TOTAL POINTS PER GAME';

  @override
  String get nbaViewAllH2h => 'VIEW ALL IN H2H';

  @override
  String get nbaWinProbTitle => 'WIN PROBABILITY';

  @override
  String get nbaWinsLabel => 'WINS';

  @override
  String noteExpectedAverage(String value) {
    return 'Expected average: $value';
  }

  @override
  String noteExpectedGoals(String value) {
    return 'Expected goals: $value';
  }

  @override
  String noteXg(String home, String homeValue, String away, String awayValue) {
    return 'xG: $home $homeValue · $away $awayValue';
  }

  @override
  String get notificationIosPending =>
      'iOS notifications are waiting for Apple configuration.';

  @override
  String get notificationPermissionDenied =>
      'Enable the permission from your device settings.';

  @override
  String get outcomeLoss => 'Lost';

  @override
  String get outcomePush => 'Refund';

  @override
  String get outcomeWin => 'Won';

  @override
  String parleyChipLine(int count, String min, String max) {
    return 'Up to $count parlays · odds $min–$max';
  }

  @override
  String get parleyCombOddsLabel => 'Combined odds';

  @override
  String parleyDayCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count parlays',
      one: '$count parlay',
    );
    return '$_temp0';
  }

  @override
  String parleyDaySelections(int count) {
    return 'Parley of the day · $count selections';
  }

  @override
  String parleyDaySettled(int won, int settled) {
    return '$won/$settled won';
  }

  @override
  String get parleyDisclaimer =>
      'It is chosen by probability, not by value, and each leg reduces the margin. A parlay can fail: multiplying odds also multiplies the risk.';

  @override
  String get parleyFewNote =>
      'With few parlays the actual rate does not prove anything yet.';

  @override
  String get parleyFreeChip => '1 free per day';

  @override
  String get parleyFreeNote =>
      'One free per day (the lowest odds); the rest are VIP.';

  @override
  String get parleyHistoryTitle => 'Parlay history';

  @override
  String get parleyInactiveBody =>
      'When it is activated you will see the day\'s parlays here, sealed before the matches start.';

  @override
  String get parleyInactiveTitle => 'The Parlay is not active yet';

  @override
  String get parleyInfoTitle => 'How a parlay is chosen';

  @override
  String parleyJointProb(String percent, int legs) {
    String _temp0 = intl.Intl.pluralLogic(
      legs,
      locale: localeName,
      other: '$legs legs',
      one: '$legs leg',
    );
    return '$percent joint probability · $_temp0';
  }

  @override
  String get parleyJointProbLabel => 'Joint prob.';

  @override
  String get parleyLoadError => 'The Parlay could not be loaded.';

  @override
  String get parleyNoHistory =>
      'There is no parlay history yet. It will appear here once the first one settles.';

  @override
  String get parleyNoneBody =>
      'The model does not publish a parlay if it cannot find one within the rules.';

  @override
  String get parleyNoneTitle => 'No parlays today';

  @override
  String get parleyNotCertaintyHint =>
      'A probability is not a certainty: 60% still fails 4 times out of 10.';

  @override
  String parleyOddsBetween(String min, String max) {
    return 'Odds between $min and $max';
  }

  @override
  String get parleyOutcomeLoss => 'Lost';

  @override
  String get parleyOutcomePending => 'Pending';

  @override
  String get parleyOutcomeVoid => 'Void';

  @override
  String get parleyOutcomeWin => 'Won';

  @override
  String get parleyPastDays => 'Previous days';

  @override
  String parleyRange(int count, String min, String max) {
    return 'From 1 to $count parlays · odds between $min and $max · the most likely of each step';
  }

  @override
  String parleyResultScore(Object score) {
    return 'Result $score';
  }

  @override
  String get parleySealed => 'Parlays sealed before the matches';

  @override
  String parleyStep(Object step) {
    return 'STEP $step';
  }

  @override
  String parleySummary(Object hits, Object total) {
    return '$hits/$total parlays won';
  }

  @override
  String parleySummaryPromised(String value) {
    return ' vs $value% promised';
  }

  @override
  String parleySummaryReal(String value) {
    return ' · $value% actual';
  }

  @override
  String get parleyV2Heading => 'Parlay v2 · football, tennis and NBA';

  @override
  String get parleyV2Reference => 'Reference only';

  @override
  String get parleyV2SameGame => 'Single game';

  @override
  String pickOddsAtPublish(Object book) {
    return 'Odds at publication · $book';
  }

  @override
  String pickProbability(String percent) {
    return 'Probability $percent';
  }

  @override
  String get pickSeeAnalysis => 'View match analysis';

  @override
  String get pickSourceNA => 'Source not available';

  @override
  String pickUnlockCoins(Object cost) {
    return 'Unlock for $cost coins';
  }

  @override
  String get pickUnlockPrompt => 'Unlock the prediction and its odds.';

  @override
  String get pickUnlockVip => 'Unlock VIP prediction';

  @override
  String picksAllHeading(int count) {
    return 'Predictions · $count';
  }

  @override
  String get picksBestProb => 'Highest probability';

  @override
  String picksCoinsShort(Object cost) {
    return '$cost coins';
  }

  @override
  String get picksEmpty =>
      'There are no published predictions pending in this range.';

  @override
  String picksFreeHeading(int count) {
    return 'Free · $count';
  }

  @override
  String get picksLockedHide => 'Hide the list';

  @override
  String get picksLockedHint =>
      'With VIP you see the pick, the probability and the analysis';

  @override
  String get picksLockedShow => 'Show the list';

  @override
  String picksLockedTitle(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count more predictions with VIP',
      one: '1 more prediction with VIP',
    );
    return '$_temp0';
  }

  @override
  String picksRangeHint(int min, int max, int free) {
    return '$min–$max% probability · $free% free';
  }

  @override
  String get picksSeeAnalysis => 'See analysis';

  @override
  String get picksTomorrow => 'Tomorrow';

  @override
  String picksTrainingReasons(String reasons) {
    return 'Model in training · $reasons';
  }

  @override
  String picksTrustDetail(int hits, int total) {
    return '$hits of $total predictions';
  }

  @override
  String get picksTrustMonthTitle => 'This month\'s hit rate';

  @override
  String picksTrustPromised(String percent) {
    return 'Promised: $percent';
  }

  @override
  String get picksTrustTitle => 'Hit rate to date';

  @override
  String predictionsSealedAt(String when) {
    return 'Sealed $when';
  }

  @override
  String get prefsAdsBody =>
      'Shares encrypted account, device and purchase data with Meta to measure which ads work. In California, turning it off means “Do not share my data”.';

  @override
  String get prefsAdsTitle => 'Ad measurement (Meta)';

  @override
  String get prefsAnalyticsBody =>
      'Helps improve the app with data about the screens used. It is optional.';

  @override
  String get prefsAnalyticsTitle => 'Usage measurement';

  @override
  String get prefsDeleteAccount => 'Request deletion of my account';

  @override
  String get prefsDeleteAccountHint =>
      'See the steps and the contact details of Saptain LTD.';

  @override
  String get prefsDiagnosticsBody =>
      'Sends technical information to Firebase and Sentry to diagnose failures. It is optional.';

  @override
  String get prefsDiagnosticsTitle => 'Error and performance reports';

  @override
  String get prefsInbox => 'Alerts inbox';

  @override
  String get prefsLanguageNote =>
      'The language applies to the whole app and is saved as a preference.';

  @override
  String get prefsNote =>
      'You can use the basic features without enabling measurement or diagnostics. Changing these options does not automatically delete data already sent.';

  @override
  String get prefsNotificationsOff =>
      'Available once Google sign-in is complete.';

  @override
  String get prefsNotificationsOn =>
      'You can turn them off whenever you like. Alerts may appear on the lock screen.';

  @override
  String get prefsNotificationsTitle => 'QuantFut notifications';

  @override
  String get prefsPrivacyRights => 'Privacy and your rights';

  @override
  String get prefsTitle => 'Privacy and preferences';

  @override
  String get privacyBullet1 => 'Subscriptions with Google Play or App Store';

  @override
  String get privacyBullet2 =>
      'Usage analytics, diagnostics, and ads (Meta): enabled';

  @override
  String get privacyReadAndAdjust => 'Read privacy policy · adjust settings';

  @override
  String get privacyUpdateBody =>
      'You can now subscribe with Google Play or the App Store, and usage measurement, diagnostics and Meta ad measurement are turned on. You can turn them off in Preferences.';

  @override
  String get privacyUpdateOk => 'Got it';

  @override
  String get privacyUpdateRead => 'Read the policy';

  @override
  String get privacyUpdateTitle => 'We updated our privacy notice';

  @override
  String get probBarAway => 'Away';

  @override
  String get probBarDraw => 'Draw';

  @override
  String get probBarHome => 'Home';

  @override
  String get profileAppVersion => 'App version';

  @override
  String get profileBalance => 'Balance and tracking';

  @override
  String get profileCheckUpdate => 'Check for updates';

  @override
  String get profileConnected => 'QuantFut · Connected to the server';

  @override
  String get profileCreateAccount => 'Create account';

  @override
  String get profileCreateOne => 'Create an account';

  @override
  String get profileEmail => 'Email';

  @override
  String get profileEmailPending => 'Email pending verification';

  @override
  String get profileEmailVerified => 'Email verified';

  @override
  String get profileForgot => 'I forgot my password';

  @override
  String get profileForgotSent =>
      'If the account exists, you will receive the instructions by email.';

  @override
  String get profileFreePlan => 'Free plan';

  @override
  String get profileGeneral => 'General';

  @override
  String get profileHaveAccount => 'I already have an account';

  @override
  String get profileLanguage => 'Language';

  @override
  String get profileMeasurement => 'Measurement and errors';

  @override
  String get profileMySports => 'My sports';

  @override
  String get profileMySportsDefault => 'default';

  @override
  String profileMySportsDown(String sport) {
    return 'Move $sport down';
  }

  @override
  String get profileMySportsHint =>
      'Use the arrows to reorder · the first one opens by default';

  @override
  String get profileMySportsLastVisible => 'Keep at least one sport visible.';

  @override
  String get profileMySportsSaveError =>
      'The change could not be saved. Try again.';

  @override
  String profileMySportsShow(String sport) {
    return 'Show $sport';
  }

  @override
  String profileMySportsUp(String sport) {
    return 'Move $sport up';
  }

  @override
  String get profileNotifications => 'Notifications';

  @override
  String get profileOddsFormat => 'Odds format';

  @override
  String get profileOddsFormatValue => 'Decimal · Odds recorded at publication';

  @override
  String get profilePassword => 'Password';

  @override
  String get profilePreferences => 'Preferences';

  @override
  String get profileRefreshAccess => 'Refresh my access';

  @override
  String get profileSeePlans => 'View VIP plans';

  @override
  String get profileSendVerification => 'Send verification email';

  @override
  String get profileSignIn => 'Sign in';

  @override
  String get profileSignOut => 'Sign out';

  @override
  String get profileTitle => 'Profile and settings';

  @override
  String get profileUpToDate => 'You already have the latest version.';

  @override
  String get profileUpdateCheckFailed =>
      'Could not check for updates. Try again later.';

  @override
  String profileValidUntil(String date) {
    return 'Valid until: $date';
  }

  @override
  String get profileVerificationSent => 'Verification email sent.';

  @override
  String get profileVipActive => 'VIP access active';

  @override
  String get profileYourAccount => 'Your QuantFut account';

  @override
  String get propStatAssists => 'assists';

  @override
  String get propStatPoints => 'points';

  @override
  String get propStatRebounds => 'rebounds';

  @override
  String get propStatThrees => 'threes';

  @override
  String get propsEmptyFilter => 'No props available in this category.';

  @override
  String get propsFilterAssists => 'AST.';

  @override
  String get propsFilterPoints => 'POINTS';

  @override
  String get propsFilterRebounds => 'REBOUNDS';

  @override
  String get propsFilterThrees => '3-POINTERS';

  @override
  String propsLastFive(int count) {
    return '$count of the last 5';
  }

  @override
  String get pushAskBody =>
      'The free pick in the morning, the parlay, the Ladder and the results. Up to 7 alerts a day and none at night.';

  @override
  String get pushAskDenied =>
      'Your phone is blocking QuantFut alerts. Turn them on in your phone settings.';

  @override
  String get pushAskDone =>
      'Alerts are on. Choose which ones in Profile › Notifications.';

  @override
  String get pushAskNo => 'Not now';

  @override
  String get pushAskTitle => 'Want a daily alert?';

  @override
  String get pushAskYes => 'Yes, alert me';

  @override
  String get pushKindCoins => 'Remind me to check in (coins)';

  @override
  String get pushKindFree => 'Free pick of the day';

  @override
  String get pushKindKickoff => 'A match you unlocked is starting';

  @override
  String get pushKindLadder => 'Ladder challenge';

  @override
  String get pushKindParley => 'Parlay of the day';

  @override
  String get pushKindResults => 'Results of the day';

  @override
  String get pushKindVip => 'VIP predictions ready';

  @override
  String get pushKindsTitle => 'What you want to receive';

  @override
  String get pushProfileValue => 'By type and sport';

  @override
  String get pushQuietNote =>
      'Up to 7 alerts a day. None between 22:00 and 08:00.';

  @override
  String get pushSportsTitle => 'Which sports';

  @override
  String quoteBookAt(String book, String time) {
    return '$book · $time';
  }

  @override
  String get quoteNone => 'No price';

  @override
  String get quoteReference =>
      'Reference price from the capture used when the forecast was sealed';

  @override
  String get radarAttack => 'ATTACK';

  @override
  String get radarCreation => 'CREATION';

  @override
  String get radarDefense => 'DEFENSE';

  @override
  String get radarFinishing => 'FINISHING';

  @override
  String resultLabel(String score) {
    return 'Result: $score';
  }

  @override
  String get rewardsAttendanceSub => 'Once a day · resets at 00:00 UTC';

  @override
  String get rewardsAttendanceTitle => 'Daily check-in';

  @override
  String get rewardsAvailable => 'Available';

  @override
  String get rewardsCheckIn => 'Check in';

  @override
  String get rewardsCheckInNote =>
      'Once per UTC day. If you skip a day, the streak resets.';

  @override
  String rewardsChipRate(Object cost) {
    return '$cost coins = 1 prediction';
  }

  @override
  String rewardsChipStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days-day streak',
      one: '1-day streak',
    );
    return '$_temp0';
  }

  @override
  String rewardsClaimCta(Object coins) {
    return 'Check in · +$coins';
  }

  @override
  String rewardsClaimed(Object coins) {
    return '+$coins coins';
  }

  @override
  String get rewardsClaimedToday => 'Claimed today';

  @override
  String get rewardsCodeCopied => 'Code copied.';

  @override
  String get rewardsCodeRegistered => 'Invitation code registered.';

  @override
  String rewardsComingSoon(String names) {
    return 'Coming soon: $names';
  }

  @override
  String get rewardsCopy => 'Copy';

  @override
  String rewardsCopyCode(Object code) {
    return 'Copy my code · $code';
  }

  @override
  String rewardsDay(int number) {
    return 'Day $number';
  }

  @override
  String get rewardsDebt => 'Balance pending due to voided rewards.';

  @override
  String get rewardsEarnTitle => 'Earn coins today';

  @override
  String get rewardsEnough => 'You have enough coins for an unlock.';

  @override
  String get rewardsGo => 'Go';

  @override
  String rewardsInviteChip(Object coins) {
    return '+$coins for you';
  }

  @override
  String rewardsInviteCondition(Object min) {
    return 'After verifying the email and completing $min coins in confirmed offers.';
  }

  @override
  String rewardsInviteFriend(Object coins) {
    return 'Your friend gets +$coins when they enter your code';
  }

  @override
  String rewardsInviteReward(Object referrer, Object invitee) {
    return 'You +$referrer · Your friend +$invitee coins';
  }

  @override
  String get rewardsInviteTitle => 'Invite your friends';

  @override
  String get rewardsInviterCode => 'Code of the person who invited you';

  @override
  String get rewardsLedgerBalance => 'Balance';

  @override
  String get rewardsLedgerEarlier => 'Earlier';

  @override
  String get rewardsLedgerEarned => 'Earned';

  @override
  String get rewardsLedgerEmpty => 'There are no transactions yet.';

  @override
  String get rewardsLedgerLess => 'Show less';

  @override
  String get rewardsLedgerMore => 'Show more';

  @override
  String get rewardsLedgerSpent => 'Spent';

  @override
  String get rewardsLedgerTitle => 'My transactions';

  @override
  String rewardsMissing(int missing) {
    String _temp0 = intl.Intl.pluralLogic(
      missing,
      locale: localeName,
      other: '$missing coins left until your next unlock.',
      one: '$missing coin left until your next unlock.',
    );
    return '$_temp0';
  }

  @override
  String get rewardsMissingUnknown => '— coins left until your next unlock.';

  @override
  String get rewardsMyCoins => 'My coins';

  @override
  String rewardsNextIn(String time) {
    return 'Next check-in in $time';
  }

  @override
  String get rewardsOfferAvailable =>
      'Offers depend on your country and device';

  @override
  String get rewardsOfferPending => 'Pending activation';

  @override
  String get rewardsOffersConfig =>
      'This provider isn\'t ready yet. Try again later.';

  @override
  String get rewardsOffersCta => 'See offers';

  @override
  String get rewardsOffersLead => 'Complete offers and receive coins.';

  @override
  String get rewardsOffersLoadFailed =>
      'We couldn\'t open the offers. Check your connection and try again.';

  @override
  String get rewardsOffersTimeout =>
      'The offers took too long to load. Try again.';

  @override
  String get rewardsOffersTitle => 'Offers to earn coins';

  @override
  String get rewardsOffersUnavailable =>
      'No offers are available right now. Try again later.';

  @override
  String get rewardsOperationDone => 'Operation confirmed.';

  @override
  String get rewardsPaste => 'Paste code';

  @override
  String get rewardsPasteEmpty =>
      'There is no invitation code on the clipboard.';

  @override
  String rewardsReferralStats(Object registered, Object qualified) {
    return '$registered registered · $qualified validated';
  }

  @override
  String get rewardsRefreshBalance => 'Refresh balance';

  @override
  String get rewardsRegisterCode => 'Register code';

  @override
  String get rewardsShare => 'Share my code';

  @override
  String rewardsShareMessage(String code, String link) {
    return 'Use my invitation code $code in QuantFut: in Coins, enter it under “Code of who invited you”. Everything is explained here: $link';
  }

  @override
  String get rewardsSignIn => 'Sign in';

  @override
  String get rewardsSignInHint =>
      'Sign in from Profile to save your balance, check in and use a referral code.';

  @override
  String rewardsStreak(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days days',
      one: '$days day',
    );
    return 'Check-in streak · $_temp0';
  }

  @override
  String get rewardsTermsTitle => 'Rules and conditions';

  @override
  String rewardsUnlockFor(Object cost) {
    return 'Unlock a prediction for $cost coins';
  }

  @override
  String rewardsUnlocksAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: 'You have coins for $count unlocks.',
      one: 'You have coins for 1 unlock.',
    );
    return '$_temp0';
  }

  @override
  String get sealLabel => 'SEAL';

  @override
  String get sealPublished => 'PUBLISHED';

  @override
  String get sealVerified => 'VERIFIED';

  @override
  String get selBttsNo => 'Both teams do not score';

  @override
  String get selBttsYes => 'Both teams score';

  @override
  String selCards(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Over $line cards',
      'other': 'Under $line cards',
    });
    return '$_temp0';
  }

  @override
  String selCorners(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Over $line corners',
      'other': 'Under $line corners',
    });
    return '$_temp0';
  }

  @override
  String selCornersTeam(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Over $line $team corners',
      'other': 'Under $line $team corners',
    });
    return '$_temp0';
  }

  @override
  String selDrawNoBet(String team) {
    return '$team to win (draw refunds)';
  }

  @override
  String selEitherNoDraw(String home, String away) {
    return '$home or $away (no draw)';
  }

  @override
  String selGamesHandicap(String team, String line) {
    return '$team $line games';
  }

  @override
  String selGamesOver(String line) {
    return 'Over $line games';
  }

  @override
  String selGamesUnder(String line) {
    return 'Under $line games';
  }

  @override
  String selGoals(String side, String line) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Over $line goals',
      'other': 'Under $line goals',
    });
    return '$_temp0';
  }

  @override
  String selHandicapLong(String team, String line) {
    return '$team $line (Asian handicap)';
  }

  @override
  String selHandicapShort(String team, String line) {
    return '$team $line';
  }

  @override
  String selHomeWins(String team) {
    return '$team to win';
  }

  @override
  String get selHtBttsNo => 'Both teams do not score in the 1st half';

  @override
  String get selHtGoalYes => 'There will be a goal in the 1st half';

  @override
  String selPlayerOver(String player, String line, String stat) {
    return '$player: over $line $stat';
  }

  @override
  String selPlayerUnder(String player, String line, String stat) {
    return '$player: under $line $stat';
  }

  @override
  String selPointsOver(String line) {
    return 'Over $line points';
  }

  @override
  String selPointsUnder(String line) {
    return 'Under $line points';
  }

  @override
  String selSpreadPoints(String team, String line) {
    return '$team $line points';
  }

  @override
  String selTeamGoalsLine(String side, String line, String team) {
    String _temp0 = intl.Intl.selectLogic(side, {
      'over': 'Over $line $team goals',
      'other': 'Under $line $team goals',
    });
    return '$_temp0';
  }

  @override
  String selTeamOrDraw(String team) {
    return '$team or draw';
  }

  @override
  String selTeamScores(String team) {
    return '$team to score';
  }

  @override
  String selWinToNil(String team) {
    return '$team wins without conceding';
  }

  @override
  String sfCounts(int open, int resolved) {
    return 'Open $open · Settled $resolved';
  }

  @override
  String get sfNbaGameTotal => 'Game total points';

  @override
  String get sfNbaHandicap => 'Game handicap';

  @override
  String get sfNbaPlayerAssists => 'Player assists';

  @override
  String get sfNbaPlayerPoints => 'Player points';

  @override
  String get sfNbaPlayerRebounds => 'Player rebounds';

  @override
  String get sfNbaPlayerThrees => 'Player three-pointers';

  @override
  String get sfNbaTeamPoints => 'Team points';

  @override
  String get sfRangeNote => 'Forecasts with a probability from 60% to 95%';

  @override
  String get sfTennisGamesHandicap => 'Games handicap';

  @override
  String get sfTennisGamesTotal => 'Total games';

  @override
  String get sfTennisSetWinner => 'Set winner';

  @override
  String get sfTennisSetsHandicap => 'Sets handicap';

  @override
  String get sfTennisSetsTotal => 'Total sets';

  @override
  String get sfTennisTiebreak => 'Tie-break';

  @override
  String get shellNeedCoinsBody =>
      'Earn coins with the daily check-in and offers to unlock this prediction.';

  @override
  String get shellNeedCoinsCta => 'Earn coins';

  @override
  String get shellNeedCoinsTitle => 'You need more coins';

  @override
  String get shellNewAlert => 'New QuantFut alert';

  @override
  String get shellSignInForCoins => 'Sign in from Profile to use your coins.';

  @override
  String shellUnlockAction(Object cost) {
    return 'Unlock · $cost';
  }

  @override
  String shellUnlockBody(Object cost) {
    return '$cost coins will be deducted from your balance. Access applies to this prediction.';
  }

  @override
  String get shellUnlockTitle => 'Unlock prediction';

  @override
  String get shellView => 'View';

  @override
  String get splashTagline => 'FOOTBALL · NBA · STATISTICS';

  @override
  String get sportAlertsNone => 'No alerts for this match.';

  @override
  String get sportAvailApplied => 'Injury report applied';

  @override
  String sportAvailListed(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count players in the report',
      one: '$count player in the report',
    );
    return '$_temp0';
  }

  @override
  String sportAvailMissingMinutes(String team, String minutes) {
    return '$team: $minutes min missing';
  }

  @override
  String sportAvailNotSubmitted(String team) {
    return '$team did not submit a report';
  }

  @override
  String get sportAvailPending => 'Injury report pending';

  @override
  String get sportBeta => 'Beta';

  @override
  String get sportDetailError => 'The match details could not be loaded.';

  @override
  String get sportFamilyOthers => 'Other';

  @override
  String get sportFeaturedVip => 'Top pick reserved for VIP';

  @override
  String get sportFootball => 'Football';

  @override
  String sportH2hRecord(String home, String away, int homeWins, int awayWins) {
    return '$home $homeWins – $awayWins $away';
  }

  @override
  String sportHitWindow(int n) {
    return 'Based on the latest $n resolved';
  }

  @override
  String get sportMore => 'More';

  @override
  String get sportNba => 'NBA';

  @override
  String get sportNoticeMore => 'Learn more';

  @override
  String sportPhotoCredit(String name, String author, String license) {
    return 'Photo of $name: $author · $license';
  }

  @override
  String get sportSelectorLabel => 'Sport';

  @override
  String get sportStatAge => 'Age';

  @override
  String get sportStatAway => 'Away';

  @override
  String get sportStatBackToBack => 'Back-to-back';

  @override
  String get sportStatCareer => 'Career';

  @override
  String get sportStatFormIndex => 'Form index';

  @override
  String get sportStatHome => 'At home';

  @override
  String get sportStatLast6 => 'Last 6';

  @override
  String get sportStatPointsAgainst => 'Points against';

  @override
  String get sportStatPointsFor => 'Points for';

  @override
  String get sportStatRank => 'Ranking';

  @override
  String get sportStatRest => 'Rest days';

  @override
  String get sportStatSeason => 'Season';

  @override
  String get sportStatStanding => 'Standing';

  @override
  String get sportStatStreak => 'Streak';

  @override
  String get sportStatSurface => 'On this surface';

  @override
  String get sportStatsUnavailable =>
      'There are no statistics for this match yet.';

  @override
  String get sportSurfaceClay => 'Clay';

  @override
  String get sportSurfaceGrass => 'Grass';

  @override
  String get sportSurfaceHard => 'Hard court';

  @override
  String get sportTennis => 'Tennis';

  @override
  String get sportVipBadge => 'VIP';

  @override
  String get sportVipCall => 'See the plans to unlock more analysis.';

  @override
  String sportVipMarkets(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count more markets with VIP',
      one: '1 more market with VIP',
    );
    return '$_temp0';
  }

  @override
  String get startupFailed => 'We could not start QuantFut. Please try again.';

  @override
  String get startupLoading => 'Starting QuantFut';

  @override
  String statAveragesNote(Object homeN, Object awayN) {
    return 'Averages from $homeN matches of the home side and $awayN of the away side. Coverage of shots, corners and xG may be partial.';
  }

  @override
  String get statBestAway => 'Best away win';

  @override
  String get statBestHome => 'Best home win';

  @override
  String get statCleanSheet => 'Clean sheets';

  @override
  String get statCompareNote =>
      'The bars compare recorded values; they do not represent win probabilities. Fewer goals conceded is better.';

  @override
  String get statCompareTitle => 'Team comparison';

  @override
  String get statDrawStreak => 'Draw streak';

  @override
  String get statFormLegend =>
      'W: won · D: draw · L: lost. Most recent on the left.';

  @override
  String get statFormNA => 'Form not available.';

  @override
  String get statFormTitle => 'Team form';

  @override
  String get statGoalsAgainst => 'Goals against';

  @override
  String get statGoalsAvgNote =>
      'Goals scored per match; this is not the model\'s goal projection.';

  @override
  String get statGoalsAvgTitle => 'HISTORICAL GOALS AVERAGE';

  @override
  String get statGoalsFor => 'Goals for';

  @override
  String statH2hSummary(
    Object n,
    Object home,
    Object homeWins,
    Object away,
    Object awayWins,
    Object draws,
  ) {
    return 'In $n recorded meetings: $home won $homeWins, $away won $awayWins and there were $draws draws.';
  }

  @override
  String get statH2hTitle => 'Head to head';

  @override
  String statLastMatches(int count) {
    return 'Last $count recorded matches';
  }

  @override
  String get statMinutesNA =>
      'The distribution by minute is not available for this match.';

  @override
  String get statMinutesTitle => 'Goals per minute';

  @override
  String get statNeedsAccess =>
      'This match\'s prediction requires VIP access or an unlock with coins.';

  @override
  String get statOnTargetShort => 'On target';

  @override
  String get statOver25 => 'Over 2.5 goals';

  @override
  String statPickProbOdds(String percent, String odds) {
    return 'Probability $percent · Odds @ $odds';
  }

  @override
  String statPlayed(Object played) {
    return '$played played';
  }

  @override
  String statPoints(Object points) {
    return '$points points';
  }

  @override
  String get statPoissonNA =>
      'The Poisson distribution and likely scores are not yet available in this match\'s delivery.';

  @override
  String get statPoissonTitle => 'Poisson goal distribution';

  @override
  String statPosition(Object position) {
    return 'Position $position';
  }

  @override
  String get statProbNA => 'Model probabilities not available yet.';

  @override
  String get statProbTitle => 'WIN PROBABILITY · 1X2';

  @override
  String get statPublishedPick => 'PUBLISHED PREDICTION';

  @override
  String get statRadarNeeds =>
      'The chart comparison needs at least three metrics available for both teams.';

  @override
  String get statRadarNote =>
      'Relative scale per axis. A larger area does not imply a higher chance of winning.';

  @override
  String get statResDraw => 'D';

  @override
  String get statResLoss => 'L';

  @override
  String get statResWin => 'W';

  @override
  String statResultsAvailable(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count results available',
      one: '$count result available',
    );
    return '$_temp0';
  }

  @override
  String get statSeasonTitle => 'Season and recent results';

  @override
  String get statShots => 'Shots';

  @override
  String get statShotsOnTarget => 'Shots on target';

  @override
  String get statStandingNA => 'Standings not available.';

  @override
  String get statSummaryTitle => 'Prediction summary';

  @override
  String get statTeamStatsTitle => 'Team statistics';

  @override
  String get statWinStreak => 'Winning streak';

  @override
  String get statXgHistoric => 'Historical xG';

  @override
  String get streamHighProb => 'High probability';

  @override
  String get streamLadder => 'Ladder Challenge';

  @override
  String get streamParley => 'Parlay';

  @override
  String tenAgeYears(int age, String country) {
    return '$age YRS · $country';
  }

  @override
  String get tenFormIndex => 'FORM INDEX';

  @override
  String get tenFormKicker => '// RECENT MATCHES';

  @override
  String tenGapLeader(String player, int diff, String circuit) {
    return '$player is $diff spots ahead in the $circuit rankings.';
  }

  @override
  String tenGapTied(String playerA, String playerB, String circuit) {
    return '$playerA and $playerB share the same spot in the $circuit rankings.';
  }

  @override
  String get tenH2hFirstDuel => 'FIRST MEETING';

  @override
  String tenH2hFirstDuelDesc(String surface) {
    return 'They have never met. Without direct history, the model relies on recent form and performance on $surface.';
  }

  @override
  String tenLastMatchesCount(int count) {
    return 'LAST $count';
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
    return 'At $line1 games the model gives $p1%; at $line2, $p2%: expects a match around $expected games.';
  }

  @override
  String get tenModelGamesExpectedLabel => 'EXPECTED GAMES';

  @override
  String tenModelGamesExpectedSimple(String expected) {
    return 'The model expects a match of about $expected games.';
  }

  @override
  String tenModelHandicap(String player) {
    return 'GAMES HANDICAP · $player';
  }

  @override
  String tenModelIn2Sets(int pct) {
    return '$pct% in 2 sets';
  }

  @override
  String tenModelIn3Sets(int pct) {
    return '$pct% in 3 sets';
  }

  @override
  String get tenModelKicker => '// WHAT THE MODEL EXPECTS';

  @override
  String get tenModelMatchDuration => 'MATCH DURATION';

  @override
  String get tenModelSet1 => 'SET 1';

  @override
  String get tenModelSet2 => 'SET 2';

  @override
  String get tenModelSet3 => 'SET 3';

  @override
  String get tenModelSet3Footnote =>
      'The 3rd set is only played if there is a 1–1 tie.';

  @override
  String get tenModelSets => 'SETS';

  @override
  String get tenModelTiebreak => 'TIE-BREAK WILL OCCUR';

  @override
  String get tenModelTitle => 'MODEL';

  @override
  String get tenModelTotalGames => 'TOTAL GAMES · OVER PROBABILITY';

  @override
  String tenModelWinsEachSet(String player) {
    return '$player WINS EACH SET';
  }

  @override
  String get tenNavModel => 'Model';

  @override
  String get tenNavProb => 'Probability';

  @override
  String get tenNavSurface => 'Surface';

  @override
  String get tenNoStats => 'Tennis statistics not available';

  @override
  String tenRankNumber(int rank) {
    return 'No. $rank';
  }

  @override
  String tenRankPts(String rank, String pts) {
    return '$rank · $pts pts';
  }

  @override
  String get tenRoundFinal => 'Final';

  @override
  String get tenRoundQ16 => 'Round of 16';

  @override
  String get tenRoundQualFinal => 'Qualifying Final';

  @override
  String get tenRoundQuarterfinals => 'Quarterfinals';

  @override
  String get tenRoundR128 => 'Round of 128';

  @override
  String get tenRoundR16 => 'Round of 16';

  @override
  String get tenRoundR32 => 'Round of 32';

  @override
  String get tenRoundR64 => 'Round of 64';

  @override
  String get tenRoundSemifinals => 'Semifinal';

  @override
  String tenSurfaceCareer(String surface) {
    return '$surface · CAREER';
  }

  @override
  String get tenSurfaceClay => 'CLAY';

  @override
  String get tenSurfaceGrass => 'GRASS';

  @override
  String get tenSurfaceHard => 'HARD COURT';

  @override
  String get tenSurfaceKicker => '// SURFACE PERFORMANCE';

  @override
  String tenSurfaceSeason(String surface) {
    return '$surface · THIS SEASON';
  }

  @override
  String get tenSurfaceTitle => 'SURFACE';

  @override
  String get tenSurfaceToday => 'TODAY';

  @override
  String tenThreeSets(int pct) {
    return '$pct% to 3 sets';
  }

  @override
  String tenTiebreakPct(int pct) {
    return '$pct% with tie-break';
  }

  @override
  String get tenWinProbTitle => 'WIN PROBABILITY';

  @override
  String get tileAllSurfaces => 'all surfaces';

  @override
  String get tileAttackDefense => 'Offence vs opponent\'s defence';

  @override
  String get tileAttackDefenseCaption =>
      'Team points and points its opponent concedes';

  @override
  String get tileBreak => 'Breaks of serve won';

  @override
  String get tileBtts => 'Both teams score';

  @override
  String get tileBttsCaption => 'Matches where both scored: home · away';

  @override
  String get tileConcedes => 'Goals the opponent concedes';

  @override
  String get tileDraws => 'Draws';

  @override
  String tileDrawsCaption(String league) {
    return 'Home and away · league $league %';
  }

  @override
  String tileFairOdds(String value) {
    return 'Fair odds $value';
  }

  @override
  String get tileFavorite => '1X2 favorite';

  @override
  String tileFavoriteLead(String team, int pts) {
    return '$team · +$pts pts';
  }

  @override
  String get tileFavoriteNA => 'Probabilities not available';

  @override
  String get tileFormCaption => 'Points: home · away';

  @override
  String tileFormLabel(int n) {
    return 'Form (last $n)';
  }

  @override
  String get tileGoalsMatch => 'Goals per match';

  @override
  String get tileGoalsMatchCaption => 'Total in their matches: home · away';

  @override
  String get tileGoalsNA => 'Insufficient history';

  @override
  String get tileGoalsTrend => 'Goals trend';

  @override
  String get tileH2h => 'Head to head';

  @override
  String get tileH2hTotal => 'Average head-to-head total';

  @override
  String get tileHold => 'Service games held';

  @override
  String get tileHomeAway => 'Wins home / away';

  @override
  String tileMatchesCount(int n) {
    return '$n matches';
  }

  @override
  String get tileOut => 'Confirmed absences';

  @override
  String get tileOutCaption => 'Players ruled out: home · away';

  @override
  String get tileOver25Model => 'Over 2.5 according to the model';

  @override
  String get tileOver25Recent => 'Over 2.5 in their recent matches';

  @override
  String get tilePace => 'Projected pace';

  @override
  String get tilePaceCaption => 'Possessions expected in the game';

  @override
  String get tilePerMatch => 'Per match';

  @override
  String get tilePointDiff => 'Point differential per game';

  @override
  String get tilePointDiffCaption =>
      'Points scored minus conceded: home · away';

  @override
  String get tilePointsFor => 'Points per game';

  @override
  String get tilePointsForCaption => 'Scored this season: home · away';

  @override
  String get tileProbability => 'Probability';

  @override
  String get tileProjMargin => 'Projected margin';

  @override
  String get tileProjTeamPoints => 'Projected points';

  @override
  String get tileProjTotal => 'Projected total';

  @override
  String get tileRank => 'Ranking';

  @override
  String get tileRecordCaption => 'Record: home · away';

  @override
  String get tileRest => 'Rest';

  @override
  String get tileRestCaption => 'Days of rest: home · away';

  @override
  String get tileScores => 'Matches with a goal';

  @override
  String get tileScoresCaption => 'Of the team, in recent matches';

  @override
  String get tileSplitCaption => 'Home team at home · away team away';

  @override
  String get tileSurfaceWins => 'Wins on this surface';

  @override
  String get tileThreeSets => 'Three-set matches';

  @override
  String get tileTrendCaption => 'Matches over 2.5 goals: home · away';

  @override
  String get tileXg => 'Projected xG';

  @override
  String tileXgCaption(String home, String away) {
    return '$home home · $away away';
  }

  @override
  String get tileXgNA => 'Available in goals markets';

  @override
  String get tileXgd => 'xG difference';

  @override
  String get tileXgdCaption => 'Per match: home · away';

  @override
  String get titleAsianHandicap => 'Asian handicap';

  @override
  String get titleDrawNoBet => 'Draw no bet';

  @override
  String titleTeamGoals(String team) {
    return '$team goals';
  }

  @override
  String get titleTotalCards => 'Total cards';

  @override
  String get titleTotalCorners => 'Total corners';

  @override
  String get titleTotalGoals => 'Total goals';

  @override
  String get titleWinner => 'Match winner';

  @override
  String get tooltipVip => 'VIP';

  @override
  String get tourBack => 'Back';

  @override
  String get tourClose => 'Close the tour';

  @override
  String get tourCoinsBody =>
      'You earn coins with the daily check-in, offers and invitations, and exchange them for locked predictions.';

  @override
  String get tourCoinsLead => 'To unlock locked predictions';

  @override
  String get tourCoinsTitle => 'Your coins';

  @override
  String get tourFinish => 'Finish';

  @override
  String get tourMarketsBody =>
      'Open a match to see the probability of each market, next to the reference odds when available.';

  @override
  String get tourMarketsLead => 'Match by match';

  @override
  String get tourMarketsTitle => 'Every market';

  @override
  String get tourMenu => 'App tour';

  @override
  String get tourMenuBody =>
      'Here you\'ll find the predictions guide, My sports and this tour, in case you want to repeat it.';

  @override
  String get tourMenuLead => 'Guide and help';

  @override
  String get tourMenuSub => 'See again where everything is';

  @override
  String get tourMenuTitle => 'Menu';

  @override
  String get tourNext => 'Next';

  @override
  String get tourPicksBody =>
      'Each prediction shows the model\'s probability: 80% should come true about 8 times out of 10, not always. It is sealed before the match.';

  @override
  String get tourPicksLead => 'High probability, parlay and ladder';

  @override
  String get tourPicksTitle => 'Today\'s predictions';

  @override
  String get tourProfileBody =>
      'Sign in or create your account, and change the language, notifications and My sports.';

  @override
  String get tourProfileLead => 'Account and preferences';

  @override
  String get tourProfileTitle => 'Your profile';

  @override
  String get tourSkip => 'Skip';

  @override
  String get tourSportBody =>
      'Tap a sport and the whole app switches to it. In Profile, under My sports, you choose which ones you see and in what order.';

  @override
  String get tourSportLead => 'Football, NBA and tennis';

  @override
  String get tourSportTag => 'Sports';

  @override
  String get tourSportTitle => 'Choose the sport';

  @override
  String get tourStart => 'Start';

  @override
  String tourStepOf(int current, int total) {
    return 'Step $current of $total';
  }

  @override
  String get tourVipBody =>
      'With VIP you see every prediction and market without locks.';

  @override
  String get tourVipLead => 'Everything unlocked';

  @override
  String get tourVipTitle => 'VIP access';

  @override
  String get tourWelcomeBody =>
      'We\'ll show you where everything is and how to read a prediction. You can repeat this tour any time from the menu.';

  @override
  String get tourWelcomeLead => 'The app in one minute';

  @override
  String get tourWelcomeTag => 'Welcome';

  @override
  String get tourWelcomeTitle => 'Welcome to QuantFut';

  @override
  String unlockActionCost(int cost) {
    return 'UNLOCK · $cost COINS';
  }

  @override
  String get unlockBalanceHeader => 'YOUR BALANCE';

  @override
  String get unlockBullet1 => 'The prediction, its probability and the odds';

  @override
  String get unlockBullet2 => 'Analysis, head-to-head and match alerts';

  @override
  String get unlockBullet3 => 'Stays unlocked for this match';

  @override
  String get unlockCoinsUnit => 'COINS';

  @override
  String get unlockCostHeader => 'COST';

  @override
  String unlockEarnAction(int count) {
    return 'EARN $count COINS';
  }

  @override
  String get unlockFooterTerms =>
      'Coins are earned inside the app. No money is charged.';

  @override
  String get unlockMissingSub => 'Earn coins in a few minutes or go VIP';

  @override
  String unlockMissingTitle(int count) {
    return 'YOU NEED $count MORE COINS';
  }

  @override
  String unlockNeedHave(int need, int have) {
    return 'Need $need · have $have';
  }

  @override
  String unlockRemainingCoins(int count) {
    return 'You will have $count coins left';
  }

  @override
  String get unlockSheetSub => 'Opens instantly';

  @override
  String get unlockSheetTitle => 'UNLOCK PREDICTION';

  @override
  String get unlockShortcutAttendance => 'CHECK-IN';

  @override
  String get unlockShortcutOffers => 'OFFERS';

  @override
  String get unlockShortcutVideo => 'WATCH A VIDEO';

  @override
  String get unlockVipSubNoPrice => 'Without spending coins';

  @override
  String unlockVipSubPrice(String price) {
    return 'Without spending coins · from $price / month';
  }

  @override
  String get unlockVipTitle => 'Or unlock all with VIP';

  @override
  String get updateLater => 'Later';

  @override
  String get updateNow => 'Update now';

  @override
  String get updateOptional => 'A new version of QuantFut is available.';

  @override
  String get updateRequired => 'Update QuantFut to continue.';

  @override
  String get updateRequiredTitle => 'Update to continue';

  @override
  String get updateStoreError => 'Could not open the store. Please try again.';

  @override
  String get updateTitle => 'Update available';

  @override
  String get updateVersion => 'VERSION';

  @override
  String get vip7Days => '7 DAYS';

  @override
  String get vipAccessButton => 'VIP access';

  @override
  String get vipActivate => 'Activate VIP access';

  @override
  String get vipActive => 'Your VIP access is active.';

  @override
  String get vipBadge => '✦  VIP ACCESS';

  @override
  String get vipBenefit1Body => 'Every prediction is sealed before the match';

  @override
  String get vipBenefit1Title => 'Verifiable history';

  @override
  String vipBenefit2Body(int min, int max) {
    return 'All picks from $min to $max%, no free quota';
  }

  @override
  String get vipBenefit2Title => 'Full High Probability';

  @override
  String get vipBenefit3Body => 'All pending steps, not just one';

  @override
  String get vipBenefit3Title => 'Full Ladder Challenge';

  @override
  String get vipBenefit4Body =>
      'Published odds, probability and xG for every pick';

  @override
  String get vipBenefit4Title => 'Odds and match analysis';

  @override
  String get vipBenefitAlertsSub =>
      'Injuries and doubtful players before match';

  @override
  String get vipBenefitAlertsTitle => 'Analysis, H2H and alerts';

  @override
  String get vipBenefitAllPicksSub =>
      'Without spending coins, across all three sports';

  @override
  String get vipBenefitAllPicksTitle => 'All picks of the day';

  @override
  String get vipBenefitCombosSub => 'With joint probability and odds';

  @override
  String get vipBenefitCombosTitle => 'Full Ladder and Parlay';

  @override
  String get vipBenefitPropsSub => 'Probability, odds and bookmaker';

  @override
  String get vipBenefitPropsTitle => 'NBA player props';

  @override
  String get vipBenefitSportsBody =>
      'The same seals and the same sealed record, no subscription needed';

  @override
  String get vipBenefitSportsTitle => 'NBA and tennis open to everyone';

  @override
  String get vipBestPrice => '★ BEST PRICE';

  @override
  String get vipCancelAnytime => 'Cancel anytime';

  @override
  String get vipCheckAccess => 'Check my access';

  @override
  String get vipCheckSignIn => 'Sign in from Profile to check your access.';

  @override
  String get vipChoosePlan => 'CHOOSE YOUR PLAN';

  @override
  String get vipCompareFreeHeader => 'FREE';

  @override
  String get vipCompareHide => 'HIDE COMPARISON';

  @override
  String get vipCompareRow1Free => '10% of the day';

  @override
  String get vipCompareRow1Label => 'High probability picks';

  @override
  String get vipCompareRow1Vip => 'All';

  @override
  String get vipCompareRow2Free => 'Partial';

  @override
  String get vipCompareRow2Label => 'Ladder and Parlay';

  @override
  String get vipCompareRow2Vip => 'Full';

  @override
  String get vipCompareRow3Label => 'NBA player props';

  @override
  String get vipCompareRow4Label => 'Analysis, H2H and alerts';

  @override
  String get vipCompareRow5Label => 'Hit history';

  @override
  String get vipCompareRow6Free => '40 per pick';

  @override
  String get vipCompareRow6Label => 'Unlock with coins';

  @override
  String get vipCompareRow6Vip => 'Not needed';

  @override
  String get vipCompareToggle => 'VIEW FREE VS VIP';

  @override
  String get vipCompareVipHeader => 'VIP';

  @override
  String vipDays(int days) {
    String _temp0 = intl.Intl.pluralLogic(
      days,
      locale: localeName,
      other: '$days days',
      one: '$days day',
    );
    return '$_temp0';
  }

  @override
  String get vipDisclaimer =>
      'Predictions are probabilities from a statistical model: any match can end differently. A probability is not a certainty.';

  @override
  String vipEquivMonth(String price) {
    return 'Equivalent to $price per month';
  }

  @override
  String vipEquivMonthDay(String month, String day) {
    return '$month per month · $day per day';
  }

  @override
  String get vipFaq1A =>
      'From Google Play › Payments & subscriptions (or Settings › Apple ID on iOS). VIP remains active until the end of the paid period.';

  @override
  String get vipFaq1Q => 'How do I cancel?';

  @override
  String get vipFaq2A =>
      'No. They are probabilities from a statistical model; any match can end differently. That is why the history is public.';

  @override
  String get vipFaq2Q => 'Do the predictions always hit?';

  @override
  String get vipFaq3A =>
      'They show the odds published by a bookmaker for reference. No betting or money movement occurs in the app.';

  @override
  String get vipFaq3Q => 'Do you show odds or real money?';

  @override
  String get vipFaq4A =>
      'Sign in with the same account and tap \"Restore purchases\".';

  @override
  String get vipFaq4Q => 'How do I use VIP on another device?';

  @override
  String get vipFaq5A =>
      'Whichever methods your Google Play or App Store account supports: card, balance, or carrier billing.';

  @override
  String get vipFaq5Q => 'What payment methods can I use?';

  @override
  String get vipFaqTitle => 'FREQUENTLY ASKED QUESTIONS';

  @override
  String get vipFreeAccess => 'Your account has free access.';

  @override
  String get vipGranted => 'Done! Your VIP access is active.';

  @override
  String get vipHeaderTitle => 'VIP ACCESS';

  @override
  String get vipHeroHighlight => 'UNLOCKED.';

  @override
  String vipHeroSub(int count) {
    return '$count picks for soccer, NBA and tennis, each sealed before the match.';
  }

  @override
  String get vipHeroSubGeneric =>
      'Soccer, NBA and tennis picks, each sealed before the match.';

  @override
  String get vipHeroTitle => 'ALL OF TODAY\'S PICKS, ';

  @override
  String get vipHistoryNote =>
      'Public, sealed history; samples per market are small and a prediction can fail.';

  @override
  String get vipIntro =>
      'Unlocks the High Probability and Ladder Challenge football predictions while your subscription is active. NBA and tennis are open to everyone.';

  @override
  String get vipLinked => '🔒  Your VIP access is linked to your account';

  @override
  String vipLostCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count misses',
      one: '1 miss',
    );
    return '$_temp0';
  }

  @override
  String get vipManage =>
      'You already have Plus. Change or cancel your plan in the store.';

  @override
  String vipMonthly(String amount) {
    return '≈ $amount/month';
  }

  @override
  String vipMonths(int months) {
    String _temp0 = intl.Intl.pluralLogic(
      months,
      locale: localeName,
      other: '$months months',
      one: '$months month',
    );
    return '$_temp0';
  }

  @override
  String get vipNoExpiry => 'No expiry';

  @override
  String get vipPaymentRequired =>
      'Subscribing requires a configured payment channel.';

  @override
  String get vipPending =>
      'Payment pending. You will get access as soon as the store confirms it.';

  @override
  String get vipPerMonth => 'per month';

  @override
  String vipPerMonths(int count) {
    return 'every $count months';
  }

  @override
  String get vipPerYear => 'per year';

  @override
  String get vipPickLabel => 'VIP prediction';

  @override
  String get vipPlansSoon => 'Plans will be shown when they are available.';

  @override
  String get vipPricesNote => 'Prices from the server catalog.';

  @override
  String get vipPrivacyPolicy => 'Privacy policy';

  @override
  String get vipPurchasesPending =>
      'Purchases in preparation: nothing is charged from the app yet.';

  @override
  String vipRenewalPhrase(String price, String period, String store) {
    return 'Renews for $price $period. Cancel anytime in $store › Subscriptions.';
  }

  @override
  String get vipRestore => 'Restore purchases';

  @override
  String vipSavingsBadge(int pct) {
    return 'SAVE $pct%';
  }

  @override
  String get vipSealAppStore => 'PAYMENT VIA APP STORE';

  @override
  String get vipSealCancel => 'CANCEL ANYTIME';

  @override
  String get vipSealGooglePlay => 'PAYMENT VIA GOOGLE PLAY';

  @override
  String get vipSealSealed => 'SEALED BEFORE THE MATCH';

  @override
  String get vipSportsNote =>
      'Every pick is sealed before the game. “—”: no results yet to calculate it.';

  @override
  String get vipSportsTitle => 'Recorded hit rate by sport';

  @override
  String vipStartCta(String plan, String price) {
    return 'START VIP $plan · $price';
  }

  @override
  String get vipStoreAppStore => 'App Store';

  @override
  String get vipStoreFailed =>
      'The purchase could not be confirmed. We will retry when you reopen the app.';

  @override
  String get vipStoreGooglePlay => 'Google Play';

  @override
  String get vipStoreTerms =>
      'Renews automatically at the same price until you cancel it in the store.';

  @override
  String get vipStoreUnavailable =>
      'The store is not available on this device.';

  @override
  String get vipSubscribe => 'Subscribe';

  @override
  String get vipVerifying => 'Verifying the purchase with the store…';

  @override
  String get vipWhatYouUnlock => 'WHAT YOU UNLOCK';

  @override
  String vipWonCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count hits',
      one: '1 hit',
    );
    return '$_temp0';
  }

  @override
  String get vipYesterday => 'YESTERDAY';

  @override
  String get welcome1Body =>
      'Discover the statistical side of sport: matches, analysis and predictions from the project you already know on the web.';

  @override
  String get welcome1Title => 'Football, NBA and tennis,\nfrom a new angle';

  @override
  String get welcome2Body =>
      'Recent form, head-to-head and statistics help you understand what might happen. Start with the data.';

  @override
  String get welcome2Title => 'Every match,\nwith more context';

  @override
  String get welcome3Body =>
      'Goals, corners and handicap in football, NBA player props and tennis games. Learn what each analysis measures before interpreting a selection.';

  @override
  String get welcome3Title => 'More markets.\nMore information.';

  @override
  String get welcome4Body =>
      'A prediction can also be understood after the match. The history lets you compare estimates with results.';

  @override
  String get welcome4Title => 'Results,\nat a glance';

  @override
  String get welcome5Body =>
      'A probability is not a certainty. Explore the content, review the context and form your own judgment.';

  @override
  String get welcome5Title => 'It all starts\nwith being informed';

  @override
  String welcomeGoTo(int number) {
    return 'Go to welcome screen $number';
  }

  @override
  String get welcomeHistoryMatch1 => 'Mallorca – Córdoba · Over 1.5';

  @override
  String get welcomeHistoryMatch2 => 'Fritz – Musetti · Fritz wins';

  @override
  String get welcomeHistoryMatch3 => 'Heat – Lakers · Over 220.5';

  @override
  String get welcomeMarket1 => 'CORNERS';

  @override
  String get welcomeMarket2 => 'ASIAN HANDICAP';

  @override
  String get welcomeMarket3 => 'DOUBLE CHANCE';

  @override
  String get welcomeMarket4 => 'NBA PLAYER PROPS';

  @override
  String get welcomeMarket5 => 'TOTAL GAMES · TENNIS';

  @override
  String get welcomeMarket6 => 'BOTH TEAMS TO SCORE';

  @override
  String get welcomeNext => 'Next';

  @override
  String welcomeScreenOf(int page, int total) {
    return 'Screen $page of $total';
  }

  @override
  String get welcomeSkip => 'Skip';

  @override
  String get welcomeStart => 'Get started';
}
