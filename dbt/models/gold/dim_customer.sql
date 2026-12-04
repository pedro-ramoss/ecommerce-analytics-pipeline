select customer_id, customer_unique_id, city, state,
    case
        when state in ('AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO') then 'Norte'
        when state in ('AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE') then 'Nordeste'
        when state in ('DF', 'GO', 'MT', 'MS') then 'Centro-Oeste'
        when state in ('ES', 'MG', 'RJ', 'SP') then 'Sudeste'
        when state in ('PR', 'RS', 'SC') then 'Sul'
        else 'Não informada'
    end as region
from {{ ref('stg_customers') }}
