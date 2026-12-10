{{ config(materialized='view') }}

select i.product_id, p.category, count(*) as units_sold, sum(i.price) as revenue
from {{ ref('fct_order_items') }} i
join {{ ref('dim_product') }} p using (product_id)
where i.order_status = 'delivered'
    and i.purchase_date between '{{ var("analysis_start") }}' and '{{ var("analysis_end") }}'
group by i.product_id, p.category
