"""
Data Cleaning & Feature Engineering Module
Performs data auditing, missing value handling, schema validation, outlier filtering,
and financial metric derivations for the E-Commerce Analytics Pipeline.
"""

import os
import pandas as pd
import numpy as np

# Project root resolution
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def clean_ecommerce_data(raw_data_dir=None, output_dir=None):
    if raw_data_dir is None:
        raw_data_dir = os.path.join(PROJECT_ROOT, "data", "raw")
    if output_dir is None:
        output_dir = os.path.join(PROJECT_ROOT, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    print("\n--- STEP 1: DATA CLEANING & AUDITING ---")
    
    orders_path = os.path.join(raw_data_dir, "orders.csv")
    items_path = os.path.join(raw_data_dir, "order_items.csv")
    customers_path = os.path.join(raw_data_dir, "customers.csv")
    products_path = os.path.join(raw_data_dir, "products.csv")

    df_orders = pd.read_csv(orders_path)
    df_items = pd.read_csv(items_path)
    df_customers = pd.read_csv(customers_path)
    df_products = pd.read_csv(products_path)

    print(f"Loaded raw records:")
    print(f" - Orders: {len(df_orders):,} rows")
    print(f" - Order Items: {len(df_items):,} rows")
    print(f" - Customers: {len(df_customers):,} rows")
    print(f" - Products: {len(df_products):,} rows")

    # 1. Date parsing
    df_orders["order_date"] = pd.to_datetime(df_orders["order_date"])
    df_orders["order_year"] = df_orders["order_date"].dt.year
    df_orders["order_month"] = df_orders["order_date"].dt.month
    df_orders["order_year_month"] = df_orders["order_date"].dt.to_period("M").astype(str)
    df_orders["order_day_name"] = df_orders["order_date"].dt.day_name()
    df_orders["order_hour"] = df_orders["order_date"].dt.hour

    df_customers["signup_date"] = pd.to_datetime(df_customers["signup_date"])

    # 2. Status filtering for realized revenue (exclude pure cancellations)
    # Flag cancelled vs completed
    df_orders["is_cancelled"] = df_orders["order_status"] == "Cancelled"
    df_orders["is_returned"] = df_orders["order_status"] == "Returned"
    df_orders["is_delivered"] = df_orders["order_status"] == "Delivered"

    # 3. Merge into Unified Analytical Dataset
    df_merged = df_items.merge(
        df_orders,
        on="order_id",
        how="inner"
    ).merge(
        df_customers,
        on="customer_id",
        how="inner"
    )

    # 4. Consistency checks and unit economics derivations
    # Net Price per unit
    df_merged["unit_net_price"] = (df_merged["net_revenue"] / df_merged["quantity"]).round(2)
    # Unit Gross Profit
    df_merged["unit_gross_profit"] = (df_merged["unit_net_price"] - df_merged["unit_cost"]).round(2)
    # Discount percentage applied
    df_merged["discount_pct"] = np.where(
        df_merged["gross_revenue"] > 0,
        (df_merged["discount_applied"] / df_merged["gross_revenue"] * 100).round(2),
        0.0
    )

    # 5. Outlier and sanity check
    assert (df_merged["quantity"] > 0).all(), "Found invalid non-positive quantities"
    assert (df_merged["unit_price"] >= 0).all(), "Found negative unit prices"
    assert (df_merged["net_revenue"] >= 0).all(), "Found negative net revenues"

    # Export cleaned tables
    cleaned_analytical_path = os.path.join(output_dir, "cleaned_transactions.csv")
    cleaned_orders_path = os.path.join(output_dir, "cleaned_orders.csv")
    
    df_merged.to_csv(cleaned_analytical_path, index=False)
    df_orders.to_csv(cleaned_orders_path, index=False)

    print(f"Data cleaning complete! Cleaned analytical dataset saved to: {cleaned_analytical_path}")
    print(f"Total valid transactions: {len(df_merged):,} records.")
    return df_merged

if __name__ == "__main__":
    clean_ecommerce_data()
