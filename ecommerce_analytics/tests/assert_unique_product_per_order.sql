select order_id, product_id, count(*) as product_count
from {{ ref('stg_order_items') }}
group by order_id, product_id
having count(*) > 1