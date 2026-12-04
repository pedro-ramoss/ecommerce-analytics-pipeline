select order_id, order_item_id::integer as item_number, product_id, seller_id,
    price::numeric(14, 2) as price, freight_value::numeric(14, 2) as freight
from {{ source('bronze', 'order_items') }}
