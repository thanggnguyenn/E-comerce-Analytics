-- /lander-1, /lander-2, /lander-3, /lander-4, /lander-5, /home -> /products -> 
-- /the-birthday-sugar-panda, /the-hudson-river-mini-bear, /the-original-mr-fuzzy, /the-forever-love-bear -> 
-- /cart -> /shipping -> /billing -> /billing-2 -> /thank-you-for-your-order

WITH session_funnel_flags AS (
    SELECT
        website_session_id,
        MAX(CASE WHEN pageview_url IN (
            '/home', '/lander-1', '/lander-2', '/lander-3', '/lander-4', '/lander-5'
        ) THEN 1 ELSE 0 END) AS step_1_landing,
        MAX(CASE WHEN pageview_url = '/products' THEN 1 ELSE 0 END) AS step_2_products,
        MAX(CASE WHEN pageview_url IN (
            '/the-original-mr-fuzzy',
            '/the-forever-love-bear',
            '/the-birthday-sugar-panda',
            '/the-hudson-river-mini-bear'
        ) THEN 1 ELSE 0 END) AS step_3_product_detail,
        MAX(CASE WHEN pageview_url = '/cart' THEN 1 ELSE 0 END) AS step_4_cart,
        MAX(CASE WHEN pageview_url = '/shipping' THEN 1 ELSE 0 END) AS step_5_shipping,
        MAX(CASE WHEN pageview_url IN ('/billing', '/billing-2') THEN 1 ELSE 0 END) AS step_6_billing,
        MAX(CASE WHEN pageview_url = '/thank-you-for-your-order' THEN 1 ELSE 0 END) AS step_7_thank_you
    FROM {{ ref('stg_website_pageviews') }}
    GROUP BY website_session_id
),
funnel_counts AS (
    SELECT 1 AS step_order, '1. Landing Page' AS funnel_step, SUM(step_1_landing)::BIGINT AS session_counts FROM session_funnel_flags
    UNION ALL
    SELECT 2, '2. Products', SUM(step_2_products)::BIGINT FROM session_funnel_flags
    UNION ALL
    SELECT 3, '3. Product Detail', SUM(step_3_product_detail)::BIGINT FROM session_funnel_flags
    UNION ALL
    SELECT 4, '4. Cart', SUM(step_4_cart)::BIGINT FROM session_funnel_flags
    UNION ALL
    SELECT 5, '5. Shipping', SUM(step_5_shipping)::BIGINT FROM session_funnel_flags
    UNION ALL
    SELECT 6, '6. Billing', SUM(step_6_billing)::BIGINT FROM session_funnel_flags
    UNION ALL
    SELECT 7, '7. Thank You', SUM(step_7_thank_you)::BIGINT FROM session_funnel_flags
)
-- Conversion Funnel Analysis
SELECT
    step_order,
    funnel_step,
    session_counts,
    ROUND(
        100.0 * session_counts / NULLIF(LAG(session_counts) OVER (ORDER BY step_order), 0),
        2
    ) AS step_to_step_conv_pct,
    ROUND(
        100.0 * session_counts / NULLIF(FIRST_VALUE(session_counts) OVER (ORDER BY step_order), 0),
        2
    ) AS overall_from_step1_pct,
    ROUND(
        100.0 * (1.0 - (1.0 * session_counts / NULLIF(LAG(session_counts) OVER (ORDER BY step_order), 0))),
        2
    ) AS drop_off_from_prev_pct
FROM funnel_counts
ORDER BY step_order