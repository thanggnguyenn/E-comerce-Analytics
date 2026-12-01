with order_metrics as (
    select 
        created_order_year,
        created_order_month,
        count(distinct order_id) as total_orders_by_month,
        sum(price_usd) as total_revenue_by_month,
        sum(cogs_usd) as total_cogs_by_month,
        sum(price_usd) - sum(cogs_usd) as total_gross_profit_by_month,
        sum(items_purchased) as total_items_purchased_by_month
    from {{ ref('int_orders') }}
    group by created_order_year, created_order_month
)

select * from order_metrics