# extrair dados do dataset "C:\Users\Dheymes Alves\Documents\Dheymes\Desenvolvimento\GitHub\Projetos\Brazil Data\datasets\estados_brazil.xls"
import pandas as pd
import openpyxl
import os 

# CAMINHOS DOS ARQUIVOS NO DOCKER
DATA_ESTADOS_PATH = "/opt/airflow/datasets/estados_brazil.xlsx"
DATA_MUNICIPIOS_PATH = "/opt/airflow/datasets/municipio_tse_ibge.csv"
DATA_REGIOES_PATH = "/opt/airflow/datasets/uf_regiao_brasil.csv"
# -----------------------------------------------------------------------
# ESTADOS BRASIL
#-----------------------------------------------------------------------

def extract_estados_brazil(): 
    return pd.read_excel(DATA_ESTADOS_PATH, engine='openpyxl', skiprows=2, nrows=28)

def extract_municipios_brazil():
    return pd.read_csv(DATA_MUNICIPIOS_PATH, encoding='latin1', sep=';')   

def extract_regioes_brazil():
    return pd.read_csv(DATA_REGIOES_PATH, sep=',')



