select seller_id, initcap(seller_city) as city, upper(seller_state) as state
from {{ source('bronze', 'sellers') }}
