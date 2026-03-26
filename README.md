# Teste Técnico Python - ETL + FastAPI + Dagster

Implementação completa do teste técnico solicitado, contendo:

- Banco `Fonte` em PostgreSQL com série temporal de 1 minuto por 10 dias.
- API em FastAPI para expor dados do banco `Fonte` com filtro temporal e seleção de variáveis.
- Banco `Alvo` em PostgreSQL com tabelas `signal` e `data`, criado via SQLAlchemy.
- Script ETL em Python (`httpx` + `pandas` + `sqlalchemy`) para agregação 10-minutal.
- Orquestração com Dagster (resources, asset particionado diário, job e schedule).

## Periodo de dados no banco Fonte

Os dados são gerados automaticamente na inicialização da API com o seguinte periodo:

- Inicio: `2025-01-01T00:00:00`
- Fim: `2025-01-10T23:59:00`
- Frequencia: `1 minuto`

## Estrutura

- `src/api/main.py`: API do conector para o banco Fonte.
- `src/db/source_models.py`: Modelo SQLAlchemy do banco Fonte.
- `src/db/target_models.py`: Modelos SQLAlchemy do banco Alvo.
- `src/db/setup.py`: Criação de schema e seed de dados auxiliares.
- `src/etl/pipeline.py`: ETL (extract, transform, load).
- `src/etl/run_etl.py`: CLI para executar ETL manualmente.
- `src/orchestration/definitions.py`: Definições Dagster.
- `docker-compose.yml`: serviços completos.

## Como rodar

### 1) Preparar variaveis de ambiente

Arquivo `.env`:

```bash
cp .env.example .env
```

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

### 2) Subir infraestrutura

```bash
docker compose up -d --build
```

Serviços:

- API: `http://localhost:8000`
- Health da API: `http://localhost:8000/health`
- Dagster UI: `http://localhost:3000`
- PostgreSQL Fonte: `localhost:5433`
- PostgreSQL Alvo: `localhost:5434`

## Uso da API (Conector)

### Consultar por intervalo e variaveis

Exemplo:

```bash
curl "http://localhost:8000/data?start_time=2025-01-03T00:00:00&end_time=2025-01-03T00:30:00&variables=wind_speed&variables=power"
```

### Consultar por dia (rota extra)

```bash
curl "http://localhost:8000/data/day/2025-01-03?variables=wind_speed&variables=power"
```

## Executar ETL manualmente

Dentro do container da aplicação:

```bash
docker compose exec api python -m src.etl.run_etl --date 2025-01-03
```

O ETL:

1. Lê `wind_speed` e `power` da API para o dia informado.
2. Agrega para janela de 10 minutos com `mean`, `min`, `max`, `std`.
3. Grava no banco Alvo na tabela `data`, relacionando com `signal`.

## Dagster

- Asset particionado diário: `daily_etl_asset`
- Job: `daily_etl_job`
- Schedule: diário às `01:00 UTC`

Na UI do Dagster, materialize partições como `2025-01-01`, `2025-01-02`, etc.

## Observacoes

- O banco Alvo é criado via SQLAlchemy com relacionamento entre `signal` e `data`.
- Sinais auxiliares são inseridos automaticamente:
  - `wind_speed_mean`, `wind_speed_min`, `wind_speed_max`, `wind_speed_std`
  - `power_mean`, `power_min`, `power_max`, `power_std`
