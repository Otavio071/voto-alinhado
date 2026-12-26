CREATE TABLE IF NOT EXISTS silver.votacoes (
    id_votacao            TEXT PRIMARY KEY,
    uri                   TEXT,
    data_votacao          DATE,
    data_hora_registro    TIMESTAMP,
    sigla_orgao           TEXT,
    uri_orgao             TEXT,
    uri_evento            TEXT,
    aprovacao             SMALLINT,
    descricao             TEXT,
    proposicao_objeto     TEXT,
    uri_proposicao_objeto TEXT,
    id_ingestao_bronze    BIGINT REFERENCES bronze.raw_votacoes(id_ingestao),
    atualizado_em         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_silver_votacoes_data
    ON silver.votacoes (data_votacao DESC);

CREATE INDEX IF NOT EXISTS idx_silver_votacoes_orgao
    ON silver.votacoes (sigla_orgao);