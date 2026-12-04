with bounds as (
    select min(purchased_at)::date as first_day, max(purchased_at)::date as last_day
    from {{ ref('stg_orders') }}
)
select day::date as date_day, date_trunc('month', day)::date as month_start,
    extract(year from day)::integer as year, extract(month from day)::integer as month
from bounds
cross join lateral generate_series(first_day::timestamp, last_day::timestamp, interval '1 day') as days(day)
