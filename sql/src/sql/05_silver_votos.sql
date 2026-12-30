CREATE TABLE IF NOT EXISTS silver.votos (
    id_votacao          TEXT NOT NULL REFERENCES silver.votacoes(id_votacao),
    id_deputado         INTEGER NOT NULL,
    nome_deputado       TEXT,
    sigla_partido       TEXT,
    sigla_uf            CHAR(2),
    id_legislatura      INTEGER,
    tipo_voto           TEXT,
    data_registro_voto  TIMESTAMP,
    email_deputado      TEXT,
    url_foto            TEXT,
    uri_deputado        TEXT,
    uri_partido         TEXT,
    id_ingestao_bronze  BIGINT REFERENCES bronze.raw_votos(id_ingestao),
    atualizado_em       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id_votacao, id_deputado)
);

CREATE INDEX IF NOT EXISTS idx_silver_votos_deputado
    ON silver.votos (id_deputado);

CREATE INDEX IF NOT EXISTS idx_silver_votos_partido
    ON silver.votos (sigla_partido);

CREATE INDEX IF NOT EXISTS idx_silver_votos_tipo
    ON silver.votos (tipo_voto);