import pandas as pd

def transform_estados_brazil(df_geral_estados, df_municipios_brazil, df_geral_regioes):
    # --- Limpeza Prévia de Colunas ---
    # Remove espaços extras e quebras de linha que o Excel costuma trazer
    df_geral_estados.columns = [str(c).strip().replace('\n', ' ') for c in df_geral_estados.columns]

    # --- Renomeação ---
    # Usamos uma lógica de 'se o texto estiver contido no nome' para evitar erros de tags HTML
    new_cols = {}
    mapping = {
        'UF [-]': 'NOME_UF',
        'Código [-]': 'CODIGO_UF',
        'Gentílico': 'GENTILICO',
        'Governador': 'GOVERNADOR_2023',
        'Capital': 'CAPITAL_2010',
        'Área Territorial': 'AREA_TERRITORIAL_KM_2024',
        'População no último censo': 'POPULACAO_PESSOA_CENSO_2022',
        'Densidade demográfica': 'DENSIDADE_DEMOGRAFICA_HAB_KM_2022',
        'População estimada': 'POPULACAO_ESTIMADA_PESSOAS_2025',
        'ensino fundamental': 'EN_FUNDAMENTAL_MATRICULAS_2024',
        'IDH': 'IDH_2021',
        'receitas brutas': 'RECEITA_BRUTA_2024',
        'despesas brutas': 'DESPESA_BRUTA_2024',
        'Rendimento mensal': 'RENDIMENTO_MENSAL_DOMICILIAR_2024',
        'veículos': 'VEICULOS_2024'
    }

    # Percorre as colunas atuais e verifica se alguma chave do mapping está nela
    for col in df_geral_estados.columns:
        for key, value in mapping.items():
            if key.lower() in col.lower():
                new_cols[col] = value

    df_geral_estados = df_geral_estados.rename(columns=new_cols)

    print(f"Colunas detectadas após rename: {df_geral_estados.columns.tolist()}")

    # --- Preparação das tabelas auxiliares (Sigla e Região) ---
    df_sigla_estado = df_municipios_brazil[['CD_UF_IBGE', 'SG_UF']].rename(
        columns={'CD_UF_IBGE': 'CODIGO_UF', 'SG_UF': 'SIGLA_UF'}
    ).drop_duplicates()
    
    df_dim_regiao = df_geral_regioes[['codigo_uf', 'regiao']].rename(
        columns={'codigo_uf': 'CODIGO_UF', 'regiao': 'REGIAO'}
    )


    # --- Merges ---
    df_final = df_geral_estados.merge(df_sigla_estado, on="CODIGO_UF", how="left")
    
    # --- Separação Dimensional ---
    df_estados_brasil = df_final[['CODIGO_UF','SIGLA_UF','NOME_UF','GENTILICO', 'CAPITAL_2010']]
    
    # Seleção da Fato (Agora com garantia de que as colunas existem)
    cols_fato = [
        'CODIGO_UF','AREA_TERRITORIAL_KM_2024','POPULACAO_PESSOA_CENSO_2022',
        'DENSIDADE_DEMOGRAFICA_HAB_KM_2022','POPULACAO_ESTIMADA_PESSOAS_2025',
        'EN_FUNDAMENTAL_MATRICULAS_2024','IDH_2021', 'RECEITA_BRUTA_2024',
        'DESPESA_BRUTA_2024', 'RENDIMENTO_MENSAL_DOMICILIAR_2024', 'VEICULOS_2024'
    ]

    
    df_socioeconomia_estados = df_final[cols_fato].copy() # Tabela fato socioeconômica
    df_estados_brasil_all = df_estados_brasil.merge(df_dim_regiao, on="CODIGO_UF", how="left") #tabela dimensão estados completa

    #adicionando tabela de municipios 
    df_municipios = df_municipios_brazil[['CD_UF_IBGE', 'CD_MUNICIPIO_IBGE', 'NM_MUNICIPIO_IBGE']].rename(columns={'CD_UF_IBGE': 'CODIGO_UF', 'CD_MUNICIPIO_IBGE': 'CODIGO_MUNICIPIO', 'NM_MUNICIPIO_IBGE': 'NOME_MUNICIPIO'})
    df_dim_municipio = df_municipios.drop_duplicates() #tabela dimensão municipios

    return df_estados_brasil_all, df_socioeconomia_estados, df_dim_municipio