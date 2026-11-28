"""
Master E-Commerce Analytics Pipeline Runner
Executes data ingestion, data cleaning, RFM segmentation, cohort analysis,
and executive KPI compilation in a single end-to-end execution.
"""

import sys
import time
from datetime import datetime

from data_cleaning import clean_ecommerce_data
from rfm_analysis import calculate_rfm_segments
from cohort_analysis import run_cohort_analysis
from kpi_metrics import compute_all_kpis

def run_full_pipeline():
    start_time = time.time()
    print("=" * 80)
    print(" E-COMMERCE BUSINESS INTELLIGENCE & CUSTOMER ANALYTICS PIPELINE")
    print(f" Execution Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    try:
        # Step 1: Data Cleaning
        df_cleaned = clean_ecommerce_data()
        
        # Step 2: RFM Customer Segmentation
        rfm_cust, rfm_summary = calculate_rfm_segments()
        
        # Step 3: Cohort Retention Dynamics
        cohort_counts, cohort_rates, cohort_ltv = run_cohort_analysis()
        
        # Step 4: Executive Business Intelligence KPIs
        kpis = compute_all_kpis()

        elapsed = time.time() - start_time
        print("\n" + "=" * 80)
        print(f" PIPELINE EXECUTED SUCCESSFULLY IN {elapsed:.2f} SECONDS!")
        print(" All processed datasets are available in 'data/processed/'")
        print("=" * 80)

    except Exception as e:
        print(f"\n[ERROR] Pipeline execution failed: {str(e)}", file=sys.stderr)
        raise e

if __name__ == "__main__":
    run_full_pipeline()
