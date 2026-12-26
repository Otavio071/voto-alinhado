import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

SQL_TRANSFORM = """
INSERT INTO silver.votacoes (
    id_votacao,
    uri,
    data_votacao,
    data_hora_registro,
    sigla_orgao,
    uri_orgao,
    uri_evento,
    aprovacao,
    descricao,
    proposicao_objeto,
    uri_proposicao_objeto,
    id_ingestao_bronze,
    atualizado_em
)
SELECT DISTINCT ON (payload->>'id')
    payload->>'id'                                  AS id_votacao,
    payload->>'uri'                                 AS uri,
    NULLIF(payload->>'data', '')::DATE              AS data_votacao,
    NULLIF(payload->>'dataHoraRegistro', '')::TIMESTAMP AS data_hora_registro,
    payload->>'siglaOrgao'                          AS sigla_orgao,
    payload->>'uriOrgao'                            AS uri_orgao,
    payload->>'uriEvento'                           AS uri_evento,
    NULLIF(payload->>'aprovacao', '')::SMALLINT     AS aprovacao,
    payload->>'descricao'                           AS descricao,
    payload->>'proposicaoObjeto'                    AS proposicao_objeto,
    payload->>'uriProposicaoObjeto'                 AS uri_proposicao_objeto,
    id_ingestao                                     AS id_ingestao_bronze,
    NOW()                                           AS atualizado_em
FROM bronze.raw_votacoes
WHERE payload->>'id' IS NOT NULL
ORDER BY payload->>'id', coletado_em DESC, id_ingestao DESC
ON CONFLICT (id_votacao) DO UPDATE SET
    uri                   = EXCLUDED.uri,
    data_votacao          = EXCLUDED.data_votacao,
    data_hora_registro    = EXCLUDED.data_hora_registro,
    sigla_orgao           = EXCLUDED.sigla_orgao,
    uri_orgao             = EXCLUDED.uri_orgao,
    uri_evento            = EXCLUDED.uri_evento,
    aprovacao             = EXCLUDED.aprovacao,
    descricao             = EXCLUDED.descricao,
    proposicao_objeto     = EXCLUDED.proposicao_objeto,
    uri_proposicao_objeto = EXCLUDED.uri_proposicao_objeto,
    id_ingestao_bronze    = EXCLUDED.id_ingestao_bronze,
    atualizado_em         = NOW();
"""


def run():
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_TRANSFORM)
            afetados = cur.rowcount
        conn.commit()
    print(f"Registros processados na silver.votacoes: {afetados}")


if __name__ == "__main__":
    run()