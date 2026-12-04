with items as (
    select order_id, count(*) as item_count, sum(price) as items_total, sum(freight) as freight_total
    from {{ ref('stg_order_items') }}
    group by order_id
),
payments as (
    select order_id, sum(payment_value) as paid_total
    from {{ ref('stg_order_payments') }}
    group by order_id
),
reviews as (
    select distinct on (order_id) order_id, score
    from {{ ref('stg_order_reviews') }}
    order by order_id, answered_at desc nulls last, created_at desc nulls last, review_id desc, score desc
)
select o.order_id, o.customer_id, o.purchased_at::date as purchase_date, o.order_status,
    o.purchased_at, o.delivered_at, o.estimated_delivery_date,
    coalesce(i.item_count, 0) as item_count,
    coalesce(i.items_total, 0) as items_total,
    coalesce(i.freight_total, 0) as freight_total,
    coalesce(p.paid_total, 0) as paid_total,
    r.score as review_score,
    case when o.order_status = 'delivered' and o.delivered_at is not null
        and o.estimated_delivery_date is not null
        then greatest(o.delivered_at::date - o.estimated_delivery_date, 0)
    end as delay_days
from {{ ref('stg_orders') }} o
left join items i using (order_id)
left join payments p using (order_id)
left join reviews r using (order_id)
