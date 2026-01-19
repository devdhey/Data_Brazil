import sys
from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.hooks.base import BaseHook

sys.path.append("/opt/airflow/")
sys.path.append("/opt/airflow/extract/geografia_brasil")
sys.path.append("/opt/airflow/transform/geografia_brasil")
sys.path.append("/opt/airflow/load/geografia_brasil")


from extract_geo_brazil import (
    extract_estados_brazil, 
    extract_municipios_brazil, 
    extract_regioes_brazil
)
from transform_geo_brazil import transform_estados_brazil
from load_geo_brazil import load_to_postgres


#CONFIGURAÇÕES GERAIS

CONN_ID = "postgres-airflow"
SCHEMA_DESTINO = "geo_brazil"

# ======================================================
# DAG
# ======================================================

with DAG(
    dag_id="dag_geografia_brasil_principal",
    start_date=datetime(2024, 1, 1),
    schedule="@monthly",
    catchup=False,
    tags=["geografia", "infraestrutura", "estados"],
) as dag:

    # 1. Tarefa de Extração
    def task_extract_func():
        df_est = extract_estados_brazil()
        df_mun = extract_municipios_brazil()
        df_reg = extract_regioes_brazil()
        return {"estados": df_est, "municipios": df_mun, "regioes": df_reg}

    extract_task = PythonOperator(
        task_id="extrair_dados_brutos",
        python_callable=task_extract_func
    )

    # 2. Tarefa de Transformação
    def task_transform_func(ti):
        # Recupera os dados da tarefa anterior via XCom
        dfs = ti.xcom_pull(task_ids="extrair_dados_brutos")
        df_dim_est, df_fato_socio, df_dim_mun = transform_estados_brazil(
            dfs["estados"], dfs["municipios"], dfs["regioes"]
        )
        return {"dim_estado": df_dim_est, "fato_socio": df_fato_socio, "dim_municipio": df_dim_mun}

    transform_task = PythonOperator(
        task_id="transformacao_dimensional",
        python_callable=task_transform_func
    )

    # 3. Tarefa de Carga com Inteligência de Upsert
    def task_load_func(ti):
        dados_tratados = ti.xcom_pull(task_ids="transformacao_dimensional")
        conn = BaseHook.get_connection(CONN_ID)
        uri = f"postgresql+psycopg2://{conn.login}:{conn.password}@{conn.host}:{conn.port}/{conn.schema}"

        # Tudo agora usa Upsert para evitar duplicatas 
        # e manter as Views funcionando perfeitamente
        
        load_to_postgres(
            df=dados_tratados["dim_estado"], 
            table_name="dim_estado", 
            conn_uri=uri, 
            schema_name=SCHEMA_DESTINO, 
            conflict_columns=["codigo_uf"]
        )

        load_to_postgres(
            df=dados_tratados["dim_municipio"], 
            table_name="dim_municipio", 
            conn_uri=uri, 
            schema_name=SCHEMA_DESTINO, 
            conflict_columns=["codigo_municipio"]
        )

        load_to_postgres(
            df=dados_tratados["fato_socio"], 
            table_name="fato_estado_socioeconomia", 
            conn_uri=uri, 
            schema_name=SCHEMA_DESTINO, 
            conflict_columns=["codigo_uf"] # Impede duplicatas na Fato
        )

    load_task = PythonOperator(
        task_id="carregar_postgres",
        python_callable=task_load_func
    )


    extract_task >> transform_task >> load_task