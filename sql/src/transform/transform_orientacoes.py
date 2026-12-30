import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

SQL_TRANSFORM = """
INSERT INTO silver.orientacoes (
    id_votacao,
    sigla_partido_bloco,
    cod_partido_bloco,
    cod_tipo_lideranca,
    orientacao_voto,
    uri_partido_bloco,
    id_ingestao_bronze,
    atualizado_em
)
SELECT DISTINCT ON (id_votacao, payload->>'siglaPartidoBloco')
    id_votacao,
    payload->>'siglaPartidoBloco'                        AS sigla_partido_bloco,
    NULLIF(payload->>'codPartidoBloco', '')::INTEGER     AS cod_partido_bloco,
    NULLIF(payload->>'codTipoLideranca', '')             AS cod_tipo_lideranca,
    NULLIF(payload->>'orientacaoVoto', '')               AS orientacao_voto,
    NULLIF(payload->>'uriPartidoBloco', '')              AS uri_partido_bloco,
    id_ingestao                                          AS id_ingestao_bronze,
    NOW()                                                AS atualizado_em
FROM bronze.raw_orientacoes
WHERE NULLIF(payload->>'siglaPartidoBloco', '') IS NOT NULL
ORDER BY
    id_votacao,
    payload->>'siglaPartidoBloco',
    coletado_em DESC,
    id_ingestao DESC
ON CONFLICT (id_votacao, sigla_partido_bloco) DO UPDATE SET
    cod_partido_bloco  = EXCLUDED.cod_partido_bloco,
    cod_tipo_lideranca = EXCLUDED.cod_tipo_lideranca,
    orientacao_voto    = EXCLUDED.orientacao_voto,
    uri_partido_bloco  = EXCLUDED.uri_partido_bloco,
    id_ingestao_bronze = EXCLUDED.id_ingestao_bronze,
    atualizado_em      = NOW();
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
    print(f"Registros processados na silver.orientacoes: {afetados}")


if __name__ == "__main__":
    run()