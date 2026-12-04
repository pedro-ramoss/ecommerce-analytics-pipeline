select order_id, 'item' as source
from {{ ref('stg_order_items') }}
where item_number < 1 or price < 0 or freight < 0
union all
select order_id, 'pagamento'
from {{ ref('stg_order_payments') }}
where payment_number < 1 or payment_value < 0
union all
select order_id, 'avaliacao'
from {{ ref('stg_order_reviews') }}
where score not between 1 and 5
