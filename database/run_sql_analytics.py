"""
Automated SQL Analytics Query Runner
Executes the analytical SQL queries, outputs executive tables, and exports CSV result sets.
"""

import os
import sqlite3
import pandas as pd
from datetime import datetime

def run_analytics(db_path="database/ecommerce.db", output_dir="data/processed/sql_results"):
    os.makedirs(output_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    
    print("=" * 80)
    print(" E-COMMERCE BUSINESS INTELLIGENCE & SQL ANALYTICS EXECUTION SUITE")
    print("=" * 80)

    queries = {
        "01_executive_kpis": """
        SELECT 
            COUNT(DISTINCT o.order_id) AS total_orders,
            COUNT(DISTINCT o.customer_id) AS total_customers,
            SUM(o.total_items) AS total_units_sold,
            ROUND(SUM(o.order_gross_amount), 2) AS gross_sales_gmv,
            ROUND(SUM(o.order_discount_amount), 2) AS total_discounts,
            ROUND(SUM(o.order_net_revenue), 2) AS total_net_revenue,
            ROUND(SUM(o.order_gross_profit), 2) AS total_gross_profit,
            ROUND((SUM(o.order_gross_profit) / NULLIF(SUM(o.order_net_revenue), 0)) * 100, 2) AS gross_profit_margin_pct,
            ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS aov,
            ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT o.customer_id), 0), 2) AS revenue_per_customer
        FROM fact_orders o
        WHERE o.order_status NOT IN ('Cancelled');
        """,

        "02_monthly_trend_mom": """
        WITH monthly_metrics AS (
            SELECT 
                STRFTIME('%Y-%m', order_date) AS order_month,
                COUNT(DISTINCT order_id) AS order_volume,
                ROUND(SUM(order_net_revenue), 2) AS net_revenue,
                ROUND(SUM(order_gross_profit), 2) AS gross_profit
            FROM fact_orders
            WHERE order_status NOT IN ('Cancelled')
            GROUP BY 1
        )
        SELECT 
            order_month,
            order_volume,
            net_revenue,
            LAG(net_revenue, 1) OVER (ORDER BY order_month) AS prev_month_revenue,
            ROUND(
                ((net_revenue - LAG(net_revenue, 1) OVER (ORDER BY order_month)) / 
                NULLIF(LAG(net_revenue, 1) OVER (ORDER BY order_month), 0)) * 100, 2
            ) AS mom_growth_pct,
            gross_profit,
            ROUND((gross_profit / NULLIF(net_revenue, 0)) * 100, 2) AS gross_margin_pct
        FROM monthly_metrics
        ORDER BY order_month;
        """,

        "03_category_profitability": """
        SELECT 
            i.category,
            COUNT(DISTINCT i.order_id) AS total_orders,
            SUM(i.quantity) AS units_sold,
            ROUND(SUM(i.gross_revenue), 2) AS gross_revenue,
            ROUND(SUM(i.discount_applied), 2) AS discounts,
            ROUND(SUM(i.net_revenue), 2) AS net_revenue,
            ROUND(SUM(i.gross_profit), 2) AS gross_profit,
            ROUND((SUM(i.gross_profit) / NULLIF(SUM(i.net_revenue), 0)) * 100, 2) AS gross_margin_pct,
            ROUND(
                (SUM(i.net_revenue) / SUM(SUM(i.net_revenue)) OVER ()) * 100, 2
            ) AS revenue_share_pct
        FROM fact_order_items i
        JOIN fact_orders o ON i.order_id = o.order_id
        WHERE o.order_status NOT IN ('Cancelled')
        GROUP BY i.category
        ORDER BY gross_profit DESC;
        """,

        "04_sql_rfm_segments": """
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
                NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
                NTILE(5) OVER (ORDER BY order_frequency ASC) AS f_score,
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
                CASE 
                    WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
                    WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
                    WHEN r_score >= 4 AND f_score < 3 THEN 'New / Potential Loyalists'
                    WHEN r_score >= 3 AND f_score >= 1 AND m_score >= 3 THEN 'Promising High-Spenders'
                    WHEN r_score = 2 AND f_score >= 3 THEN 'At-Risk Value Customers'
                    WHEN r_score <= 2 AND f_score >= 4 AND m_score >= 4 THEN 'Can''t Lose Them'
                    WHEN r_score = 2 AND f_score <= 2 THEN 'Hibernating / Slipping'
                    WHEN r_score = 1 AND f_score = 1 THEN 'Lost / Churned'
                    ELSE 'Needs Attention / Mid-Tier'
                END AS customer_segment
            FROM rfm_ranked
        )
        SELECT 
            customer_segment,
            COUNT(customer_id) AS customer_count,
            ROUND((COUNT(customer_id) * 100.0 / (SELECT COUNT(*) FROM rfm_scored)), 2) AS customer_pct,
            ROUND(AVG(recency_days), 1) AS avg_recency,
            ROUND(AVG(order_frequency), 2) AS avg_orders,
            ROUND(AVG(total_monetary_spend), 2) AS avg_spend,
            ROUND(SUM(total_monetary_spend), 2) AS total_revenue,
            ROUND((SUM(total_monetary_spend) * 100.0 / (SELECT SUM(total_monetary_spend) FROM rfm_scored)), 2) AS revenue_share_pct
        FROM rfm_scored
        GROUP BY customer_segment
        ORDER BY total_revenue DESC;
        """,

        "05_acquisition_channel_roi": """
        SELECT 
            c.acquisition_channel,
            COUNT(DISTINCT c.customer_id) AS customers_acquired,
            COUNT(DISTINCT o.order_id) AS total_orders,
            ROUND(SUM(o.order_net_revenue), 2) AS total_revenue,
            ROUND(SUM(o.order_gross_profit), 2) AS total_gross_profit,
            ROUND(AVG(o.order_net_revenue), 2) AS avg_order_value,
            ROUND(SUM(o.order_net_revenue) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS customer_lifetime_value,
            ROUND((SUM(o.order_gross_profit) / NULLIF(SUM(o.order_net_revenue), 0)) * 100, 2) AS gross_margin_pct
        FROM dim_customers c
        LEFT JOIN fact_orders o ON c.customer_id = o.customer_id AND o.order_status NOT IN ('Cancelled')
        GROUP BY c.acquisition_channel
        ORDER BY total_revenue DESC;
        """,

        "06_pareto_deciles": """
        WITH customer_spend AS (
            SELECT 
                customer_id,
                SUM(order_net_revenue) AS total_spend
            FROM fact_orders
            WHERE order_status NOT IN ('Cancelled')
            GROUP BY customer_id
        ),
        deciles AS (
            SELECT 
                customer_id,
                total_spend,
                NTILE(10) OVER (ORDER BY total_spend DESC) AS decile
            FROM customer_spend
        )
        SELECT 
            decile,
            COUNT(customer_id) AS customer_count,
            ROUND(SUM(total_spend), 2) AS decile_revenue,
            ROUND((SUM(total_spend) / SUM(SUM(total_spend)) OVER ()) * 100, 2) AS revenue_share_pct,
            ROUND(
                SUM(SUM(total_spend)) OVER (ORDER BY decile ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) * 100.0 / 
                SUM(SUM(total_spend)) OVER (), 2
            ) AS cumulative_revenue_pct
        FROM deciles
        GROUP BY decile
        ORDER BY decile;
        """
    }

    for name, query in queries.items():
        print(f"\n---> Executing Query: {name}")
        df = pd.read_sql_query(query, conn)
        out_csv = os.path.join(output_dir, f"{name}.csv")
        df.to_csv(out_csv, index=False)
        print(df.to_string(index=False))
        print(f"Saved: {out_csv}")

    conn.close()
    print("\n" + "=" * 80)
    print(f" All SQL analytics successfully executed and saved in: {output_dir}")
    print("=" * 80)

if __name__ == "__main__":
    run_analytics()
