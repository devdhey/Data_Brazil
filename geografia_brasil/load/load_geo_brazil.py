import pandas as pd
from sqlalchemy import create_engine, text

def load_to_postgres(df, table_name, conn_uri, schema_name="geo_brazil", conflict_columns=None):
    if df.empty:
        print(f"⚠️ DataFrame para {table_name} vazio. Nada para carregar.")
        return

    engine = create_engine(conn_uri)
    df.columns = [c.lower() for c in df.columns]
    stage_table_name = f"stg_{table_name}"
    
    try:
        # Carregar dados para a tabela de STAGE
        # O pandas gerencia sua própria conexão aqui, não precisa mudar.
        df.to_sql(
            name=stage_table_name,
            con=engine,
            schema=schema_name,
            if_exists="replace",
            index=False
        )

        # Lógica de Carga Final
        if not conflict_columns:
            # Append simples
            df.to_sql(name=table_name, con=engine, schema=schema_name, if_exists="append", index=False)
            print(f"✅ Append concluído em {table_name}")
        else:
            # Lógica de UPSERT (ON CONFLICT) usando engine.begin()
            columns = [f'"{c}"' for c in df.columns]
            update_columns = [c for c in df.columns if c not in conflict_columns]
            
            insert_cols = ", ".join(columns)
            select_cols = ", ".join(columns)
            conflict_cols = ", ".join([f'"{c}"' for c in conflict_columns])
            update_set = ", ".join([f'"{c}" = EXCLUDED."{c}"' for c in update_columns])

            sql_upsert = f"""
                INSERT INTO {schema_name}."{table_name}" ({insert_cols})
                SELECT {select_cols} FROM {schema_name}."{stage_table_name}"
                ON CONFLICT ({conflict_cols})
                DO UPDATE SET {update_set};
            """

            # O engine.begin() faz o commit automaticamente ao sair do bloco
            with engine.begin() as conn:
                conn.execute(text(sql_upsert))
            
            print(f"✅ Upsert concluído em {schema_name}.{table_name}")

        # Limpeza da stage
        with engine.begin() as conn:
            conn.execute(text(f'DROP TABLE IF EXISTS {schema_name}."{stage_table_name}"'))

    except Exception as e:
        print(f"❌ Erro na carga de {table_name}: {e}")
        raise

def run_sql_script(conn_uri, sql_query):
    engine = create_engine(conn_uri)
    with engine.begin() as conn:
        conn.execute(text(sql_query))