import hashlib
import json
import os
from dotenv import load_dotenv
import psycopg
from psycopg.types.json import Jsonb
import requests

load_dotenv()

BASE_URL = "https://dadosabertos.camara.leg.br/api/v2/votacoes"


def calcular_hash(payload: dict) -> str:
    canonico = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonico).hexdigest()


def buscar_votacoes(data_inicio: str, data_fim: str, pagina: int = 1, itens: int = 20):
    params = {
        "dataInicio": data_inicio,
        "dataFim": data_fim,
        "pagina": pagina,
        "itens": itens,
        "ordem": "DESC",
        "ordenarPor": "dataHoraRegistro",
    }
    resp = requests.get(BASE_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json(), params


def salvar_bronze(dados: dict, params: dict) -> int:
    inseridos = 0
    sql = """
        INSERT INTO bronze.raw_votacoes (
            origem_api, endpoint, id_externo, parametros_query, payload, hash_payload
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (hash_payload) DO NOTHING
        RETURNING id_ingestao;
    """
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    ) as conn:
        with conn.cursor() as cur:
            for item in dados.get("dados", []):
                payload_hash = calcular_hash(item)
                cur.execute(
                    sql,
                    (
                        "camara_dados_abertos",
                        "/api/v2/votacoes",
                        str(item.get("id")),
                        Jsonb(params),
                        Jsonb(item),
                        payload_hash,
                    ),
                )
                if cur.fetchone() is not None:
                    inseridos += 1
        conn.commit()
    return inseridos


if __name__ == "__main__":
    dados, params = buscar_votacoes("2026-01-01", "2026-03-31", pagina=1, itens=20)
    qtd = salvar_bronze(dados, params)
    print(f"Inseridos na bronze.raw_votacoes: {qtd}")