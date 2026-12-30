# ADR 0007: transformações só em PySpark, sem dbt

- Status: aceito
- Data: 2026-12-30

## Contexto

O plano previa dbt sobre o Databricks. Quando a decisão foi avaliada, a silver e a
gold já estavam implementadas e validadas em PySpark.

## Decisão

Não usar dbt neste projeto. Os testes de qualidade serão feitos com pytest e
PySpark local, no CI.

## Alternativas consideradas

- **Refazer a gold em dbt:** duplicaria um trabalho pronto e exigiria um SQL
  Warehouse, com consumo de crédito. O dbt já foi praticado no projeto 1.

## Consequências

- Uma só linguagem para as transformações e menos componentes.
- O projeto não demonstra dbt, nem os testes e a linhagem que ele oferece.
- Os testes no CI verificam a lógica com dados de exemplo, não os dados no Azure.