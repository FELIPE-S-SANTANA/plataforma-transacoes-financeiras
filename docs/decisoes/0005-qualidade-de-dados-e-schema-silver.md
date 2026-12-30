# ADR 0005: qualidade de dados e schema da silver

- Status: proposto
- Data: 2026-12-30

## Contexto

O perfilamento da bronze (6.362.620 linhas) mostrou:

| Tipo | Linhas | Fraudes | Saldo de origem não fecha | % |
|---|---|---|---|---|
| CASH_OUT | 2.237.500 | 4.116 | 1.981.123 | 88,5% |
| TRANSFER | 532.909 | 4.097 | 507.529 | 95,2% |
| PAYMENT | 2.151.495 | 0 | 1.101.124 | 51,2% |
| DEBIT | 41.432 | 0 | 11.786 | 28,4% |
| CASH_IN | 1.399.284 | 0 | 33 | menos de 0,01% |

- Nenhum valor das colunas numéricas falha na conversão.
- Não há linhas repetidas nas 11 colunas originais.
- As 8.213 fraudes estão apenas em `TRANSFER` e `CASH_OUT`.
- O saldo de origem não fecha em cerca de 56,6% das linhas.

## Decisão

### Regras que interrompem a carga

A silver não é gravada se houver:

- valor nulo ou que não possa ser convertido em uma coluna;
- `type` fora dos cinco valores conhecidos;
- valor ou saldo negativo;
- `isFraud` ou `isFlaggedFraud` diferente de `0` e `1`.

### Regra que apenas sinaliza

O saldo de origem que não fecha **não descarta a linha**. A coluna `saldo_origem_consistente` registra o resultado, com tolerância de 0,01. `CASH_IN` soma o valor ao saldo, e os demais tipos subtraem.

### Duplicatas

Remover linhas repetidas nas 11 colunas originais. Hoje não há nenhuma, e a regra protege cargas futuras.

### Schema da silver

| Bronze | Silver | Tipo |
|---|---|---|
| `step` | `passo` | int |
| `type` | `tipo` | string |
| `amount` | `valor` | decimal(18,2) |
| `nameOrig` | `conta_origem` | string |
| `oldbalanceOrg` | `saldo_origem_antes` | decimal(18,2) |
| `newbalanceOrig` | `saldo_origem_depois` | decimal(18,2) |
| `nameDest` | `conta_destino` | string |
| `oldbalanceDest` | `saldo_destino_antes` | decimal(18,2) |
| `newbalanceDest` | `saldo_destino_depois` | decimal(18,2) |
| `isFraud` | `eh_fraude` | boolean |
| `isFlaggedFraud` | `marcada_pelo_sistema` | boolean |
| (calculada) | `saldo_origem_consistente` | boolean |
| `batch_id` | `batch_id` | string |
| `ingested_at` | `ingested_at` | timestamp |

A tabela é gravada em `silver/transacoes/`, com sobrescrita completa.

## Alternativas consideradas

- **Descartar linhas com saldo inconsistente:** removeria mais da metade dos dados e a maior parte das transações dos tipos que têm fraude.
- **Corrigir os saldos:** criaria valores que não existem na fonte.
- **Manter os nomes originais:** menos trabalho, mas com padrões misturados (`Org` e `Orig`).

## Consequências

- Nenhuma transação é perdida por causa dos saldos.
- Análises que usam saldo precisam considerar a coluna de consistência. Pelas orientações do dataset, as colunas de saldo não devem ser usadas para detectar fraude.
- O saldo de destino ainda não é validado.
- Alertas de volume e frescor serão definidos na fase de observabilidade.