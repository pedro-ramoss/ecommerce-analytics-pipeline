select order_id, item_number
from {{ ref('stg_order_items') }}
group by order_id, item_number
having count(*) > 1
