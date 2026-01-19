import sys
from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.hooks.base import BaseHook

# Adiciona o caminho do projeto no Python Path
sys.path.append("/opt/airflow/")
sys.path.append("/opt/airflow/extract/beneficios")
sys.path.append("/opt/airflow/transform/beneficios")
sys.path.append("/opt/airflow/load/beneficios")


from api_bolsa_familia import (
    extract_bolsa_familia,
    extract_auxilio_brasil,
    extract_novo_bolsa_familia,
)
from normalize_bolsa_familia import normalize_dataset
from postgres_loader_bolsa import load_to_postgres


# ----------------------------------------------------------------------
# Configurações gerais
# ----------------------------------------------------------------------
COD_IBGE = "5300108"
CONN_ID = "postgres-airflow"
TABLE_NAME = "bolsa_familia_hist"

# ----------------------------------------------------------------------
# Funções usadas na DAG
# ----------------------------------------------------------------------

def extract_all():
    df1 = extract_bolsa_familia(COD_IBGE)
    df2 = extract_auxilio_brasil(COD_IBGE)
    df3 = extract_novo_bolsa_familia(COD_IBGE)

    return (df1, df2, df3)


def transform_all(**context):
    df1, df2, df3 = context["ti"].xcom_pull(task_ids="extract_task")

    df1 = normalize_dataset(df1)
    df2 = normalize_dataset(df2)
    df3 = normalize_dataset(df3)

    import pandas as pd
    df_total = pd.concat([df1, df2, df3], ignore_index=True)

    return df_total


def load_all(**context):
    df_total = context["ti"].xcom_pull(task_ids="transform_task")
    conn = BaseHook.get_connection(CONN_ID)

    # Montagem manual da URI (sem __extra__)
    conn_uri = (
        f"postgresql+psycopg2://{conn.login}:{conn.password}"
        f"@{conn.host}:{conn.port}/{conn.schema}"
    )

    print("Conectando ao banco via:", conn_uri)

    load_to_postgres(df_total, TABLE_NAME, conn_uri)




# ----------------------------------------------------------------------
# DAG
# ----------------------------------------------------------------------
with DAG(
    dag_id="dag_bolsa_familia",
    start_date=datetime(2023, 1, 1),
    schedule="@monthly",
    catchup=False,
    tags=["beneficios", "bolsa_familia"],
):

    extract_task = PythonOperator(
        task_id="extract_task",
        python_callable=extract_all,
    )

    transform_task = PythonOperator(
        task_id="transform_task",
        python_callable=transform_all
    )

    load_task = PythonOperator(
        task_id="load_task",
        python_callable=load_all
    )

    extract_task >> transform_task >> load_task
