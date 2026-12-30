# ADR 0002: Azure Databricks serverless e ADLS Gen2 como plataforma

- Status: proposto
- Data: 2026-12-29

## Contexto

O projeto precisa armazenar um CSV de cerca de 470 MB e as camadas derivadas, e processá-los com PySpark. O orçamento é o crédito de uma conta Azure for Students, e o objetivo inclui aprender uma plataforma usada em projetos reais.

Restrições encontradas ao montar o ambiente:

- O tipo de preço de avaliação do Databricks não pôde ser usado com o crédito de estudante.
- O workspace híbrido criou um NAT Gateway no grupo de recursos gerenciado, com cobrança mesmo sem cluster ligado.
- Assinaturas de estudante costumam ter pouca cota de vCPU para clusters.

## Decisão

- **Processamento:** Azure Databricks, tipo de preço Premium, workspace **serverless**, na região Brazil South.
- **Armazenamento:** conta própria de Azure Data Lake Storage Gen2 (namespace hierárquico), com tabelas em Delta.
- **Acesso:** pelo Unity Catalog, com um conector de acesso (identidade gerenciada) e um local externo. Nenhuma chave da conta de armazenamento vai para o código ou para o repositório.

## Alternativas consideradas

- **Workspace híbrido:** permite configurar clusters, mas traz o custo fixo do NAT Gateway e depende da cota de vCPU.
- **Databricks Free Edition:** sem custo, mas usada no projeto 1, com restrições de saída de rede e sem integração com recursos da própria assinatura Azure, que é parte do aprendizado.
- **Armazenamento gerenciado padrão do workspace:** mais simples, mas os dados ficariam presos ao workspace e o ADLS Gen2 não seria praticado.

## Consequências

Positivas:

- Sem máquinas nem rede para administrar, e sem o custo fixo do NAT Gateway.
- Os dados ficam em uma conta separada e continuam existindo se o workspace for excluído.

Limitações:

- Não há aprendizado prático de configuração e ajuste de clusters.
- Parte das APIs e configurações do Spark não está disponível no serverless, como as APIs de RDD.
- Notebooks e jobs serverless não aceitam gatilhos de streaming por tempo. O local de execução do streaming será decidido posteriormente
- O consumo é cobrado por uso, com preço unitário maior que o de clusters clássicos. O saldo deve ser acompanhado em Cost Management.