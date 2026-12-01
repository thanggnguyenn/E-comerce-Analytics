with utm_metrics as (
  select 
    utm_source, utm_campaign, utm_content,
    count(distinct website_session_id) as total_sessions_by_utm
  from {{ ref('int_website_sessions') }}
  group by utm_source, utm_campaign, utm_content
)

select * from utm_metrics