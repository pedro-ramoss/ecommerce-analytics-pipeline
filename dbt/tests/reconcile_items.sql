with items as (
    select order_id, count(*) as item_count, sum(price) as items_total, sum(freight) as freight_total
    from {{ ref('fct_order_items') }}
    group by order_id
)
select f.order_id
from {{ ref('fct_orders') }} f
full join items i using (order_id)
where f.order_id is null
   or f.item_count <> coalesce(i.item_count, 0)
   or f.items_total <> coalesce(i.items_total, 0)
   or f.freight_total <> coalesce(i.freight_total, 0)
