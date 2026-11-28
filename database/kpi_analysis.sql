-- ==============================================================================
-- E-COMMERCE BUSINESS INTELLIGENCE & SQL ANALYTICS QUERY SUITE
-- Author: Muhammed Shammas | E-Commerce Business Intelligence & Customer Analytics
-- Compatibility: PostgreSQL & SQLite (ANSI SQL Standard)
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- QUERY 1: EXECUTIVE FINANCIAL & OPERATIONAL KPI SUMMARY
-- Computes high-level business health metrics over the complete operating horizon.
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(DISTINCT o.order_id) AS total_completed_orders,
    COUNT(DISTINCT o.customer_id) AS total_transacting_customers,
    SUM(o.total_items) AS total_units_sold,
    ROUND(SUM(o.order_gross_amount), 2) AS gross_merchandise_value_gmv,
    ROUND(SUM(o.order_discount_amount), 2) AS total_discounts_given,
    ROUND(SUM(o.order_net_revenue), 2) AS total_net_revenue,
    ROUND(SUM(o.order_cogs), 2) AS total_cogs,
    ROUND(SUM(o.order_gross_profit), 2) AS total_gross_profit,
    ROUND((SUM(o.order_gross_profit) / NULLIF(SUM(o.order_net_revenue), 0)) * 100, 2) AS gross_profit_margin_pct,
    ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_order_value_aov,
    ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT o.customer_id), 0), 2) AS revenue_per_customer_arpu,
    ROUND(CAST(COUNT(DISTINCT o.order_id) AS FLOAT) / NULLIF(COUNT(DISTINCT o.customer_id), 0), 2) AS purchase_frequency_ratio
FROM fact_orders o
WHERE o.order_status NOT IN ('Cancelled');


-- ------------------------------------------------------------------------------
-- QUERY 2: MONTH-OVER-MONTH (MoM) REVENUE, PROFIT, AND CUMULATIVE RUNNING TOTALS
-- Uses Window functions (LAG, SUM OVER) to assess monthly growth velocity.
-- ------------------------------------------------------------------------------
WITH monthly_metrics AS (
    SELECT 
        STRFTIME('%Y-%m', order_date) AS order_year_month,
        COUNT(DISTINCT order_id) AS order_volume,
        COUNT(DISTINCT customer_id) AS monthly_active_buyers,
        ROUND(SUM(order_net_revenue), 2) AS net_revenue,
        ROUND(SUM(order_gross_profit), 2) AS gross_profit,
        ROUND(AVG(order_net_revenue), 2) AS avg_order_value
    FROM fact_orders
    WHERE order_status NOT IN ('Cancelled')
    GROUP BY 1
)
SELECT 
    order_year_month,
    order_volume,
    monthly_active_buyers,
    net_revenue,
    LAG(net_revenue, 1) OVER (ORDER BY order_year_month) AS prev_month_revenue,
    ROUND(
        ((net_revenue - LAG(net_revenue, 1) OVER (ORDER BY order_year_month)) / 
        NULLIF(LAG(net_revenue, 1) OVER (ORDER BY order_year_month), 0)) * 100, 2
    ) AS mom_revenue_growth_pct,
    gross_profit,
    ROUND(
        ((gross_profit - LAG(gross_profit, 1) OVER (ORDER BY order_year_month)) / 
        NULLIF(LAG(gross_profit, 1) OVER (ORDER BY order_year_month), 0)) * 100, 2
    ) AS mom_profit_growth_pct,
    ROUND((gross_profit / NULLIF(net_revenue, 0)) * 100, 2) AS gross_margin_pct,
    ROUND(SUM(net_revenue) OVER (ORDER BY order_year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS cumulative_running_revenue
FROM monthly_metrics
ORDER BY order_year_month;


-- ------------------------------------------------------------------------------
-- QUERY 3: PRODUCT CATEGORY & SUBCATEGORY PROFITABILITY & DISCOUNT IMPACT
-- Analyzes where revenue is generated versus where bottom-line profit is realized.
-- ------------------------------------------------------------------------------
SELECT 
    i.category,
    i.sub_category,
    COUNT(DISTINCT i.order_id) AS total_orders,
    SUM(i.quantity) AS total_units_sold,
    ROUND(SUM(i.gross_revenue), 2) AS gross_sales,
    ROUND(SUM(i.discount_applied), 2) AS discount_amount,
    ROUND((SUM(i.discount_applied) / NULLIF(SUM(i.gross_revenue), 0)) * 100, 2) AS discount_depth_pct,
    ROUND(SUM(i.net_revenue), 2) AS net_revenue,
    ROUND(SUM(i.cogs), 2) AS total_cogs,
    ROUND(SUM(i.gross_profit), 2) AS gross_profit,
    ROUND((SUM(i.gross_profit) / NULLIF(SUM(i.net_revenue), 0)) * 100, 2) AS gross_margin_pct,
    ROUND(
        (SUM(i.net_revenue) / SUM(SUM(i.net_revenue)) OVER ()) * 100, 2
    ) AS revenue_contribution_pct,
    ROUND(
        (SUM(i.gross_profit) / SUM(SUM(i.gross_profit)) OVER ()) * 100, 2
    ) AS profit_contribution_pct
FROM fact_order_items i
JOIN fact_orders o ON i.order_id = o.order_id
WHERE o.order_status NOT IN ('Cancelled')
GROUP BY i.category, i.sub_category
ORDER BY gross_profit DESC;


-- ------------------------------------------------------------------------------
-- QUERY 4: RFM SEGMENTATION ENGINE IN PURE SQL
-- Recency (R), Frequency (F), Monetary (M) Scoring using NTILE(5) Window Functions
-- ------------------------------------------------------------------------------
WITH customer_base_metrics AS (
    SELECT 
        o.customer_id,
        MAX(o.order_date) AS last_order_date,
        COUNT(DISTINCT o.order_id) AS order_frequency,
        SUM(o.order_net_revenue) AS total_monetary_spend,
        ROUND(JULIANDAY((SELECT MAX(order_date) FROM fact_orders WHERE order_status NOT IN ('Cancelled'))) - JULIANDAY(MAX(o.order_date))) AS recency_days
    FROM fact_orders o
    WHERE o.order_status NOT IN ('Cancelled')
    GROUP BY o.customer_id
),
rfm_ranked AS (
    SELECT 
        customer_id,
        recency_days,
        order_frequency,
        total_monetary_spend,
        -- Recency: lower days = better score (5 is most recent)
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        -- Frequency: higher orders = better score (5 is highest frequency)
        NTILE(5) OVER (ORDER BY order_frequency ASC) AS f_score,
        -- Monetary: higher spend = better score (5 is highest spend)
        NTILE(5) OVER (ORDER BY total_monetary_spend ASC) AS m_score
    FROM customer_base_metrics
),
rfm_scored AS (
    SELECT 
        customer_id,
        recency_days,
        order_frequency,
        total_monetary_spend,
        r_score,
        f_score,
        m_score,
        (CAST(r_score AS TEXT) || CAST(f_score AS TEXT) || CAST(m_score AS TEXT)) AS rfm_combined_code,
        ROUND((r_score + f_score + m_score) / 3.0, 2) AS rfm_composite_score,
        CASE 
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score < 3 THEN 'New / Potential Loyalists'
            WHEN r_score >= 3 AND f_score >= 1 AND m_score >= 3 THEN 'Promising High-Spenders'
            WHEN r_score = 2 AND f_score >= 3 THEN 'At-Risk Value Customers'
            WHEN r_score <= 2 AND f_score >= 4 AND m_score >= 4 THEN 'Can''t Lose Them'
            WHEN r_score = 2 AND f_score <= 2 THEN 'Hibernating / Slipping'
            WHEN r_score = 1 AND f_score = 1 THEN 'Lost / One-Time Churned'
            ELSE 'Needs Attention / Mid-Tier'
        END AS customer_segment
    FROM rfm_ranked
)
SELECT 
    customer_segment,
    COUNT(customer_id) AS total_customers,
    ROUND((COUNT(customer_id) * 100.0 / (SELECT COUNT(*) FROM rfm_scored)), 2) AS customer_share_pct,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(order_frequency), 2) AS avg_frequency,
    ROUND(AVG(total_monetary_spend), 2) AS avg_monetary_clv,
    ROUND(SUM(total_monetary_spend), 2) AS total_segment_revenue,
    ROUND((SUM(total_monetary_spend) * 100.0 / (SELECT SUM(total_monetary_spend) FROM rfm_scored)), 2) AS revenue_contribution_pct
FROM rfm_scored
GROUP BY customer_segment
ORDER BY total_segment_revenue DESC;


-- ------------------------------------------------------------------------------
-- QUERY 5: MONTHLY ACQUISITION COHORT RETENTION MATRIX IN SQL
-- Tracks cohorts of users by their first order month and their return in subsequent months.
-- ------------------------------------------------------------------------------
WITH customer_first_order AS (
    SELECT 
        customer_id,
        STRFTIME('%Y-%m', MIN(order_date)) AS cohort_month,
        MIN(order_date) AS first_order_date
    FROM fact_orders
    WHERE order_status NOT IN ('Cancelled')
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT 
        c.cohort_month,
        o.customer_id,
        -- Calculate index of subsequent order month: (Year_diff * 12 + Month_diff)
        (CAST(STRFTIME('%Y', o.order_date) AS INT) - CAST(SUBSTR(c.cohort_month, 1, 4) AS INT)) * 12 +
        (CAST(STRFTIME('%m', o.order_date) AS INT) - CAST(SUBSTR(c.cohort_month, 6, 2) AS INT)) AS month_index
    FROM fact_orders o
    JOIN customer_first_order c ON o.customer_id = c.customer_id
    WHERE o.order_status NOT IN ('Cancelled')
    GROUP BY c.cohort_month, o.customer_id, month_index
),
cohort_sizes AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM customer_first_order
    GROUP BY cohort_month
)
SELECT 
    s.cohort_month,
    s.cohort_size,
    COUNT(DISTINCT CASE WHEN a.month_index = 0 THEN a.customer_id END) AS m0_active,
    COUNT(DISTINCT CASE WHEN a.month_index = 1 THEN a.customer_id END) AS m1_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 1 THEN a.customer_id END) * 100.0 / s.cohort_size, 1) AS m1_retention_pct,
    COUNT(DISTINCT CASE WHEN a.month_index = 2 THEN a.customer_id END) AS m2_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 2 THEN a.customer_id END) * 100.0 / s.cohort_size, 1) AS m2_retention_pct,
    COUNT(DISTINCT CASE WHEN a.month_index = 3 THEN a.customer_id END) AS m3_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 3 THEN a.customer_id END) * 100.0 / s.cohort_size, 1) AS m3_retention_pct,
    COUNT(DISTINCT CASE WHEN a.month_index = 6 THEN a.customer_id END) AS m6_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 6 THEN a.customer_id END) * 100.0 / s.cohort_size, 1) AS m6_retention_pct,
    COUNT(DISTINCT CASE WHEN a.month_index = 12 THEN a.customer_id END) AS m12_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 12 THEN a.customer_id END) * 100.0 / s.cohort_size, 1) AS m12_retention_pct
FROM cohort_sizes s
LEFT JOIN cohort_activity a ON s.cohort_month = a.cohort_month
GROUP BY s.cohort_month, s.cohort_size
ORDER BY s.cohort_month;


-- ------------------------------------------------------------------------------
-- QUERY 6: PARETO 80/20 ANALYSIS - REVENUE CONCENTRATION BY CUSTOMER DECILES
-- Evaluates cumulative revenue share generated across customer percentiles.
-- ------------------------------------------------------------------------------
WITH customer_spend AS (
    SELECT 
        customer_id,
        SUM(order_net_revenue) AS total_spend
    FROM fact_orders
    WHERE order_status NOT IN ('Cancelled')
    GROUP BY customer_id
),
deciled_customers AS (
    SELECT 
        customer_id,
        total_spend,
        NTILE(10) OVER (ORDER BY total_spend DESC) AS spend_decile
    FROM customer_spend
),
decile_summary AS (
    SELECT 
        spend_decile,
        COUNT(customer_id) AS customer_count,
        ROUND(SUM(total_spend), 2) AS decile_revenue,
        ROUND(AVG(total_spend), 2) AS decile_avg_spend
    FROM deciled_customers
    GROUP BY spend_decile
)
SELECT 
    spend_decile,
    customer_count,
    decile_revenue,
    decile_avg_spend,
    ROUND((decile_revenue / SUM(decile_revenue) OVER ()) * 100, 2) AS decile_revenue_share_pct,
    ROUND(
        SUM(decile_revenue) OVER (ORDER BY spend_decile ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) * 100.0 / 
        SUM(decile_revenue) OVER (), 2
    ) AS cumulative_revenue_share_pct
FROM decile_summary
ORDER BY spend_decile;


-- ------------------------------------------------------------------------------
-- QUERY 7: MARKET BASKET ANALYSIS - CO-PURCHASED PRODUCT CATEGORY PAIRS
-- Identifies top cross-sell and bundle affinity opportunities.
-- ------------------------------------------------------------------------------
WITH order_categories AS (
    SELECT DISTINCT 
        order_id,
        sub_category
    FROM fact_order_items
)
SELECT 
    a.sub_category AS item_a_subcategory,
    b.sub_category AS item_b_subcategory,
    COUNT(DISTINCT a.order_id) AS co_occurrence_orders
FROM order_categories a
JOIN order_categories b 
    ON a.order_id = b.order_id 
    AND a.sub_category < b.sub_category
GROUP BY a.sub_category, b.sub_category
ORDER BY co_occurrence_orders DESC
LIMIT 15;


-- ------------------------------------------------------------------------------
-- QUERY 8: ACQUISITION CHANNEL PERFORMANCE & UNIT ECONOMICS
-- Compares customer acquisition channels by Volume, AOV, LTV, and Margin %
-- ------------------------------------------------------------------------------
SELECT 
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) AS total_acquired_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(o.order_net_revenue), 2) AS total_net_revenue,
    ROUND(SUM(o.order_gross_profit), 2) AS total_gross_profit,
    ROUND(AVG(o.order_net_revenue), 2) AS average_order_value_aov,
    ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS historical_clv,
    ROUND((SUM(o.order_gross_profit) / NULLIF(SUM(o.order_net_revenue), 0)) * 100, 2) AS channel_gross_margin_pct,
    ROUND(CAST(COUNT(DISTINCT o.order_id) AS FLOAT) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS orders_per_customer
FROM dim_customers c
LEFT JOIN fact_orders o ON c.customer_id = o.customer_id AND o.order_status NOT IN ('Cancelled')
GROUP BY c.acquisition_channel
ORDER BY total_net_revenue DESC;
