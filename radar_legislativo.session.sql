
SELECT
    id_votacao,
    data_votacao,
    sigla_orgao,
    aprovacao,
    LEFT(descricao, 60) AS descricao_resumo
FROM silver.votacoes
ORDER BY data_hora_registro DESC
LIMIT 10;