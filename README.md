# E-commerce Analytics Pipeline

Quanto o e-commerce vendeu em pedidos entregues? Em quais regiões? Quantas entregas passaram da data prometida? Este projeto usa os dados públicos da Olist para responder a essas perguntas no Metabase. [Base original no Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

![Painel do Metabase com faturamento mensal, ticket médio, pedidos, produtos mais vendidos, faturamento por região, entregas em atraso e nota média](docs/img/painel-metabase.png)

## Arquitetura

```mermaid
flowchart LR
    A[CSVs da Olist] --> B[Python · COPY]
    B --> C[(Bronze)]
    C --> D[Silver · tipos e padronização]
    D --> E[Gold · fatos e dimensões]
    E --> F[Metabase]
    G[Airflow] --> B
    G --> H[dbt build]
    H --> D
    H --> E
```

O PostgreSQL guarda as três camadas. Na Bronze, cada arquivo tem uma assinatura SHA-256. Se o conteúdo mudou, a ingestão substitui aquela tabela em uma transação. Isso também captura correções e linhas removidas da base original.

## Modelo comercial

Um pedido pode ter vários itens, pagamentos e avaliações. Somar o preço depois de juntar essas três tabelas multiplicaria as vendas. Por isso, a fato de pedidos recebe os totais de itens e pagamentos já agrupados. A fato de itens mantém cada unidade vendida para o ranking de categorias.

| Indicador | Regra |
|---|---|
| Faturamento | Soma dos preços dos itens de pedidos entregues, em reais, sem frete |
| Ticket médio | Faturamento dividido pelo número de pedidos entregues |
| Volume de pedidos | Todos os pedidos criados, incluindo cancelamentos |
| Categorias mais vendidas | Unidades em pedidos entregues, agrupadas por categoria de produto |
| Vendas por região | Faturamento pela UF do cliente |
| Entregas em atraso | Percentual de entregas concluídas após o dia prometido, entre as que têm as duas datas |
| Avaliação média | Última avaliação disponível por pedido, considerando apenas pedidos avaliados |

Os gráficos mensais usam o mês da compra. Os indicadores cobrem de janeiro de 2017 a agosto de 2018. Fora desse intervalo, a base tem de 1 a 324 pedidos por mês, e um ou dois pedidos virariam a média do mês. Por isso esses meses ficam de fora (variáveis `analysis_start` e `analysis_end` em `dbt/dbt_project.yml`). O faturamento é uma medida comercial dos produtos entregues. A base não informa comissão, impostos nem receita líquida da plataforma.

## Execução local

O ambiente usa Docker Compose. A DAG `olist_analytics` carrega os CSVs e roda os modelos e testes do dbt. O painel é criado por um script que usa a API do Metabase. [Comandos de execução](docs/execucao.md)

A integração contínua usa PostgreSQL e dados sintéticos para verificar os indicadores, a repetição da carga e a recuperação após um CSV inválido. [Dicionário de dados](docs/dicionario.md) · [Notas técnicas](docs/modelagem.md)
