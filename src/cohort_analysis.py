"""
Cohort Analysis & Retention Engine Module
Constructs monthly acquisition cohorts, computes retention matrices,
evaluates churn velocity, and tracks Cumulative Customer Lifetime Value (LTV).
"""

import os
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_cohort_analysis(cleaned_data_path=None, output_dir=None):
    if cleaned_data_path is None:
        cleaned_data_path = os.path.join(PROJECT_ROOT, "data", "processed", "cleaned_transactions.csv")
    if output_dir is None:
        output_dir = os.path.join(PROJECT_ROOT, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    print("\n--- STEP 3: COHORT ANALYSIS & RETENTION DYNAMICS ---")
    
    df = pd.read_csv(cleaned_data_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df_valid = df[df["order_status"] != "Cancelled"].copy()

    # 1. Determine Customer Cohort Month (First Order Month)
    customer_cohort = df_valid.groupby("customer_id")["order_date"].min().dt.to_period("M").reset_index()
    customer_cohort.rename(columns={"order_date": "cohort_month"}, inplace=True)

    df_valid = df_valid.merge(customer_cohort, on="customer_id", how="left")
    df_valid["order_month"] = df_valid["order_date"].dt.to_period("M")

    # 2. Compute Cohort Index (Month offset from initial purchase)
    # (year_order - year_cohort) * 12 + (month_order - month_cohort)
    df_valid["cohort_index"] = (
        (df_valid["order_month"].dt.year - df_valid["cohort_month"].dt.year) * 12 +
        (df_valid["order_month"].dt.month - df_valid["cohort_month"].dt.month)
    )

    # 3. Customer Retention Count Matrix
    cohort_grouped = df_valid.groupby(["cohort_month", "cohort_index"])
    cohort_counts = cohort_grouped["customer_id"].nunique().reset_index()

    cohort_matrix_counts = cohort_counts.pivot(
        index="cohort_month",
        columns="cohort_index",
        values="customer_id"
    )

    # Cohort baseline size (Index 0 = 100%)
    cohort_sizes = cohort_matrix_counts.iloc[:, 0]
    cohort_matrix_rate = cohort_matrix_counts.divide(cohort_sizes, axis=0).round(4) * 100.0

    # 4. Cohort Revenue & Cumulative LTV Matrix
    cohort_revenue = cohort_grouped["net_revenue"].sum().reset_index()
    cohort_matrix_revenue = cohort_revenue.pivot(
        index="cohort_month",
        columns="cohort_index",
        values="net_revenue"
    ).fillna(0.0)

    # Cumulative Revenue per cohort
    cohort_cumulative_revenue = cohort_matrix_revenue.cumsum(axis=1)
    # Cumulative LTV per customer = Cumulative Revenue / Initial Cohort Size
    cohort_cumulative_ltv = cohort_cumulative_revenue.divide(cohort_sizes, axis=0).round(2)

    # Convert Period index to string for serialization
    cohort_matrix_counts.index = cohort_matrix_counts.index.astype(str)
    cohort_matrix_rate.index = cohort_matrix_rate.index.astype(str)
    cohort_matrix_revenue.index = cohort_matrix_revenue.index.astype(str)
    cohort_cumulative_ltv.index = cohort_cumulative_ltv.index.astype(str)

    # Save to disk
    counts_path = os.path.join(output_dir, "cohort_retention_counts.csv")
    rates_path = os.path.join(output_dir, "cohort_retention_rate.csv")
    revenue_path = os.path.join(output_dir, "cohort_revenue_matrix.csv")
    ltv_path = os.path.join(output_dir, "cohort_cumulative_ltv.csv")

    cohort_matrix_counts.to_csv(counts_path)
    cohort_matrix_rate.to_csv(rates_path)
    cohort_matrix_revenue.to_csv(revenue_path)
    cohort_cumulative_ltv.to_csv(ltv_path)

    print(f"Generated Cohort Matrices for {len(cohort_sizes)} cohorts:")
    print(f" -> Retention Counts saved: {counts_path}")
    print(f" -> Retention Rates saved:  {rates_path}")
    print(f" -> Cohort Revenue saved:   {revenue_path}")
    print(f" -> Cumulative LTV saved:   {ltv_path}")

    # Preview average retention curve across all cohorts
    avg_retention_curve = cohort_matrix_rate.mean(axis=0).head(12).round(2)
    print("\nAverage Retention Curve (Months 0-11):")
    for m, rate in avg_retention_curve.items():
        print(f"  Month {m:02d}: {rate:>5.1f}%")

    return cohort_matrix_counts, cohort_matrix_rate, cohort_cumulative_ltv

if __name__ == "__main__":
    run_cohort_analysis()
