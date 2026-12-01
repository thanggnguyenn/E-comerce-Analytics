with int_website_sessions as (
    select *,
        month(created_at) as created_session_month,
        year(created_at) as created_session_year
    from {{ ref('stg_website_sessions') }}  
)

select * from int_website_sessions