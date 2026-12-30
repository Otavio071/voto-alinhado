CREATE OR REPLACE VIEW gold.vw_destaques_deputado AS
SELECT
    v.id_deputado,
    v.nome_deputado,
    v.sigla_partido,
    v.sigla_uf,
    v.tipo_voto,
    v.data_registro_voto,
    vt.id_votacao,
    vt.sigla_orgao,
    vt.aprovacao,
    vi.titulo_curto,
    vi.categoria_impacto,
    vi.nivel_destaque,
    vi.resumo_impacto,
    vi.fonte_nome,
    vi.fonte_url
FROM silver.votos v
INNER JOIN gold.votacoes_impacto vi
    ON v.id_votacao = vi.id_votacao
INNER JOIN silver.votacoes vt
    ON v.id_votacao = vt.id_votacao;