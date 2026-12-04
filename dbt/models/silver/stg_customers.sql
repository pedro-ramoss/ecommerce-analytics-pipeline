select customer_id, customer_unique_id, initcap(customer_city) as city,
    upper(customer_state) as state
from {{ source('bronze', 'customers') }}
