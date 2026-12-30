# ADR 0004: modelo de camadas e formato Delta

- Status: aceito
- Data: 2026-12-30

## Contexto

O CSV do PaySim está no ADLS Gen2. É preciso preservar o dado original, transformá-lo em etapas que possam ser refeitas e evitar duplicação quando uma carga for executada de novo.

## Decisão

Organizar os dados em camadas medalhão, com tabelas em Delta.

| Camada | Local | Conteúdo |
|---|---|---|
| Arquivo original | `bronze/raw/paysim/` | CSV intocado |
| Bronze | `bronze/delta/transacoes/` | mesmas colunas, todas como texto, mais `batch_id` e `ingested_at` |
| Silver | contêiner `silver` | tipagem, nomes padronizados, validação de saldos e tratamento de duplicatas |
| Gold | contêiner `gold` | agregações para o dashboard |

Carga da bronze:

- **Sobrescrita completa** da tabela a cada execução, porque a fonte é um único arquivo estático. Reexecutar não duplica linhas.
- `batch_id` identifica a execução, e `ingested_at` registra o momento da carga.

## Alternativas consideradas

- **Parquet puro:** não tem transações nem histórico de versões.
- **Acrescentar (append) a cada carga:** duplicaria os dados ao reexecutar, a menos que houvesse controle de arquivos já carregados.
- **Tipar já na bronze:** valores fora do padrão poderiam virar nulos sem aviso.
- **Auto Loader:** útil para arquivos que chegam continuamente, o que não é o caso desta carga.

## Consequências

- O dado original e a bronze permitem reconstruir as camadas seguintes.
- O armazenamento guarda o CSV e a tabela Delta, além das versões antigas do Delta até serem limpas.
- Se a fonte passar a ter vários arquivos, a estratégia de carga precisará ser revista.
- Os contêineres `silver` e `gold` terão de ser criados, cada um com seu local externo.