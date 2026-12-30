CREATE TABLE IF NOT EXISTS gold.votacoes_impacto (
    id_votacao         TEXT PRIMARY KEY REFERENCES silver.votacoes(id_votacao),
    titulo_curto       TEXT NOT NULL,
    categoria_impacto  TEXT NOT NULL, -- ex.: 'Economia', 'Saúde', 'Educação', 'Segurança'
    nivel_destaque     SMALLINT NOT NULL CHECK (nivel_destaque BETWEEN 1 AND 5),
    resumo_impacto     TEXT NOT NULL,
    fonte_nome         TEXT NOT NULL, -- ex.: 'Agência Câmara', 'IFI', 'Banco Central'
    fonte_url          TEXT,
    criado_em          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    atualizado_em      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_gold_impacto_categoria
    ON gold.votacoes_impacto (categoria_impacto);

CREATE INDEX IF NOT EXISTS idx_gold_impacto_destaque
    ON gold.votacoes_impacto (nivel_destaque DESC);