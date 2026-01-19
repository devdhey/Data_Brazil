import requests
import pandas as pd
from datetime import datetime
import dotenv
import os

dotenv.load_dotenv("/opt/airflow/.env")

api_key = os.getenv("API_KEYS")
api_values = os.getenv("API_VALUES")


BASE_URL = "https://api.portaldatransparencia.gov.br/api-de-dados"



# ----------------------------------------------------------------------
# Função que gera meses entre dois períodos
# ----------------------------------------------------------------------
def generate_month_range(start_year, start_month, end_year, end_month):
    current = datetime(start_year, start_month, 1)
    end = datetime(end_year, end_month, 1)

    while current <= end:
        yield current.strftime("%Y%m")
        current = datetime(current.year + (current.month // 12), (current.month % 12) + 1, 1)


# ----------------------------------------------------------------------
# Função genérica de extração
# ----------------------------------------------------------------------
def extract_transparencia(endpoint, cod_ibge, meses, programa_nome):
    url = f"{BASE_URL}/{endpoint}"

    all_rows = []

    for mes in meses:
        params = {
            "codigoIbge": cod_ibge,
            "mesAno": mes,
            "pagina": 1
        }

        headers = {
            "Accept": "application/json",
            api_key: api_values
        }

        resp = requests.get(url, params=params, headers=headers)

        if resp.status_code != 200:
            print(f"Erro {resp.status_code} no mês {mes}")
            continue

        dados = resp.json()

        for row in dados:
            row["programa"] = programa_nome
            all_rows.append(row)

    return pd.DataFrame(all_rows)


# ----------------------------------------------------------------------
# EXTRACTS INDIVIDUAIS
# ----------------------------------------------------------------------

def extract_bolsa_familia(cod_ibge):
    # Histórico antigo (Janeiro 2017 a Outubro 2021)
    meses = list(generate_month_range(2017, 1, 2021, 10))
    return extract_transparencia(
        "bolsa-familia-por-municipio",
        cod_ibge,
        meses,
        "Bolsa Família"
    )


def extract_auxilio_brasil(cod_ibge):
    # Auxílio Brasil (Nov 2021 a Fev 2023)
    meses = list(generate_month_range(2021, 11, 2023, 2))
    return extract_transparencia(
        "auxilio-brasil-por-municipio",
        cod_ibge,
        meses,
        "Auxílio Brasil"
    )


def extract_novo_bolsa_familia(cod_ibge):
    # Novo Bolsa Família (Mar 2023 em diante)
    meses = list(generate_month_range(2023, 3, 2025, 10))
    return extract_transparencia(
        "novo-bolsa-familia-por-municipio",
        cod_ibge,
        meses,
        "Novo Bolsa Família"
    )
