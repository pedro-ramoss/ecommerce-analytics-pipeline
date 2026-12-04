select order_id, payment_number
from {{ ref('stg_order_payments') }}
group by order_id, payment_number
having count(*) > 1
