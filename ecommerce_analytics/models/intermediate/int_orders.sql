with int_orders as (
    select *,
        month(created_at) as created_order_month,
        year(created_at) as created_order_year
    from {{ ref('stg_orders') }}  
)

select * from int_orders