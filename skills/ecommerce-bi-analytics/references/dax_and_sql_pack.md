# PostgreSQL Star Schema, SQL Window Queries & Power BI DAX Pack

Use these templates when deploying the analytics pipeline into PostgreSQL or Power BI Desktop.

---

## 1. PostgreSQL Star Schema DDL

```sql
CREATE TABLE dim_customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    email VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    country VARCHAR(50),
    acquisition_channel VARCHAR(100),
    signup_date DATE
);

CREATE TABLE dim_products (
    product_id VARCHAR(64) PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    sub_category VARCHAR(100),
    unit_cost NUMERIC(10, 2) CHECK (unit_cost >= 0),
    unit_price NUMERIC(10, 2) CHECK (unit_price >= 0)
);

CREATE TABLE fact_orders (
    order_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL REFERENCES dim_customers(customer_id),
    order_date TIMESTAMP NOT NULL,
    order_status VARCHAR(50) NOT NULL,
    order_net_revenue NUMERIC(12, 2) NOT NULL,
    order_cogs NUMERIC(12, 2),
    order_gross_profit NUMERIC(12, 2)
);

CREATE TABLE fact_order_items (
    order_item_id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES fact_orders(order_id),
    product_id VARCHAR(64) NOT NULL REFERENCES dim_products(product_id),
    quantity INT NOT NULL CHECK (quantity > 0),
    net_revenue NUMERIC(12, 2) NOT NULL,
    cogs NUMERIC(12, 2),
    gross_profit NUMERIC(12, 2)
);
```

---

## 2. Core PostgreSQL Analytical Queries

### A. Month-over-Month (MoM) Growth & Running Revenue
```sql
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS order_month,
        COUNT(DISTINCT order_id) AS order_volume,
        ROUND(SUM(order_net_revenue), 2) AS net_revenue,
        ROUND(SUM(order_gross_profit), 2) AS gross_profit
    FROM fact_orders
    WHERE LOWER(order_status) NOT IN ('cancelled', 'canceled', 'voided')
    GROUP BY 1
)
SELECT
    order_month,
    order_volume,
    net_revenue,
    LAG(net_revenue, 1) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(((net_revenue - LAG(net_revenue, 1) OVER (ORDER BY order_month)) /
           NULLIF(LAG(net_revenue, 1) OVER (ORDER BY order_month), 0)) * 100, 2) AS mom_growth_pct,
    ROUND(SUM(net_revenue) OVER (ORDER BY order_month), 2) AS cumulative_revenue
FROM monthly
ORDER BY order_month;
```

### B. Pure SQL RFM Quintiles (`NTILE(5)`)
```sql
WITH base AS (
    SELECT
        customer_id,
        EXTRACT(DAY FROM ((SELECT MAX(order_date) FROM fact_orders) - MAX(order_date))) AS recency_days,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(order_net_revenue) AS monetary
    FROM fact_orders
    WHERE LOWER(order_status) NOT IN ('cancelled', 'canceled', 'voided')
    GROUP BY customer_id
)
SELECT
    customer_id,
    recency_days,
    frequency,
    ROUND(monetary, 2) AS monetary,
    NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
FROM base;
```

### C. Pareto 80/20 Spend Deciles
```sql
WITH spend AS (
    SELECT customer_id, SUM(order_net_revenue) AS total_spend
    FROM fact_orders
    WHERE LOWER(order_status) NOT IN ('cancelled', 'canceled', 'voided')
    GROUP BY customer_id
),
deciles AS (
    SELECT customer_id, total_spend, NTILE(10) OVER (ORDER BY total_spend DESC) AS decile
    FROM spend
)
SELECT
    decile,
    COUNT(*) AS customer_count,
    ROUND(SUM(total_spend), 2) AS decile_revenue,
    ROUND(SUM(SUM(total_spend)) OVER (ORDER BY decile) * 100.0 / SUM(SUM(total_spend)) OVER (), 2) AS cumulative_pct
FROM deciles
GROUP BY decile
ORDER BY decile;
```

---

## 3. Power BI Core DAX Measures

```dax
Total Net Revenue =
CALCULATE(
    SUM(fact_order_items[net_revenue]),
    NOT(fact_orders[order_status] IN {"Cancelled", "Canceled", "Voided"})
)

Total Gross Profit =
[Total Net Revenue] - CALCULATE(SUM(fact_order_items[cogs]), NOT(fact_orders[order_status] IN {"Cancelled", "Canceled", "Voided"}))

Gross Profit Margin % = DIVIDE([Total Gross Profit], [Total Net Revenue], 0)

Total Completed Orders =
CALCULATE(DISTINCTCOUNT(fact_orders[order_id]), NOT(fact_orders[order_status] IN {"Cancelled", "Canceled", "Voided"}))

Average Order Value = DIVIDE([Total Net Revenue], [Total Completed Orders], 0)

MoM Revenue Growth % =
VAR PrevMonth = CALCULATE([Total Net Revenue], DATEADD('dim_date'[Date], -1, MONTH))
RETURN DIVIDE([Total Net Revenue] - PrevMonth, PrevMonth, 0)

Repeat Purchase Rate % =
VAR RepeatCustomers = COUNTROWS(FILTER(VALUES(dim_customers[customer_id]), CALCULATE([Total Completed Orders]) > 1))
VAR ActiveCustomers = CALCULATE(DISTINCTCOUNT(fact_orders[customer_id]), NOT(fact_orders[order_status] IN {"Cancelled", "Canceled", "Voided"}))
RETURN DIVIDE(RepeatCustomers, ActiveCustomers, 0)
```
