# Modelo e operação

As duas tabelas fato compartilham as dimensões de cliente e data. Produto e vendedor se relacionam à fato de itens. As chaves da origem identificam cada registro. A dimensão de cliente usa customer_id para preservar o endereço associado à compra. customer_unique_id permite agrupar compras do mesmo consumidor.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FCT_ORDERS : cliente
    DIM_DATE ||--o{ FCT_ORDERS : compra
    DIM_CUSTOMER ||--o{ FCT_ORDER_ITEMS : cliente
    DIM_DATE ||--o{ FCT_ORDER_ITEMS : compra
    DIM_PRODUCT ||--o{ FCT_ORDER_ITEMS : produto
    DIM_SELLER ||--o{ FCT_ORDER_ITEMS : vendedor
```

A ingestão exige sete CSVs e aceita colunas extras. Geolocalização por CEP e tradução de categorias ficam fora da carga. O COPY envia linhas em fluxo. Um lock transacional serializa cargas concorrentes e uma falha de leitura desfaz a transação dos sete arquivos. Consulte bronze.loads para conferir a assinatura, as linhas lidas e o horário da última alteração.

A Silver converte os campos de origem em datas, números e texto padronizado. A Gold é reconstruída pelo dbt a cada execução. O ganho incremental está na leitura para carga e na escrita no banco; o cálculo da assinatura precisa percorrer cada arquivo. A DAG tem disparo manual porque a fonte é um conjunto histórico. Uma tarefa com falha tem uma nova tentativa após um minuto.

Os testes dbt verificam chaves, relacionamentos, valores negativos, notas fora da escala e conciliação entre fatos. O dbt confirma cada modelo separadamente. Durante uma reconstrução, o painel pode consultar modelos de execuções diferentes. Depois de uma falha no dbt, corrija o arquivo de origem e execute a DAG novamente.
