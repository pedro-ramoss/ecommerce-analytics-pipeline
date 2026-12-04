select order_id, payment_sequential::integer as payment_number,
    payment_type, payment_value::numeric(14, 2) as payment_value
from {{ source('bronze', 'order_payments') }}
