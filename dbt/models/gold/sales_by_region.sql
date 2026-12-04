{{ config(materialized='view') }}

select c.region, c.state, count(*) as delivered_orders, sum(f.items_total) as revenue
from {{ ref('fct_orders') }} f
join {{ ref('dim_customer') }} c using (customer_id)
where f.order_status = 'delivered'
group by c.region, c.state
