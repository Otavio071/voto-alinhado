CREATE TABLE IF NOT EXISTS bronze.raw_votacoes (
    id_ingestao       BIGSERIAL PRIMARY KEY,
    origem_api        TEXT NOT NULL,                 -- ex.: 'camara_dados_abertos'
    endpoint          TEXT NOT NULL,                 -- ex.: '/api/v2/votacoes'
    id_externo        TEXT,                          -- ex.: id da votação na API (se houver)
    parametros_query  JSONB,                         -- ano, pagina, dataInicio etc.
    payload           JSONB NOT NULL,                -- JSON bruto retornado
    hash_payload      TEXT NOT NULL,                 -- SHA-256 para evitar duplicata idêntica
    coletado_em       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_bronze_raw_votacoes_coletado_em
    ON bronze.raw_votacoes (coletado_em DESC);

CREATE UNIQUE INDEX IF NOT EXISTS uq_bronze_raw_votacoes_hash
    ON bronze.raw_votacoes (hash_payload);