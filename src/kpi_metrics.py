"""
E-Commerce Business Intelligence & Executive KPI Computation Engine
Aggregates sales velocity, customer health, product margins, and channel efficiency metrics.
"""

import os
import json
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def compute_all_kpis(cleaned_data_path=None, output_dir=None):
    if cleaned_data_path is None:
        cleaned_data_path = os.path.join(PROJECT_ROOT, "data", "processed", "cleaned_transactions.csv")
    if output_dir is None:
        output_dir = os.path.join(PROJECT_ROOT, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    print("\n--- STEP 4: EXECUTIVE KPI COMPUTATION ENGINE ---")
    
    df = pd.read_csv(cleaned_data_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df_valid = df[df["order_status"] != "Cancelled"].copy()

    # 1. High-Level Financials
    total_gmv = float(df_valid["gross_revenue"].sum().round(2))
    total_discounts = float(df_valid["discount_applied"].sum().round(2))
    total_net_revenue = float(df_valid["net_revenue"].sum().round(2))
    total_cogs = float(df_valid["cogs"].sum().round(2))
    total_gross_profit = float((total_net_revenue - total_cogs))
    gross_margin_pct = round((total_gross_profit / total_net_revenue * 100), 2)
    effective_discount_rate = round((total_discounts / total_gmv * 100), 2)

    # 2. Operational & Order Volume Metrics
    total_orders = int(df_valid["order_id"].nunique())
    total_units_sold = int(df_valid["quantity"].sum())
    aov = round(total_net_revenue / total_orders, 2)
    upt = round(total_units_sold / total_orders, 2) # Units Per Transaction

    # 3. Customer Base & Retention Metrics
    total_customers = int(df_valid["customer_id"].nunique())
    customer_order_counts = df_valid.groupby("customer_id")["order_id"].nunique()
    repeat_customers = int((customer_order_counts > 1).sum())
    one_time_customers = int((customer_order_counts == 1).sum())
    repeat_purchase_rate = round((repeat_customers / total_customers * 100), 2)
    avg_orders_per_customer = round(customer_order_counts.mean(), 2)
    historical_clv = round(total_net_revenue / total_customers, 2)

    # 4. Returns & Fulfillment Metrics
    returned_orders = int((df["order_status"] == "Returned").sum())
    total_all_orders = int(df["order_id"].nunique())
    return_rate_pct = round((returned_orders / total_all_orders * 100), 2)

    kpis = {
        "financial_kpis": {
            "gross_merchandise_value_gmv": total_gmv,
            "total_discounts_granted": total_discounts,
            "effective_discount_depth_pct": effective_discount_rate,
            "total_net_revenue": total_net_revenue,
            "total_cost_of_goods_sold_cogs": total_cogs,
            "total_gross_profit": round(total_gross_profit, 2),
            "gross_profit_margin_pct": gross_margin_pct
        },
        "order_kpis": {
            "total_completed_orders": total_orders,
            "total_units_sold": total_units_sold,
            "average_order_value_aov": aov,
            "units_per_transaction_upt": upt,
            "return_rate_pct": return_rate_pct
        },
        "customer_kpis": {
            "total_transacting_customers": total_customers,
            "repeat_customers_count": repeat_customers,
            "single_purchase_customers_count": one_time_customers,
            "repeat_purchase_rate_pct": repeat_purchase_rate,
            "avg_orders_per_customer": avg_orders_per_customer,
            "average_historical_clv": historical_clv
        }
    }

    # Save JSON summary
    json_path = os.path.join(output_dir, "executive_kpi_summary.json")
    with open(json_path, "w") as f:
        json.dump(kpis, f, indent=4)

    # Flatten for CSV report
    flattened_kpis = []
    for category, metrics in kpis.items():
        for metric_name, val in metrics.items():
            flattened_kpis.append({
                "kpi_category": category,
                "metric_name": metric_name,
                "metric_value": val
            })
    df_kpi = pd.DataFrame(flattened_kpis)
    csv_path = os.path.join(output_dir, "executive_kpi_summary.csv")
    df_kpi.to_csv(csv_path, index=False)

    print("Executive KPI Dashboard:")
    print(f" -> Net Revenue:          ${total_net_revenue:,.2f}")
    print(f" -> Gross Profit:         ${total_gross_profit:,.2f} ({gross_margin_pct}%)")
    print(f" -> Total Orders:         {total_orders:,}")
    print(f" -> AOV:                  ${aov:.2f}")
    print(f" -> Total Customers:      {total_customers:,}")
    print(f" -> Repeat Purchase Rate: {repeat_purchase_rate}%")
    print(f" -> Average CLV:          ${historical_clv:,.2f}")
    print(f"Saved KPI artifacts: {json_path} & {csv_path}")

    return kpis

if __name__ == "__main__":
    compute_all_kpis()
