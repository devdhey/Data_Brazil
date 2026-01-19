Descrição
---------

A pasta `beneficios` contém o pipeline e os artefatos relacionados ao conjunto de dados de benefícios sociais (ex.: Bolsa Família / programas sociais). O conteúdo principal inclui DAGs para orquestração, módulos de extração que comunicam com a API do provedor de dados, transformações para normalizar e padronizar os registros, e loaders para persistir os dados em um banco (ex.: Postgres).

Dados utilizados
--------------

Os dados utilizados representam informações públicas sobre benefícios sociais (pagamentos, beneficiários, códigos de programa, datas e valores). Os arquivos e módulos nesta pasta esperam trabalhar com os endpoints que retornam esses registros em formato JSON/CSV, e adaptam estruturas para o modelo de dados do projeto.

Acesso à API (sem expor segredos)
---------------------------------

- **Não inclua credenciais** no repositório. Use variáveis de ambiente ou um arquivo de configuração local ignorado pelo Git (por exemplo, `.env`).
- **Como obter acesso**: registre-se no provedor da API (ou solicite credenciais conforme o serviço) para receber sua `API_KEY`/`TOKEN`/usuário e senha.
- **onde achar o provedor da API**: No portal de dados governamentais ou site oficial do programa de benefícios sociais.
- **Como usar localmente**: crie um arquivo `.env` na raiz do seu ambiente com as chaves necessárias (ex.: `API_URL`, `API_KEY`). O código de extração (`api_bolsa_familia.py`) lê essas variáveis para autenticar chamadas.
- **Exemplo (local)**: adicione ao seu `.env` (NUNCA comitar):

  API_URL=https://seu-provedor-api.example
  API_KEY=seu_token_aqui

- **Boas práticas**: use um gerenciador de segredos para ambientes de produção (Vault, AWS Secrets Manager, Azure Key Vault) e certifique-se de que apenas serviços/usuários autorizados têm acesso.

Onde olhar no código
---------------------

- Orquestração: `dags/dag_bolsa_familia.py` contém a DAG do Airflow que orquestra as tarefas.
- Extração: `extract/api_bolsa_familia.py` implementa as chamadas à API e o uso das variáveis de ambiente para autenticação.
- Transformação: `transform/normalize_bolsa_familia.py` contém funções para normalizar colunas e tipos.
- Load: `load/postgres_loader_bolsa.py` insere os dados normalizados no banco.