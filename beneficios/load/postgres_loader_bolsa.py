from sqlalchemy import create_engine


def load_to_postgres(df, table_name, conn_uri):
    if df.empty:
        print("DataFrame vazio. Nada para carregar.")
        return

    engine = create_engine(conn_uri)

    df.to_sql(
        table_name,
        engine,
        schema="beneficios_brazil",
        if_exists="append",
        index=False
    )

    print(f"{len(df)} linhas inseridas em {table_name}")


#Airflow Connection → apenas conexão

#SQLAlchemy Engine → conecta no database

#to_sql(schema=...) → define o destino lógico
#se for adicionar em outro schema add schema = <nome>

#Loader é infraestrutura.
#DAG é decisão de negócio.

