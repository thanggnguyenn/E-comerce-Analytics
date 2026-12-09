WITH session_landing AS (
    SELECT
        website_session_id,
        pageview_url AS landing_page
    FROM (
        SELECT
            website_session_id,
            pageview_url,
            ROW_NUMBER() OVER (
                PARTITION BY website_session_id
                ORDER BY created_at ASC, website_pageview_id ASC
            ) AS rn
        FROM website_pageviews
        WHERE pageview_url IN (
            '/home', '/lander-1', '/lander-2', '/lander-3', '/lander-4', '/lander-5'
        )
    ) ranked
    WHERE rn = 1
),
session_billing_outcome AS (
    SELECT
        sl.landing_page,
        wp.website_session_id,
        MAX(CASE WHEN wp.pageview_url = '/billing' THEN 1 ELSE 0 END) AS hit_billing_1,
        MAX(CASE WHEN wp.pageview_url = '/billing-2' THEN 1 ELSE 0 END) AS hit_billing_2,
        MAX(CASE WHEN wp.pageview_url = '/thank-you-for-your-order' THEN 1 ELSE 0 END) AS hit_thank_you
    FROM session_landing sl
    JOIN website_pageviews wp
        ON sl.website_session_id = wp.website_session_id
    WHERE wp.pageview_url IN ('/billing', '/billing-2', '/thank-you-for-your-order')
    GROUP BY sl.landing_page, wp.website_session_id
),
billing_summary AS (
    SELECT
        landing_page,
        '/billing' AS billing_variant,
        SUM(hit_billing_1) AS billing_sessions,
        SUM(CASE WHEN hit_billing_1 = 1 AND hit_thank_you = 1 THEN 1 ELSE 0 END) AS completed_orders
    FROM session_billing_outcome
    GROUP BY landing_page

    UNION ALL

    SELECT
        landing_page,
        '/billing-2' AS billing_variant,
        SUM(hit_billing_2) AS billing_sessions,
        SUM(CASE WHEN hit_billing_2 = 1 AND hit_thank_you = 1 THEN 1 ELSE 0 END) AS completed_orders
    FROM session_billing_outcome
    GROUP BY landing_page
)
SELECT
    landing_page,
    billing_variant,
    billing_sessions,
    completed_orders,
    ROUND(
        100.0 * completed_orders / NULLIF(billing_sessions, 0),
        2
    ) AS billing_to_order_conv_pct
FROM billing_summary
WHERE billing_sessions > 0
ORDER BY landing_page, billing_variant;