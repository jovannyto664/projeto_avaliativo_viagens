# Pipeline de Dados — Viagens a Serviço (Portal da Transparência 2025)

Projeto avaliativo de Engenharia e Análise de Dados com Python e PostgreSQL utilizando a **Arquitetura Medallion** (camadas Raw, Silver e Gold) sobre a base de Viagens a Serviço do Governo Federal (6 meses de 2025).

## Problema Resolvido

Os dados abertos do Portal da Transparência são disponibilizados em arquivos CSV brutos com formatação brasileira (separador `;`, encoding `latin-1`, vírgula decimal e datas `DD/MM/AAAA`), sem tipagem nem integridade referencial. Este pipeline automatiza a extração, preservação fiel na camada Raw, limpeza/tipagem/modelagem relacional na camada Silver e agregação analítica na camada Gold para responder perguntas de negócio sobre gastos públicos com viagens.

## Arquitetura e Tecnologias

- **Linguagem e Bibliotecas:** Python 3, `gdown`, `pandas`, `psycopg2-binary`, `SQLAlchemy`, `matplotlib`
- **Banco de Dados:** PostgreSQL
- **Camada Raw (`raw_viagem`, `raw_pagamento`, `raw_passagem`, `raw_trecho`):** cópia fiel dos CSVs com todas as colunas `VARCHAR` e carga em blocos idempotente (`TRUNCATE` + `INSERT`).
- **Camada Silver (`silver_viagem`, `silver_pagamento`, `silver_passagem`, `silver_trecho`):** tabelas tipadas (`DECIMAL`, `DATE`, `INT`), chaves primárias (`PRIMARY KEY`), chaves estrangeiras (`FOREIGN KEY`), restrições (`NOT NULL`, `CHECK`, `UNIQUE`) e colunas calculadas (`valor_total` e `duracao_dias`).
- **Camada Gold (`gold_pagamentos_orgao`, `vw_gold_trechos_transporte` e `3_analise.ipynb`):** tabela e VIEW agregadas com `JOIN + GROUP BY`, consultas SQL e gráficos de apoio à decisão.

## Estrutura do Projeto

- `config.py`: parâmetros do projeto e leitura de credenciais do `.env`
- `banco.py`: conexão e execução de comandos no PostgreSQL
- `.env.example`: modelo de variáveis de ambiente
- `0_criar_banco.sql`: criação do database `transparencia` e das 8 tabelas (Raw e Silver)
- `1_extrair.py`: download do `.zip` no Google Drive e carga na camada Raw
- `2_transformar.py`: limpeza, conversão de tipos, cálculos e carga na camada Silver
- `3_analise.ipynb`: consultas SQL, criação da camada Gold e gráficos das perguntas de negócio

## Como Executar

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Copie `.env.example` para `.env` e preencha suas credenciais do PostgreSQL.
3. Execute `0_criar_banco.sql` no PostgreSQL para criar o banco `transparencia` e as tabelas.
4. Execute a extração para a camada Raw:
   ```bash
   python 1_extrair.py
   ```
5. Execute a transformação para a camada Silver:
   ```bash
   python 2_transformar.py
   ```
6. Abra e execute todas as células do notebook `3_analise.ipynb`.

## Melhorias Futuras

- Orquestração agendada (Apache Airflow ou Prefect) para atualização periódica dos dados.
- Testes automatizados de qualidade de dados (ex.: Great Expectations ou pytest).
- Painel interativo (Streamlit ou Power BI) conectado diretamente à camada Gold.
