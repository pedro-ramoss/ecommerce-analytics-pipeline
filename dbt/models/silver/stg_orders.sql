select order_id, customer_id, lower(order_status) as order_status,
    order_purchase_timestamp::timestamp as purchased_at,
    order_delivered_customer_date::timestamp as delivered_at,
    order_estimated_delivery_date::date as estimated_delivery_date
from {{ source('bronze', 'orders') }}
