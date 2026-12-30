import hashlib
import json
import os
from dotenv import load_dotenv
import psycopg
from psycopg.types.json import Jsonb
import requests

load_dotenv()


def calcular_hash(id_votacao: str, payload: dict) -> str:
    base = {"id_votacao": id_votacao, "payload": payload}
    canonico = json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonico).hexdigest()


def buscar_ids_votacoes_nominais(conn) -> list[str]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT DISTINCT id_votacao
            FROM silver.votos
            ORDER BY id_votacao;
            """
        )
        return [row[0] for row in cur.fetchall()]


def extrair_e_salvar_orientacoes():
    sql_insert = """
        INSERT INTO bronze.raw_orientacoes (
            id_votacao, origem_api, endpoint, payload, hash_payload
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (hash_payload) DO NOTHING
        RETURNING id_ingestao;
    """
    total_inseridos = 0

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    ) as conn:
        ids = buscar_ids_votacoes_nominais(conn)
        print(f"Buscando orientações para {len(ids)} votações nominais...")

        with conn.cursor() as cur:
            for id_votacao in ids:
                endpoint = f"/api/v2/votacoes/{id_votacao}/orientacoes"
                url = f"https://dadosabertos.camara.leg.br{endpoint}"
                resp = requests.get(url, timeout=30)
                resp.raise_for_status()
                dados = resp.json().get("dados", [])

                inseridos_votacao = 0
                for item in dados:
                    payload_hash = calcular_hash(id_votacao, item)
                    cur.execute(
                        sql_insert,
                        (
                            id_votacao,
                            "camara_dados_abertos",
                            endpoint,
                            Jsonb(item),
                            payload_hash,
                        ),
                    )
                    if cur.fetchone() is not None:
                        inseridos_votacao += 1
                        total_inseridos += 1

                print(f"  - {id_votacao}: {len(dados)} retornadas, {inseridos_votacao} novas")
        conn.commit()

    print(f"Total inseridas na bronze.raw_orientacoes: {total_inseridos}")


if __name__ == "__main__":
    extrair_e_salvar_orientacoes()