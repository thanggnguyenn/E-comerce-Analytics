with orders as (
    select * from {{ ref('int_orders') }}
),

sessions as (
    select * from {{ ref('int_website_sessions') }}
),
conversion_funnel as (
    select
        s.created_session_year,
        s.created_session_month,
        count(distinct o.order_id) as total_orders_by_month,
        count(distinct s.website_session_id) as total_sessions_by_month,
        sum(o.price_usd) as total_revenue_by_month,
        count(distinct o.order_id) / nullif(count(distinct s.website_session_id), 0) as conversion_rate_by_month,
        sum(o.price_usd) / nullif(count(distinct s.user_id), 0) as average_revenue_per_user_by_month
    from sessions s
    left join orders o
    on s.website_session_id = o.website_session_id
    group by s.created_session_year, s.created_session_month
)
select * from conversion_funnel