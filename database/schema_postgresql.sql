-- ==============================================================================
-- E-COMMERCE ENTERPRISE DATA WAREHOUSE & ANALYTICS SCHEMA (PostgreSQL / Relational)
-- Purpose: Dimensional Modeling (Star Schema) for E-Commerce BI, RFM & Cohort Analysis
-- ==============================================================================

-- Drop existing tables/views if regenerating
DROP VIEW IF EXISTS v_customer_rfm CASCADE;
DROP VIEW IF EXISTS v_monthly_sales_kpi CASCADE;
DROP VIEW IF EXISTS v_category_profitability CASCADE;
DROP TABLE IF EXISTS fact_order_items CASCADE;
DROP TABLE IF EXISTS fact_orders CASCADE;
DROP TABLE IF EXISTS dim_products CASCADE;
DROP TABLE IF EXISTS dim_customers CASCADE;

-- ------------------------------------------------------------------------------
-- 1. DIMENSION: CUSTOMERS (dim_customers)
-- ------------------------------------------------------------------------------
CREATE TABLE dim_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    acquisition_channel VARCHAR(100) NOT NULL,
    signup_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_signup_date ON dim_customers(signup_date);
CREATE INDEX idx_customers_channel ON dim_customers(acquisition_channel);
CREATE INDEX idx_customers_location ON dim_customers(country, state, city);

-- ------------------------------------------------------------------------------
-- 2. DIMENSION: PRODUCTS (dim_products)
-- ------------------------------------------------------------------------------
CREATE TABLE dim_products (
    product_id VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    sub_category VARCHAR(100) NOT NULL,
    unit_cost NUMERIC(10, 2) NOT NULL CHECK (unit_cost >= 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price >= unit_cost),
    standard_discount_rate NUMERIC(4, 2) DEFAULT 0.0 CHECK (standard_discount_rate BETWEEN 0 AND 1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_category ON dim_products(category, sub_category);

-- ------------------------------------------------------------------------------
-- 3. FACT: ORDERS (fact_orders)
-- ------------------------------------------------------------------------------
CREATE TABLE fact_orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL REFERENCES dim_customers(customer_id) ON DELETE RESTRICT,
    order_date TIMESTAMP NOT NULL,
    shipping_date DATE,
    order_status VARCHAR(50) NOT NULL,
    shipping_cost NUMERIC(10, 2) DEFAULT 0.0,
    payment_method VARCHAR(50) NOT NULL,
    total_items INT NOT NULL CHECK (total_items > 0),
    order_gross_amount NUMERIC(12, 2) NOT NULL,
    order_discount_amount NUMERIC(12, 2) DEFAULT 0.0,
    order_net_revenue NUMERIC(12, 2) NOT NULL,
    order_cogs NUMERIC(12, 2) NOT NULL,
    order_gross_profit NUMERIC(12, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_orders_date ON fact_orders(order_date);
CREATE INDEX idx_orders_status ON fact_orders(order_status);

-- ------------------------------------------------------------------------------
-- 4. FACT: ORDER LINE ITEMS (fact_order_items)
-- ------------------------------------------------------------------------------
CREATE TABLE fact_order_items (
    order_item_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL REFERENCES fact_orders(order_id) ON DELETE CASCADE,
    product_id VARCHAR(20) NOT NULL REFERENCES dim_products(product_id) ON DELETE RESTRICT,
    product_name VARCHAR(255),
    category VARCHAR(100),
    sub_category VARCHAR(100),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL,
    unit_cost NUMERIC(10, 2) NOT NULL,
    discount_applied NUMERIC(10, 2) DEFAULT 0.0,
    gross_revenue NUMERIC(12, 2) NOT NULL,
    net_revenue NUMERIC(12, 2) NOT NULL,
    cogs NUMERIC(12, 2) NOT NULL,
    gross_profit NUMERIC(12, 2) NOT NULL,
    profit_margin_pct NUMERIC(6, 2)
);

CREATE INDEX idx_items_order ON fact_order_items(order_id);
CREATE INDEX idx_items_product ON fact_order_items(product_id);
CREATE INDEX idx_items_category ON fact_order_items(category);

-- ------------------------------------------------------------------------------
-- 5. MATERIALIZED & ANALYTICAL VIEWS
-- ------------------------------------------------------------------------------

-- View 1: Monthly Sales, Orders, AOV & Profit Margin KPI View
CREATE VIEW v_monthly_sales_kpi AS
SELECT 
    DATE_TRUNC('month', order_date) AS order_month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    SUM(order_net_revenue) AS total_net_revenue,
    SUM(order_cogs) AS total_cogs,
    SUM(order_gross_profit) AS total_gross_profit,
    ROUND((SUM(order_gross_profit) / NULLIF(SUM(order_net_revenue), 0) * 100), 2) AS gross_profit_margin_pct,
    ROUND((SUM(order_net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0)), 2) AS average_order_value_aov
FROM fact_orders
WHERE order_status NOT IN ('Cancelled')
GROUP BY 1
ORDER BY 1;

-- View 2: Product Category Profitability Summary
CREATE VIEW v_category_profitability AS
SELECT 
    p.category,
    p.sub_category,
    COUNT(DISTINCT i.order_id) AS total_orders_involved,
    SUM(i.quantity) AS total_units_sold,
    SUM(i.gross_revenue) AS total_gross_sales,
    SUM(i.discount_applied) AS total_discounts,
    SUM(i.net_revenue) AS total_net_revenue,
    SUM(i.cogs) AS total_cogs,
    SUM(i.gross_profit) AS total_gross_profit,
    ROUND((SUM(i.gross_profit) / NULLIF(SUM(i.net_revenue), 0) * 100), 2) AS gross_margin_pct
FROM fact_order_items i
JOIN dim_products p ON i.product_id = p.product_id
JOIN fact_orders o ON i.order_id = o.order_id
WHERE o.order_status NOT IN ('Cancelled')
GROUP BY p.category, p.sub_category
ORDER BY total_net_revenue DESC;

-- View 3: Customer Base RFM Input View (Recency, Frequency, Monetary)
CREATE VIEW v_customer_rfm AS
WITH order_clean AS (
    SELECT 
        customer_id,
        order_date,
        order_net_revenue
    FROM fact_orders
    WHERE order_status NOT IN ('Cancelled')
),
reference_date AS (
    SELECT MAX(order_date) AS max_date FROM order_clean
)
SELECT 
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.email,
    c.acquisition_channel,
    c.city,
    c.state,
    c.country,
    c.signup_date,
    COUNT(o.order_date) AS frequency,
    ROUND(SUM(o.order_net_revenue), 2) AS monetary_value,
    ROUND(JULIANDAY((SELECT max_date FROM reference_date)) - JULIANDAY(MAX(o.order_date))) AS recency_days,
    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS last_order_date
FROM dim_customers c
JOIN order_clean o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, customer_name, c.email, c.acquisition_channel, c.city, c.state, c.country, c.signup_date;
