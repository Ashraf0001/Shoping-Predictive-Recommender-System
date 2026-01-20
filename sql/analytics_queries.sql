-- Advanced analytics queries for insights and reporting

-- 1. Cohort analysis: User retention by signup month
WITH user_cohorts AS (
    SELECT 
        user_id,
        DATE_TRUNC('month', created_at)::date as cohort_month
    FROM users
),
monthly_activity AS (
    SELECT 
        u.user_id,
        uc.cohort_month,
        DATE_TRUNC('month', s.session_start)::date as activity_month
    FROM users u
    JOIN user_cohorts uc ON u.user_id = uc.user_id
    JOIN app_sessions s ON u.user_id = s.user_id
    GROUP BY u.user_id, uc.cohort_month, activity_month
)
SELECT 
    cohort_month,
    activity_month,
    COUNT(DISTINCT user_id) as active_users,
    CAST(COUNT(DISTINCT user_id) AS FLOAT) / 
        (SELECT COUNT(DISTINCT user_id) FROM user_cohorts WHERE cohort_month = mc.cohort_month) * 100 as retention_rate
FROM monthly_activity mc
GROUP BY cohort_month, activity_month
ORDER BY cohort_month, activity_month;

-- 2. Revenue trends over time
SELECT 
    DATE_TRUNC('month', transaction_timestamp)::date as month,
    COUNT(*) as transaction_count,
    COUNT(DISTINCT user_id) as unique_customers,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_transaction_value,
    SUM(total_amount) / COUNT(DISTINCT user_id) as revenue_per_customer
FROM transactions
GROUP BY month
ORDER BY month DESC;

-- 3. User lifetime value (LTV) calculation
SELECT 
    u.user_id,
    u.country,
    u.created_at,
    COUNT(DISTINCT t.transaction_id) as total_transactions,
    COALESCE(SUM(t.total_amount), 0) as lifetime_value,
    COALESCE(AVG(t.total_amount), 0) as avg_transaction_value,
    COALESCE(MAX(t.transaction_timestamp), u.created_at) as last_purchase_date,
    EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - u.created_at)) / 86400 as days_since_signup
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.user_id, u.country, u.created_at
ORDER BY lifetime_value DESC;

-- 4. A/B test conversion analysis
SELECT 
    ab.variant,
    COUNT(DISTINCT ab.user_id) as total_users,
    COUNT(DISTINCT CASE WHEN t.user_id IS NOT NULL THEN ab.user_id END) as converted_users,
    CAST(COUNT(DISTINCT CASE WHEN t.user_id IS NOT NULL THEN ab.user_id END) AS FLOAT) / 
        COUNT(DISTINCT ab.user_id) * 100 as conversion_rate_pct,
    COALESCE(AVG(t.total_amount), 0) as avg_purchase_amount,
    COALESCE(SUM(t.total_amount), 0) as total_revenue
FROM ab_test_assignments ab
LEFT JOIN transactions t ON ab.user_id = t.user_id
WHERE ab.test_name = 'recipe_recommendation_v2'
GROUP BY ab.variant;

-- 5. Product recommendation candidates (frequently bought together)
WITH product_pairs AS (
    SELECT 
        t1.product_id as product1,
        t2.product_id as product2,
        COUNT(*) as co_occurrence_count
    FROM transaction_items t1
    JOIN transaction_items t2 ON t1.transaction_id = t2.transaction_id
    WHERE t1.product_id < t2.product_id
    GROUP BY product1, product2
)
SELECT 
    pp.product1,
    pp.product2,
    pp.co_occurrence_count,
    p1.product_name as product1_name,
    p2.product_name as product2_name
FROM product_pairs pp
JOIN transaction_items p1 ON pp.product1 = p1.product_id
JOIN transaction_items p2 ON pp.product2 = p2.product_id
GROUP BY pp.product1, pp.product2, pp.co_occurrence_count, p1.product_name, p2.product_name
ORDER BY co_occurrence_count DESC
LIMIT 20;

-- 6. User segmentation by behavior
SELECT 
    u.user_id,
    CASE 
        WHEN COUNT(DISTINCT t.transaction_id) = 0 THEN 'No Purchase'
        WHEN COUNT(DISTINCT t.transaction_id) = 1 THEN 'One-time Buyer'
        WHEN COUNT(DISTINCT t.transaction_id) BETWEEN 2 AND 5 THEN 'Regular Buyer'
        ELSE 'Frequent Buyer'
    END as user_segment,
    COUNT(DISTINCT s.session_id) as session_count,
    COUNT(DISTINCT t.transaction_id) as purchase_count,
    COALESCE(SUM(t.total_amount), 0) as total_spent
FROM users u
LEFT JOIN app_sessions s ON u.user_id = s.user_id
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.user_id;

-- 7. Peak usage times
SELECT 
    EXTRACT(HOUR FROM session_start)::INTEGER as hour,
    COUNT(*) as session_count,
    AVG(session_duration_seconds) as avg_duration,
    AVG(items_viewed) as avg_items_viewed
FROM app_sessions
GROUP BY hour
ORDER BY session_count DESC;

-- 8. Feature usage by A/B test variant
SELECT 
    ab.variant,
    e.event_type,
    COUNT(*) as event_count,
    COUNT(DISTINCT e.user_id) as unique_users,
    COUNT(*) * 1.0 / COUNT(DISTINCT e.user_id) as events_per_user
FROM ab_test_assignments ab
JOIN user_events e ON ab.user_id = e.user_id
WHERE ab.test_name = 'recipe_recommendation_v2'
GROUP BY ab.variant, e.event_type
ORDER BY ab.variant, event_count DESC;

