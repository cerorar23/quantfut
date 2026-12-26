-- 26-dic-2026: un pronóstico de alta probabilidad sobre un partido aplazado o que no se jugó se liquida como nulo.
-- Hasta hoy no podía: el resultado exigía goles y el pronóstico quedaba abierto para siempre (Den Haag–Excelsior, 6-dic).
-- Los goles siguen siendo obligatorios en todo lo que no sea nulo. No toca filas existentes ni la inmutabilidad.
ALTER TABLE alta_prob_results     ALTER COLUMN home_goals DROP NOT NULL, ALTER COLUMN away_goals DROP NOT NULL;
ALTER TABLE alta_prob_ext_results ALTER COLUMN home_goals DROP NOT NULL, ALTER COLUMN away_goals DROP NOT NULL;
ALTER TABLE alta_prob_results     DROP CONSTRAINT IF EXISTS alta_prob_results_goles_check;
ALTER TABLE alta_prob_ext_results DROP CONSTRAINT IF EXISTS alta_prob_ext_results_goles_check;
ALTER TABLE alta_prob_results     ADD CONSTRAINT alta_prob_results_goles_check
  CHECK (outcome = 'void' OR (home_goals IS NOT NULL AND away_goals IS NOT NULL));
ALTER TABLE alta_prob_ext_results ADD CONSTRAINT alta_prob_ext_results_goles_check
  CHECK (outcome = 'void' OR (home_goals IS NOT NULL AND away_goals IS NOT NULL));
