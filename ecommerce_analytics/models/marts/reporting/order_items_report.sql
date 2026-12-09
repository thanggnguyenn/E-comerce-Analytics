with order_items as (
    select * from {{ ref('int_order_items') }}
),

products as (
    select * from {{ ref('stg_products') }}
),

product_counts_by_category as (
    select product_id, count(order_id) as total_orders, sum(is_primary_item) as total_primary_items
    from order_items
    group by product_id
),

order_items_report as (
    select product_name as PRODUCT_NAME, total_orders as TOTAL_ORDERS, total_primary_items as TOTAL_PRIMARY_ITEMS
    from product_counts_by_category
    join products on product_counts_by_category.product_id = products.product_id
    order by total_orders desc
)

select * from order_items_report