import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

SQL_TRANSFORM = """
INSERT INTO silver.votos (
    id_votacao,
    id_deputado,
    nome_deputado,
    sigla_partido,
    sigla_uf,
    id_legislatura,
    tipo_voto,
    data_registro_voto,
    email_deputado,
    url_foto,
    uri_deputado,
    uri_partido,
    id_ingestao_bronze,
    atualizado_em
)
SELECT DISTINCT ON (id_votacao, (payload->'deputado_'->>'id')::INTEGER)
    id_votacao,
    (payload->'deputado_'->>'id')::INTEGER                     AS id_deputado,
    payload->'deputado_'->>'nome'                              AS nome_deputado,
    payload->'deputado_'->>'siglaPartido'                      AS sigla_partido,
    payload->'deputado_'->>'siglaUf'                           AS sigla_uf,
    NULLIF(payload->'deputado_'->>'idLegislatura', '')::INTEGER AS id_legislatura,
    payload->>'tipoVoto'                                       AS tipo_voto,
    NULLIF(payload->>'dataRegistroVoto', '')::TIMESTAMP        AS data_registro_voto,
    payload->'deputado_'->>'email'                             AS email_deputado,
    payload->'deputado_'->>'urlFoto'                           AS url_foto,
    payload->'deputado_'->>'uri'                               AS uri_deputado,
    payload->'deputado_'->>'uriPartido'                        AS uri_partido,
    id_ingestao                                                AS id_ingestao_bronze,
    NOW()                                                      AS atualizado_em
FROM bronze.raw_votos
WHERE payload->'deputado_'->>'id' IS NOT NULL
ORDER BY
    id_votacao,
    (payload->'deputado_'->>'id')::INTEGER,
    coletado_em DESC,
    id_ingestao DESC
ON CONFLICT (id_votacao, id_deputado) DO UPDATE SET
    nome_deputado      = EXCLUDED.nome_deputado,
    sigla_partido      = EXCLUDED.sigla_partido,
    sigla_uf           = EXCLUDED.sigla_uf,
    id_legislatura     = EXCLUDED.id_legislatura,
    tipo_voto          = EXCLUDED.tipo_voto,
    data_registro_voto = EXCLUDED.data_registro_voto,
    email_deputado     = EXCLUDED.email_deputado,
    url_foto           = EXCLUDED.url_foto,
    uri_deputado       = EXCLUDED.uri_deputado,
    uri_partido        = EXCLUDED.uri_partido,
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
    print(f"Registros processados na silver.votos: {afetados}")


if __name__ == "__main__":
    run()