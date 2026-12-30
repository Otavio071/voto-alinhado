CREATE OR REPLACE VIEW gold.vw_alinhamento_afinidade AS
WITH base_comparacao AS (
    SELECT
        v.id_votacao,
        v.id_deputado,
        v.nome_deputado,
        v.sigla_partido                                     AS partido_deputado,
        v.sigla_uf,
        o.sigla_partido_bloco                               AS sigla_referencia,
        o.cod_tipo_lideranca,
        (v.sigla_partido = o.sigla_partido_bloco)           AS is_proprio_partido,
        CASE
            WHEN LOWER(TRIM(v.tipo_voto)) = LOWER(TRIM(o.orientacao_voto)) THEN 1
            ELSE 0
        END                                                 AS votou_alinhado
    FROM silver.votos v
    INNER JOIN silver.orientacoes o
        ON v.id_votacao = o.id_votacao
    WHERE
        -- Considera apenas votos e orientações comparáveis (Sim/Não)
        LOWER(TRIM(v.tipo_voto)) IN ('sim', 'não', 'nao')
        AND LOWER(TRIM(o.orientacao_voto)) IN ('sim', 'não', 'nao')
)
SELECT
    id_deputado,
    nome_deputado,
    partido_deputado,
    sigla_uf,
    sigla_referencia,
    cod_tipo_lideranca,
    is_proprio_partido,
    COUNT(*)                                                AS total_votacoes_comparadas,
    SUM(votou_alinhado)                                     AS total_alinhado,
    ROUND(
        100.0 * SUM(votou_alinhado) / NULLIF(COUNT(*), 0),
        2
    )                                                       AS pct_alinhamento
FROM base_comparacao
GROUP BY
    id_deputado,
    nome_deputado,
    partido_deputado,
    sigla_uf,
    sigla_referencia,
    cod_tipo_lideranca,
    is_proprio_partido;