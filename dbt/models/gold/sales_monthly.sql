{{ config(materialized='view') }}

select d.month_start, count(*) as orders_placed,
    count(*) filter (where f.order_status = 'delivered') as orders_delivered,
    coalesce(sum(f.items_total) filter (where f.order_status = 'delivered'), 0) as revenue,
    round(avg(f.items_total) filter (where f.order_status = 'delivered'), 2) as average_ticket,
    count(f.delay_days) as deliveries_with_dates,
    count(*) filter (where f.delay_days > 0) as late_orders,
    round(100.0 * count(*) filter (where f.delay_days > 0) / nullif(count(f.delay_days), 0), 2) as late_rate_pct,
    round(avg(f.review_score), 2) as average_review,
    count(f.review_score) as reviewed_orders
from {{ ref('fct_orders') }} f
join {{ ref('dim_date') }} d on f.purchase_date = d.date_day
where f.purchase_date between '{{ var("analysis_start") }}' and '{{ var("analysis_end") }}'
group by d.month_start
