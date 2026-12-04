select review_id, order_id, review_score::integer as score,
    review_creation_date::timestamp as created_at,
    review_answer_timestamp::timestamp as answered_at
from {{ source('bronze', 'order_reviews') }}
