"""
Database Setup & ETL Ingestion Pipeline
Loads raw CSV datasets into an enterprise-grade SQLite / PostgreSQL relational schema.
Creates star schema dimension and fact tables, primary/foreign key indexes, and analytical views.
"""

import os
import sys
import sqlite3
import pandas as pd
from datetime import datetime

def setup_database(db_path="database/ecommerce.db", data_dir="data/raw"):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Connecting to database at: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Read Raw CSVs
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Loading CSV datasets from {data_dir}...")
    df_customers = pd.read_csv(os.path.join(data_dir, "customers.csv"))
    df_products = pd.read_csv(os.path.join(data_dir, "products.csv"))
    df_orders = pd.read_csv(os.path.join(data_dir, "orders.csv"))
    df_items = pd.read_csv(os.path.join(data_dir, "order_items.csv"))

    # 2. Create Schema Tables
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Creating Relational Schema (Star Schema)...")
    cursor.executescript("""
    DROP VIEW IF EXISTS v_monthly_sales_kpi;
    DROP VIEW IF EXISTS v_category_profitability;
    DROP VIEW IF EXISTS v_customer_rfm;
    DROP TABLE IF EXISTS fact_order_items;
    DROP TABLE IF EXISTS fact_orders;
    DROP TABLE IF EXISTS dim_products;
    DROP TABLE IF EXISTS dim_customers;

    CREATE TABLE dim_customers (
        customer_id TEXT PRIMARY KEY,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL,
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        country TEXT NOT NULL,
        acquisition_channel TEXT NOT NULL,
        signup_date TEXT NOT NULL
    );

    CREATE TABLE dim_products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        sub_category TEXT NOT NULL,
        unit_cost REAL NOT NULL,
        unit_price REAL NOT NULL,
        standard_discount_rate REAL DEFAULT 0.0
    );

    CREATE TABLE fact_orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        order_date TEXT NOT NULL,
        shipping_date TEXT,
        order_status TEXT NOT NULL,
        shipping_cost REAL DEFAULT 0.0,
        payment_method TEXT NOT NULL,
        total_items INTEGER NOT NULL,
        order_gross_amount REAL NOT NULL,
        order_discount_amount REAL DEFAULT 0.0,
        order_net_revenue REAL NOT NULL,
        order_cogs REAL NOT NULL,
        order_gross_profit REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id)
    );

    CREATE TABLE fact_order_items (
        order_item_id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        product_name TEXT,
        category TEXT,
        sub_category TEXT,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        unit_cost REAL NOT NULL,
        discount_applied REAL DEFAULT 0.0,
        gross_revenue REAL NOT NULL,
        net_revenue REAL NOT NULL,
        cogs REAL NOT NULL,
        gross_profit REAL NOT NULL,
        profit_margin_pct REAL,
        FOREIGN KEY (order_id) REFERENCES fact_orders(order_id),
        FOREIGN KEY (product_id) REFERENCES dim_products(product_id)
    );

    -- Performance Indexes
    CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
    CREATE INDEX idx_orders_date ON fact_orders(order_date);
    CREATE INDEX idx_items_order ON fact_order_items(order_id);
    CREATE INDEX idx_items_product ON fact_order_items(product_id);
    CREATE INDEX idx_items_category ON fact_order_items(category);
    """)

    # 3. Load Data into Tables
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Ingesting records into tables...")
    df_customers.to_sql("dim_customers", conn, if_exists="append", index=False)
    print(f" -> dim_customers: {len(df_customers):,} rows loaded.")
    df_products.to_sql("dim_products", conn, if_exists="append", index=False)
    print(f" -> dim_products: {len(df_products):,} rows loaded.")
    df_orders.to_sql("fact_orders", conn, if_exists="append", index=False)
    print(f" -> fact_orders: {len(df_orders):,} rows loaded.")
    df_items.to_sql("fact_order_items", conn, if_exists="append", index=False)
    print(f" -> fact_order_items: {len(df_items):,} rows loaded.")

    # 4. Create Analytical Views
    cursor.executescript("""
    CREATE VIEW v_monthly_sales_kpi AS
    SELECT 
        STRFTIME('%Y-%m', order_date) AS order_month,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS active_customers,
        ROUND(SUM(order_net_revenue), 2) AS total_net_revenue,
        ROUND(SUM(order_cogs), 2) AS total_cogs,
        ROUND(SUM(order_gross_profit), 2) AS total_gross_profit,
        ROUND((SUM(order_gross_profit) / NULLIF(SUM(order_net_revenue), 0) * 100), 2) AS gross_profit_margin_pct,
        ROUND((SUM(order_net_revenue) / NULLIF(COUNT(DISTINCT order_id), 0)), 2) AS average_order_value_aov
    FROM fact_orders
    WHERE order_status NOT IN ('Cancelled')
    GROUP BY 1
    ORDER BY 1;

    CREATE VIEW v_category_profitability AS
    SELECT 
        category,
        sub_category,
        COUNT(DISTINCT order_id) AS total_orders_involved,
        SUM(quantity) AS total_units_sold,
        ROUND(SUM(gross_revenue), 2) AS total_gross_sales,
        ROUND(SUM(discount_applied), 2) AS total_discounts,
        ROUND(SUM(net_revenue), 2) AS total_net_revenue,
        ROUND(SUM(cogs), 2) AS total_cogs,
        ROUND(SUM(gross_profit), 2) AS total_gross_profit,
        ROUND((SUM(gross_profit) / NULLIF(SUM(net_revenue), 0) * 100), 2) AS gross_margin_pct
    FROM fact_order_items
    GROUP BY category, sub_category
    ORDER BY total_net_revenue DESC;
    """)

    conn.commit()
    conn.close()
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Database initialization & ETL complete successfully!\n")

if __name__ == "__main__":
    setup_database()
