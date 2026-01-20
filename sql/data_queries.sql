-- Data aggregation and analytics queries

-- 1. User engagement metrics
SELECT 
    u.user_id,
    u.country,
    u.device_type,
    COUNT(DISTINCT s.session_id) as total_sessions,
    AVG(s.session_duration_seconds) as avg_session_duration,
    SUM(s.items_viewed) as total_items_viewed,
    SUM(s.recipes_viewed) as total_recipes_viewed,
    SUM(s.deals_clicked) as total_deals_clicked
FROM users u
LEFT JOIN app_sessions s ON u.user_id = s.user_id
GROUP BY u.user_id, u.country, u.device_type;

-- 2. Daily active users (DAU)
SELECT 
    DATE(session_start) as date,
    COUNT(DISTINCT user_id) as daily_active_users
FROM app_sessions
GROUP BY DATE(session_start)
ORDER BY date DESC;

-- 3. Conversion rate by user segment
SELECT 
    u.country,
    u.device_type,
    COUNT(DISTINCT u.user_id) as total_users,
    COUNT(DISTINCT t.user_id) as users_with_purchases,
    CAST(COUNT(DISTINCT t.user_id) AS FLOAT) / COUNT(DISTINCT u.user_id) * 100 as conversion_rate_pct
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.country, u.device_type;

-- 4. Average transaction value by category
SELECT 
    category,
    COUNT(*) as transaction_count,
    AVG(total_amount) as avg_transaction_value,
    SUM(total_amount) as total_revenue,
    AVG(item_count) as avg_items_per_transaction
FROM transactions
GROUP BY category
ORDER BY total_revenue DESC;

-- 5. User purchase frequency
SELECT 
    user_id,
    COUNT(*) as purchase_count,
    AVG(total_amount) as avg_purchase_amount,
    SUM(total_amount) as total_spent,
    MIN(transaction_timestamp) as first_purchase,
    MAX(transaction_timestamp) as last_purchase
FROM transactions
GROUP BY user_id
ORDER BY total_spent DESC;

-- 6. Event type distribution
SELECT 
    event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM user_events) as percentage
FROM user_events
GROUP BY event_type
ORDER BY event_count DESC;

-- 7. Session duration analysis
SELECT 
    CASE 
        WHEN session_duration_seconds < 60 THEN '< 1 min'
        WHEN session_duration_seconds < 300 THEN '1-5 min'
        WHEN session_duration_seconds < 900 THEN '5-15 min'
        WHEN session_duration_seconds < 1800 THEN '15-30 min'
        ELSE '> 30 min'
    END as duration_bucket,
    COUNT(*) as session_count,
    AVG(items_viewed) as avg_items_viewed,
    AVG(recipes_viewed) as avg_recipes_viewed
FROM app_sessions
GROUP BY duration_bucket
ORDER BY MIN(session_duration_seconds);

-- 8. A/B test user engagement comparison
SELECT 
    ab.variant,
    COUNT(DISTINCT ab.user_id) as user_count,
    AVG(s.session_duration_seconds) as avg_session_duration,
    AVG(s.items_viewed) as avg_items_viewed,
    AVG(s.recipes_viewed) as avg_recipes_viewed,
    COUNT(DISTINCT e.event_id) * 1.0 / COUNT(DISTINCT ab.user_id) as avg_events_per_user
FROM ab_test_assignments ab
LEFT JOIN app_sessions s ON ab.user_id = s.user_id
LEFT JOIN user_events e ON ab.user_id = e.user_id
WHERE ab.test_name = 'recipe_recommendation_v2'
GROUP BY ab.variant;

-- 9. Top products by purchase count
SELECT 
    ti.product_id,
    ti.product_name,
    ti.category,
    COUNT(*) as purchase_count,
    SUM(ti.quantity) as total_quantity,
    SUM(ti.price * ti.quantity) as total_revenue
FROM transaction_items ti
JOIN transactions t ON ti.transaction_id = t.transaction_id
GROUP BY ti.product_id, ti.product_name, ti.category
ORDER BY purchase_count DESC
LIMIT 50;

-- 10. User retention (users active in multiple time periods)
WITH user_activity AS (
    SELECT 
        user_id,
        DATE(session_start) as activity_date,
        MIN(DATE(session_start)) OVER (PARTITION BY user_id) as first_activity
    FROM app_sessions
)
SELECT 
    DATE_TRUNC('week', activity_date)::date as week_cohort,
    COUNT(DISTINCT user_id) as active_users
FROM user_activity
GROUP BY week_cohort
ORDER BY week_cohort;

