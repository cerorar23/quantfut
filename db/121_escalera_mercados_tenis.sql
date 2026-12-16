-- ============================================================================
-- 121 - Reto escalera: la base admite los mercados de tenis que el motor ya guarda
--
-- `escalera_ext` elige escalones `handicap_games` y `total_games`, pero el CHECK
-- quedó en la lista de la 103 y el INSERT fallaba (Sentry QUANTFUT-API-1X / 1N).
-- Solo amplía la lista: ninguna fila existente puede incumplirla.
-- ============================================================================
BEGIN;

SET LOCAL lock_timeout = '5s';

ALTER TABLE escalera_pasos DROP CONSTRAINT IF EXISTS escalera_pasos_market_check;
ALTER TABLE escalera_pasos ADD CONSTRAINT escalera_pasos_market_check
    CHECK (market IN ('h2h', 'totals', 'team_totals_home', 'team_totals_away', 'spreads',
                      'btts', 'corners', 'cards', 'corners_home', 'corners_away',
                      'double_chance', 'handicap_games', 'total_games'));

COMMIT;
