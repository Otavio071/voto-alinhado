
SELECT
    id_ingestao,
    id_externo,
    jsonb_pretty(payload) AS payload_formatado
FROM bronze.raw_votacoes
LIMIT 5;