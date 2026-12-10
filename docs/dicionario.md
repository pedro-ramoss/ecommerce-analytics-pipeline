# Dicionário de dados

| Relação | Uma linha representa | Campos |
|---|---|---|
| bronze.loads | Última carga de um CSV | table_name identifica a tabela, sha256 identifica o conteúdo, row_count conta linhas e loaded_at registra o instante da carga |
| silver.stg_orders | Pedido | order_id, customer_id, order_status, purchased_at, delivered_at, estimated_delivery_date |
| silver.stg_order_items | Unidade dentro do pedido | order_id e item_number identificam a unidade, product_id e seller_id identificam produto e vendedor, price e freight registram valores em reais |
| silver.stg_order_payments | Parcela de pagamento registrada na origem | order_id e payment_number identificam a sequência, payment_type é o meio de pagamento e payment_value é o valor em reais |
| silver.stg_order_reviews | Registro de avaliação | review_id, order_id, score de 1 a 5, created_at, answered_at |
| silver.stg_customers | Cadastro associado ao pedido | customer_id, customer_unique_id, city, state |
| silver.stg_products | Produto | product_id, category |
| silver.stg_sellers | Vendedor | seller_id, city, state |
| gold.dim_date | Dia entre a primeira e a última compra | date_day, month_start, year, month |
| gold.dim_customer | Cadastro de cliente | Campos de stg_customers e region, derivada da UF |
| gold.dim_product | Produto | product_id, category (código da origem, com “sem categoria” para valores ausentes) e category_name (nome legível do seed category_names) |
| gold.dim_seller | Vendedor | seller_id, city, state |
| gold.fct_order_items | Unidade vendida | order_id, item_number, product_id, seller_id, customer_id, purchase_date, order_status, price, freight |
| gold.fct_orders | Pedido | order_id, customer_id, purchase_date, order_status, purchased_at, delivered_at, estimated_delivery_date, item_count, items_total, freight_total, paid_total, review_score, delay_days |
| gold.sales_monthly | Mês da compra | month_start, orders_placed, orders_delivered, revenue, average_ticket, deliveries_with_dates, late_orders, late_rate_pct, average_review, reviewed_orders |
| gold.sales_by_region | Região e UF do cliente | region, state, delivered_orders, revenue |
| gold.category_sales | Categoria de produto entregue | category_name, units_sold, revenue |

As três relações de indicadores (sales_monthly, sales_by_region e category_sales) consideram apenas compras entre analysis_start e analysis_end, definidas em `dbt/dbt_project.yml`. As fatos e dimensões guardam a base completa.

Na Bronze, as sete tabelas de origem mantêm em texto os campos listados em `pipeline/ingest.py`. Um pedido sem avaliação conserva review_score nulo. Em entregas no prazo, delay_days vale zero. Quando faltam datas ou o pedido não foi entregue, delay_days é nulo. Para o ticket, um pedido entregue sem itens contribui com zero no numerador e uma unidade no denominador.
