select p.product_id, p.category,
    coalesce(n.category_name, initcap(replace(p.category, '_', ' '))) as category_name
from {{ ref('stg_products') }} p
left join {{ ref('category_names') }} n using (category)
