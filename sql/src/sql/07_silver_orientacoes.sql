CREATE TABLE IF NOT EXISTS silver.orientacoes (
    id_votacao          TEXT NOT NULL REFERENCES silver.votacoes(id_votacao),
    sigla_partido_bloco TEXT NOT NULL,
    cod_partido_bloco   INTEGER,
    cod_tipo_lideranca  CHAR(1),
    orientacao_voto     TEXT,
    uri_partido_bloco   TEXT,
    id_ingestao_bronze  BIGINT REFERENCES bronze.raw_orientacoes(id_ingestao),
    atualizado_em       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id_votacao, sigla_partido_bloco)
);

CREATE INDEX IF NOT EXISTS idx_silver_orientacoes_sigla
    ON silver.orientacoes (sigla_partido_bloco);

CREATE INDEX IF NOT EXISTS idx_silver_orientacoes_tipo
    ON silver.orientacoes (cod_tipo_lideranca);