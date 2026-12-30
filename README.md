# Plataforma de dados de transações financeiras

Projeto de estudo e portfólio em engenharia de dados: uma plataforma de ponta a ponta, no Azure, sobre milhões de transações financeiras **sintéticas**, com cargas em batch e streaming, testes de qualidade, observabilidade e um dashboard de fraude e volume.

> O projeto está no início. A arquitetura abaixo é o plano, e a seção [Status](#status) mostra o que já existe.

## Arquitetura planejada

```
PaySim (CSV)
   │
   ├── Batch ──► ADLS Gen2 (bronze) ──► PySpark (silver) ──► PySpark/dbt (gold) ──► Dashboard
   │
   └── Streaming ──► Kafka (local, Docker) ──► Spark Structured Streaming ──► alertas de fraude
```

| Componente | Escolha |
|---|---|
| Armazenamento | Azure Data Lake Storage Gen2, tabelas em Delta |
| Processamento | PySpark no Azure Databricks (serverless) |
| Transformações | dbt sobre o Databricks (a confirmar) |
| Orquestração | Apache Airflow local, em Docker |
| Streaming | Kafka local, em Docker. O local de execução do Spark no streaming ainda está em aberto |
| Dashboard | Databricks Dashboard |
| CI | GitHub Actions, com Ruff e pytest |

## Dados

A fonte é o [PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1), um simulador de transações de *mobile money*, com cerca de 6,3 milhões de linhas. **Os dados são sintéticos**, e as conclusões sobre fraude não valem para o mundo real.

O arquivo não é versionado neste repositório. A escolha está explicada no [ADR 0001](docs/decisoes/0001-fonte-de-dados-paysim.md).

Crédito: E. A. Lopez-Rojas, A. Elmir e S. Axelsson, *PaySim: A financial mobile money simulator for fraud detection*, EMSS, 2016. Licença dos dados: CC BY-SA 4.0.

## Status

- [x] Fase 0: base do projeto
- [ ] Fase 1: armazenamento e ingestão
- [ ] Fase 2: camadas silver e gold
- [ ] Fase 3: dbt e testes de qualidade
- [ ] Fase 4: orquestração com Airflow
- [ ] Fase 5: observabilidade
- [ ] Fase 6: streaming
- [ ] Fase 7: dashboard e entrega

## Estrutura

```
docs/decisoes/       registros de decisão (ADRs)
src/ingestao/        carga do CSV para a bronze
src/transformacao/   camadas silver e gold
tests/               testes automatizados
.github/workflows/   CI
```

## Como rodar as verificações

Com Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate        # Git Bash no Windows: source .venv/Scripts/activate
                                 # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Uso de IA

Este projeto usa IA (Claude) como copiloto. O código é escrito pelo autor, com orientação da IA.