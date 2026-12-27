-- AdGem sustituye a Tapjoy como offerwall de la app (27-dic-2026).
-- La fila de Tapjoy se borra si nunca acreditó nada; si tiene eventos (FK desde
-- reward_provider_events) se conserva apagada como historial y deja de listarse.
INSERT INTO reward_providers(provider) VALUES ('adgem') ON CONFLICT DO NOTHING;
UPDATE reward_providers SET enabled = FALSE, updated_at = now() WHERE provider = 'tapjoy';
DELETE FROM reward_providers p WHERE p.provider = 'tapjoy'
   AND NOT EXISTS (SELECT 1 FROM reward_provider_events e WHERE e.provider = p.provider);
