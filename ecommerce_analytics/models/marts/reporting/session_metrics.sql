with session_metrics as (
  select 
    created_session_year,
    created_session_month,
    count(distinct website_session_id) as total_sessions_by_month,
    count(distinct user_id) as total_users_by_month,
    sum(is_repeat_session) as total_repeat_sessions_by_month
  from {{ ref('int_website_sessions') }}
  group by created_session_year, created_session_month
)

select * from session_metrics
