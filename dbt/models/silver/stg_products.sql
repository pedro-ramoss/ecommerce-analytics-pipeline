select product_id, coalesce(product_category_name, 'sem categoria') as category
from {{ source('bronze', 'products') }}
