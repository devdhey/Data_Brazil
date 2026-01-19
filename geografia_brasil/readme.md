# Geografia Brasil

Resumo
-----

Este diretório contém o pipeline e os artefatos relacionados ao conjunto de dados geográficos do Brasil (ex.: estados). O principal arquivo de origem está em `datasets/estados_brazil.xls` e traz informações como UF, código IBGE e atributos demográficos, socioeconômicos e administrativos.

O objetivo deste README é explicar o que há na pasta, como os dados são modelados e como começar a usar o pipeline localmente.

Dados presentes
---------------

- Identificadores: UF, código IBGE.
- Atributos: gentílico, governador (ex.: 2023), capital, área territorial (km²), população (censo/estimada), densidade demográfica, matrículas no ensino fundamental, IDH, receitas e despesas, rendimento domiciliar per capita, total de veículos, entre outros.

Modelagem e fluxo
------------------

Os dados são preparados com modelagem dimensional: existem tabelas dimensão (atributos dos estados) e uma tabela fato para métricas principais. O processamento usa `pandas` para transformação e o Airflow para orquestrar as etapas ETL (Extract → Transform → Load).

- Tabela fato sugerida: `estados_brasil_fato` (chave: UF, código IBGE).
- Dimensões: `dim_estado`, `dim_tempo` (quando aplicável), etc.

Considerações técnicas
----------------------

- Evite passar DataFrames muito grandes via XCom no Airflow (o backend de metadados persiste esses valores). Para volumes grandes, grave artefatos intermediários em arquivos (`.parquet`) ou em um storage acessível pelo cluster e leia-os na etapa seguinte.
- Para conjuntos pequenos (Estados/Municípios), o fluxo direto em memória com `pandas` funciona bem.

Onde procurar o código
-----------------------

- DAGs: `dags/dag_geo_brazil.py` — orquestração do pipeline.
- Extração: `extract/extract_geo_brazil.py` — leitura e ingestão de fontes.
- Transformação: `transform/transform_geo_brazil.py` — limpeza e normalização.
- Load: `load/load_geo_brazil.py` — persistência no banco.


descrição do dataset estados_brazil.xls 
-------------------------
Fontes:
`Área Territorial`: Área territorial brasileira 2022. Rio de Janeiro: IBGE, 2023
`População no último censo`: Censo 2022: População e Domicílios - Primeiros Resultados - Atualizado em 22/12/2023
`Densidade demográfica`: Censo 2022: População e Domicílios - Primeiros Resultados - Atualizado em 22/12/2023
`População estimada`: IBGE, Diretoria de Pesquisas, Coordenação de População e Indicadores Sociais, Estimativas da população residente com data de referência 1o de julho de 2024
`IDH Índice de desenvolvimento humano`: Programa das Nações Unidas para o Desenvolvimento - PNUD
`Matrículas no ensino fundamental`: INSTITUTO NACIONAL DE ESTUDOS E PESQUISAS EDUCACIONAIS ANÍSIO TEIXEIRA. Sinopse Estatística da Educação Básica 2018. Brasília: Inep, 2019. Disponível em. Acesso em: 10 05. 2019.
`Total de veículos`: Ministério da Infraestrutura, Departamento Nacional de Trânsito - DENATRAN - 2018
`Total de receitas brutas realizadas`: Siconfi: Sistema de Informações Contábeis e Fiscais do Setor Público Brasileiro. Brasília, DF, [2023]. Disponível em: https://siconfi.tesouro.gov.br/siconfi/pages/public/consulta_finbra/finbra_list.jsf. Acesso em: jun. 2024, Contas anuais. Receitas orçamentárias realizadas (Anexo I-C) 2023 e Despesas orçamentárias empenhadas (Anexo I-D) 2023. In: Brasil. Secretaria do Tesouro Nacional
`Total de despesas brutas empenhadas`: Siconfi: Sistema de Informações Contábeis e Fiscais do Setor Público Brasileiro. Brasília, DF, [2023]. Disponível em: https://siconfi.tesouro.gov.br/siconfi/pages/public/consulta_finbra/finbra_list.jsf. Acesso em: jun. 2024, Contas anuais. Receitas orçamentárias realizadas (Anexo I-C) 2023 e Despesas orçamentárias empenhadas (Anexo I-D) 2023. In: Brasil. Secretaria do Tesouro Nacional
`Rendimento mensal domiciliar per capita`: IBGE, Diretoria de Pesquisas, Coordenação de Trabalho e Rendimento, Pesquisa Nacional por Amostra de Domicílios Contínua - PNAD Contínua - 2020