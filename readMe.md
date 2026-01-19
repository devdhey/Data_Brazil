# Brazil Data

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Airflow](https://img.shields.io/badge/Apache%20Airflow-2.0+-red.svg)](https://airflow.apache.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Visão Geral

Este repositório demonstra uma arquitetura de dados escalável para projetos de engenharia de dados no Brasil. O foco é na organização modular por domínios de dados (temas), utilizando pipelines ETL orquestrados pelo Apache Airflow, com persistência em bancos de dados como PostgreSQL e visualização via Apache Superset.

O projeto aplica melhores práticas de arquitetura de dados, incluindo separação por domínio, camadas ETL bem definidas, contratos de dados e convenções de nomenclatura, visando manutenibilidade, escalabilidade, testabilidade e reuso entre equipes e conjuntos de dados.

## Arquitetura

### Diagrama Conceitual

```
[Fontes de Dados] → [Extract] → [Transform] → [Load] → [Data Warehouse]
       ↓
[Orquestração: Airflow DAGs]
       ↓
[Visualização: Superset Dashboards]
```

- **Separação por Domínios**: Cada tema de dados (benefícios, geografia, mercado, etc.) tem sua própria pasta com módulos ETL independentes.
- **Orquestração Centralizada**: Airflow é isolado em container separado para reutilização entre projetos.
- **Visualização Isolada**: Superset em container dedicado para dashboards compartilhados.
- **Persistência**: Dados carregados em PostgreSQL, seguindo modelagem dimensional/star schema.

### Componentes Principais

- **ETL por Tema**: Módulos `extract/`, `transform/`, `load/` por domínio.
- **DAGs Airflow**: Orquestração de tarefas em `dags/`.
- **Configuração**: Variáveis de ambiente e arquivos `.env` para segredos.
- **Testes**: Scripts em `tests/` para validação de pipelines.

## Estrutura do Projeto

```
brazil_data/
│
├── beneficios/                    # Domínio: Benefícios Sociais
│   ├── dags/                      # DAGs Airflow para Bolsa Família
│   ├── extract/                   # Extração de APIs
│   ├── transform/                 # Normalização de dados
│   └── load/                      # Persistência em banco
│
├── geografia_brasil/              # Domínio: Geografia Brasileira
│   ├── dags/                      # DAGs para dados geo
│   ├── extract/                   # Leitura de arquivos XLS
│   ├── transform/                 # Modelagem dimensional
│   └── load/                      # Load para DW
│
├── datasets/                      # Arquivos de dados estáticos
├── config/                        # Configurações globais
├── logs/                          # Logs de execução
├── plugins/                       # Plugins Airflow customizados
├── venv_data_brazil/              # Ambiente virtual Python
├── docker-compose.yml             # Containers Docker Postgres
├── tests.py                       # Testes unitários/integração
```

## Pré-requisitos

- Python 3.8+
- Docker & Docker Compose (para Airflow/Superset)
- PostgreSQL (ou outro banco compatível)
- Git

## Instalação

1. **Clone o repositório**:
   ```bash
   git clone https://github.com/seu-usuario/brazil-data.git
   cd brazil-data
   ```

2. **Configure o ambiente virtual**:
   ```bash
   python -m venv venv_data_brazil
   source venv_data_brazil/bin/activate  # Linux/Mac
   # ou venv_data_brazil\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

3. **Suba os containers**:
   ```bash
   docker-compose up -d
   ```
   Irá subir apenas o PostgreSQL. Suba o Docker-compose para Airflow/Superset conforme necessário, lembre-se de configurar variáveis de ambiente do Airflow, e seus respectivos caminhos para conseguir identificar as Dags no Volumes.

4. **Configure os volumes do Airflow** (se estiver usando Docker Compose para o Airflow):
   
   Atualize seu `docker-compose_airflow.yml` do Airflow para montar seus DAGs e módulos ETL:
   ```yaml
   volumes:
     - ${AIRFLOW_PROJ_DIR:-.}/dags:/opt/airflow/dags
     - ${AIRFLOW_PROJ_DIR:-.}/logs:/opt/airflow/logs
     - ${AIRFLOW_PROJ_DIR:-.}/config:/opt/airflow/config
     - ${AIRFLOW_PROJ_DIR:-.}/plugins:/opt/airflow/plugins
     # Montar domínios do projeto
     - ./beneficios/dags:/opt/airflow/dags/beneficios
     - ./beneficios/extract:/opt/airflow/extract/beneficios
     - ./beneficios/transform:/opt/airflow/transform/beneficios
     - ./beneficios/load:/opt/airflow/load/beneficios
     - ./geografia_brasil/dags:/opt/airflow/dags/geografia_brasil
     - ./geografia_brasil/extract:/opt/airflow/extract/geografia_brasil
     - ./geografia_brasil/transform:/opt/airflow/transform/geografia_brasil
     - ./geografia_brasil/load:/opt/airflow/load/geografia_brasil
     - ./datasets:/opt/airflow/datasets
   ``` 

## Configuração

1. **Variáveis de Ambiente**: Copie `.env.template` para `.env` e preencha com suas credenciais (APIs, bancos, etc.). Nunca commite o `.env` real.

   Exemplo:
   ```
   DB_HOST=localhost
   DB_USER=seu_usuario
   DB_PASS=sua_senha
   API_KEY_BENEFICIOS=seu_token
   ```

2. **Banco de Dados**: Configure o PostgreSQL e execute os DDLs em `config/ddl.sql` para criar tabelas.

3. **Airflow**: Acesse `http://localhost:8080` para gerenciar DAGs. Configure conexões para bancos/APIs.

## Configuração do Banco de Dados no Airflow

⚠️ **Importante**: Ao conectar o PostgreSQL no Airflow via Connections, use `host.docker.internal` em vez de `localhost`, seguido pela porta definida no `docker-compose.yml`:

```
Host: host.docker.internal
Port: 5437 (ou conforme configurado no docker-compose do postgres)
Database: seu_banco
Login: seu_usuario
Password: sua_senha
```

Isso é necessário porque o Airflow roda em container Docker e precisa acessar o banco também containerizado.

- 
## Uso

### Executando Pipelines

- Para produção, use as DAGs no Airflow UI ou via CLI:
  ```bash
  airflow dags unpause dag_bolsa_familia
  ```

### Adicionando Novos Domínios

1. Crie uma nova pasta `novo_dominio/` com subpastas `dags/`, `extract/`, `transform/`, `load/`.
2. Implemente os módulos seguindo o padrão existente.
3. Adicione a DAG correspondente e configure no Airflow.

### Visualização

Acesse Superset em `http://localhost:8088` para criar dashboards com os dados carregados.

## Desenvolvimento

### Convenções

- **Nomenclatura**: snake_case para arquivos/funções, PascalCase para classes.
- **Contratos de Dados**: Documente schemas esperados em cada módulo.
- **Testes**: Escreva testes para cada etapa ETL.
- **Logs**: Use logging estruturado para rastreamento.

### Contribuição

1. Fork o projeto.
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`).
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`).
4. Push para a branch (`git push origin feature/nova-funcionalidade`).
5. Abra um Pull Request.

## Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

## Contato

Para dúvidas ou sugestões, abra uma issue no GitHub ou entre em contato com a equipe de desenvolvimento.

