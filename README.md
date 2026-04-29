🛡️ Mini Fraud Sentinel: End-to-End Data Pipeline
O Mini Fraud Sentinel é um projeto de engenharia de dados que simula um ecossistema completo de detecção de fraudes em transações financeiras. O objetivo principal é demonstrar a orquestração de dados desde a geração sintética até a visualização final, utilizando ferramentas modernas de mercado.

🏗️ Arquitetura do Projeto
O pipeline segue o conceito de Data Lakehouse, onde combinamos a flexibilidade do Data Lake com a performance de um Data Warehouse.

Data Source (Gerador): Script Python utilizando a biblioteca Faker para gerar transações sintéticas (cartão de crédito, valores, categorias e flags de fraude).

Data Lake (Storage): AWS S3 servindo como camada Bronze, armazenando os arquivos brutos em formato .parquet.

Orchestration (Maestro): Apache Airflow gerenciando as tarefas, retentativas e garantindo a execução do fluxo.

Data Warehouse (Processamento): DuckDB atuando como motor analítico, realizando a limpeza (camada Silver) e persistindo os dados para consulta rápida.

Data Visualization: Streamlit para o Dashboard interativo de monitoramento de fraudes.

🚀 Tecnologias Utilizadas
Python 3.12

Apache Airflow (Orquestração)

DuckDB (Banco de dados analítico local)

AWS S3 (Armazenamento em Nuvem)

Pandas (Manipulação de dados)

Streamlit (Dashboarding)

WSL2 (Ubuntu) (Ambiente de desenvolvimento)

🔧 Desafios Técnicos e Soluções (Troubleshooting)
Como profissional de Suporte a Aplicações, apliquei técnicas de diagnóstico para superar obstáculos críticos durante o desenvolvimento:

Gestão de Concorrência no DuckDB: Implementação de conexões read_only=True no Streamlit para evitar travas no banco enquanto o Airflow realizava inserções de dados.

Persistência vs. Idempotência: Migração da lógica CREATE OR REPLACE para INSERT INTO, permitindo o acúmulo histórico de dados sem perda de registros.

Sincronização de Ambiente (WSL): Resolução de conflitos de caminhos absolutos entre o Scheduler do Airflow e a interface do Streamlit, garantindo que ambos consumissem a mesma "fonte da verdade".

Otimização de Memória: Configuração do Airflow em modo Standalone para operar dentro das restrições de hardware do WSL.

📂 Como Executar
1. Requisitos
Python 3.12+

Conta AWS e Bucket S3 configurado

WSL2 (recomendado)

2. Instalação
Bash
# Clonar o repositório
git clone https://github.com/Bruno-iwamura/mini-fraud-sentinel-s3-duckDB

# Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
3. Configuração
Crie um arquivo .env na raiz do projeto:

Snippet de código
AWS_ACCESS_KEY_ID=sua_chave
AWS_SECRET_ACCESS_KEY=seu_segredo
BUCKET_NAME=nome-do-seu-bucket
4. Execução
Airflow: export AIRFLOW_HOME=$(pwd)/airflow && airflow standalone

Dashboard: streamlit run src/app.py

📈 Próximos Passos
[ ] Implementar testes de qualidade de dados (Great Expectations).

[ ] Adicionar modelos de Machine Learning para predição de fraude.

[ ] Dockerizar a aplicação completa via Docker Compose.

Autor: Bruno - Analista de Suporte em transição para Engenharia de Dados.
