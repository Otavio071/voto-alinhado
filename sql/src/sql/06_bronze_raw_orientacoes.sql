CREATE TABLE IF NOT EXISTS bronze.raw_orientacoes (
    id_ingestao   BIGSERIAL PRIMARY KEY,
    id_votacao    TEXT NOT NULL,
    origem_api    TEXT NOT NULL,
    endpoint      TEXT NOT NULL,
    payload       JSONB NOT NULL,
    hash_payload  TEXT NOT NULL,
    coletado_em   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_bronze_raw_orientacoes_hash
    ON bronze.raw_orientacoes (hash_payload);

CREATE INDEX IF NOT EXISTS idx_bronze_raw_orientacoes_votacao
    ON bronze.raw_orientacoes (id_votacao);