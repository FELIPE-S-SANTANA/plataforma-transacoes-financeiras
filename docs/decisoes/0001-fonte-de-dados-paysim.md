# ADR 0001: PaySim como fonte de dados

- Status: aceito
- Data: 2026-12-29

## Contexto

O projeto é uma plataforma de dados de transações financeiras, a fim de identificar transações fraudulentas, deve ser utilizado processamento em PySpark, cargas em batch e streaming, testes de qualidade e um dashboard de fraude e volume.

A fonte de dados precisa:

- ter milhões de linhas, para justificar o uso do Spark;
- ter transações com tipo, valor, contas, saldos e uma marca de tempo;
- ter um rótulo de fraude, para os indicadores e alertas;
- poder ser usada em um repositório público, sem expor dados de pessoas.

## Decisão

Usar o PaySim, publicado no Kaggle como *Synthetic Financial Datasets For Fraud Detection* (<https://www.kaggle.com/datasets/ealaxi/paysim1>).

- Dados sintéticos, gerados por um simulador calibrado com registros de um serviço de mobile money de um país africano.
- Um arquivo CSV de cerca de 470 MB, com 6.362.620 linhas e 11 colunas.
- Simula 30 dias, em 744 passos de 1 hora (coluna `step`).
- Licença CC BY-SA 4.0, com crédito aos autores.

Crédito: E. A. Lopez-Rojas, A. Elmir e S. Axelsson, *PaySim: A financial mobile money simulator for fraud detection*, EMSS, 2016.

## Alternativas consideradas

- **Dados bancários reais:** descartados, porque são sigilosos e envolvem dados pessoais.
- **Outro dataset público, como o *Credit Card Fraud Detection* (ULB):** tem cerca de 285 mil linhas, pouco para o objetivo de volume, e a maioria das variáveis é anonimizada, o que limita as transformações de negócio.
- **Gerador próprio:** daria controle sobre volume e erros, mas exigiria tempo para criar e validar o simulador, fora do foco em engenharia de dados.

## Consequências

Positivas:

- Volume suficiente para praticar particionamento e desempenho no Spark.
- Sem risco de exposição de dados pessoais.
- A coluna `step` permite reproduzir as transações em ordem, na fase de streaming.

Limitações:

- Os dados são sintéticos, apenas para utilização como mock no projeto
- A fraude é rara (8.213 casos, cerca de 0,13%, em `TRANSFER` e `CASH_OUT`, a confirmar nos dados). Testes e dashboard precisam considerar esse desbalanceamento.
- As colunas de saldo podem não fechar com o valor da transação. A validação na silver deve sinalizar essas linhas em vez de descartá-las.
- `step` não é uma data real. Se uma data for necessária, ela será derivada e documentada como artificial.
- A licença CC BY-SA 4.0 exige crédito e, se os dados adaptados forem redistribuídos, a mesma licença.