-- ============================================================================
-- 124 - Destacado de los partidos que el modelo no predice (decisión del titular, 2026-12-26)
--
-- Las ligas con `model_enabled = FALSE` no tienen fila en `predictions`, así que su destacado se calculaba al vuelo con las
-- cuotas, no se sellaba y desaparecía de la web al terminar el partido. Aquí se guarda UNA vez, antes de sellar el lote del
-- día. No enciende el modelo ni crea predicciones suyas.
--
-- `web_destacado` va en el lote (`destacados_mercado`). `ancla` y `conteos` NO: son el precio justo de Pinnacle, que no se
-- publica desde el 3-oct-2026; solo los lee la ficha, como `ancla_mercado` y `ancla_conteos` en `predictions`.
--
-- Aplicar ANTES de desplegar el worker y la API: el sello diario lee esta tabla.
-- ============================================================================
BEGIN;

CREATE TABLE IF NOT EXISTS destacado_mercado (
    match_id       TEXT PRIMARY KEY REFERENCES matches(match_id),
    web_destacado  JSONB NOT NULL,                       -- mismo formato que predictions.data_completeness.web_destacado
    ancla          JSONB NOT NULL,
    conteos        JSONB,
    decided_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_destacado_mercado_decided ON destacado_mercado(decided_at);

DROP TRIGGER IF EXISTS trg_destacado_mercado_immutable ON destacado_mercado;
CREATE TRIGGER trg_destacado_mercado_immutable
    BEFORE UPDATE OR DELETE ON destacado_mercado
    FOR EACH ROW EXECUTE FUNCTION deny_mutation();

COMMIT;
