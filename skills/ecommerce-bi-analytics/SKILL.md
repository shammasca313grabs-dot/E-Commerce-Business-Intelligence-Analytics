---
name: ecommerce-bi-analytics
description: End-to-end e-commerce business intelligence, RFM customer segmentation, cohort retention & LTV analysis, Pareto spend concentration, and product profitability reporting on any store order export (Shopify, WooCommerce, Stripe, custom CSV, Excel, or SQLite/PostgreSQL). Use when a user wants to analyze e-commerce sales, audit unit economics, identify high-value or at-risk churn customers, run RFM or cohort retention, or generate executive BI dashboards and campaign target lists.
license: MIT
compatibility: Requires Python 3.9+ with pandas, numpy, matplotlib, and seaborn.
metadata:
  author: Muhammed Shammas
  version: "1.0.0"
---

# E-Commerce Business Intelligence & Customer Analytics Skill

Turn any raw e-commerce transaction export into an executive BI suite: KPI scorecards, 9-tier RFM customer segmentation, ready-to-launch churn win-back CSVs, monthly cohort retention & cumulative LTV matrices, Pareto 80/20 decile analysis, category profitability, Power BI DAX measures, and high-resolution dashboard visuals.

---

## When to Use / Scope Boundaries

- **Use this skill when** the user provides order/transaction data (CSV, TSV, XLSX, or SQLite/PostgreSQL table) and wants sales KPIs, RFM segmentation, cohort retention, LTV curves, product margin analysis, or targeted marketing campaign lists.
- **Do not use this skill for** individual-level clinical/medical data, real-time streaming ingestion, or predicting financial stock prices.

---

## Step-by-Step Execution Procedure

### Step 1: Inspect the User's Data Source
1. Locate the input dataset(s) in the user's workspace (e.g., `orders.csv`, Shopify export, WooCommerce export, or SQLite DB).
2. Read the first 5–10 rows and inspect column headers.
3. Consult `references/schema_mapping_guide.md` if column names are non-standard (e.g., Shopify's `Email`, `Created at`, `Total`, `Lineitem name` vs. standard `customer_id`, `order_date`, `net_revenue`).

### Step 2: Run the Automated Analytics Pipeline
Execute `scripts/analyze_ecommerce.py` against the dataset. The script automatically detects common column names across Shopify, WooCommerce, and generic BI schemas, or accepts explicit `--*-col` overrides.

```bash
python scripts/analyze_ecommerce.py \
  --input path/to/orders.csv \
  --output-dir ./bi_output
```

Optional overrides when auto-detection needs guidance:
```bash
python scripts/analyze_ecommerce.py \
  --input path/to/orders.csv \
  --output-dir ./bi_output \
  --customer-col customer_email \
  --order-col order_number \
  --date-col created_at \
  --amount-col total_price \
  --cost-col unit_cost \
  --category-col product_type \
  --status-col financial_status \
  --exclude-statuses "cancelled,refunded,voided"
```

For multi-table inputs (separate orders + line items or PostgreSQL/SQLite):
- Join or pass `--items-input path/to/order_items.csv --order-col order_id` or read `references/dax_and_sql_pack.md` to run the SQL Star Schema queries directly in PostgreSQL/SQLite.

### Step 3: Verify Generated Artifacts
Confirm that `./bi_output/` contains:
1. `EXECUTIVE_REPORT.md` — Boardroom-ready summary of KPIs, Pareto concentration, RFM strategy, cohort survival, and 90-day roadmap.
2. `dashboard.html` — Self-contained interactive HTML dashboard with visual charts.
3. `visuals/` — High-resolution (300 DPI) PNG charts:
   - `01_executive_kpi_overview.png`
   - `02_rfm_segmentation_dashboard.png`
   - `03_cohort_retention_heatmap.png`
   - `04_product_profitability_matrix.png` (generated when category/product data exists)
4. `data/` — Actionable CSV & JSON outputs:
   - `executive_kpi_summary.json` & `.csv`
   - `rfm_customer_segments.csv` (all customers with R/F/M scores & recommended campaign actions)
   - `rfm_segment_summary.csv`
   - `winback_targets_at_risk.csv` (prioritized list of `At-Risk Value Customers` and `Can't Lose Them` for CRM/email import)
   - `cohort_retention_rate.csv` & `cohort_cumulative_ltv.csv`
   - `pareto_deciles.csv`
   - `category_profitability.csv` (when category data exists)

### Step 4: Present Findings & Next Actions
When reporting back to the user:
1. Present the **Executive KPI Scorecard** (Net Revenue, Gross Profit/Margin if cost is available, Completed Orders, AOV, Repeat Buyer Rate, Historical CLV).
2. Highlight **Pareto Concentration** (Top 10% and Top 20% revenue share).
3. Surface **Immediate Revenue at Risk** from `winback_targets_at_risk.csv` (exact customer count, historical spend at risk, and recommended win-back incentive).
4. Highlight **Margin & Merchandising Levers** (highest vs. lowest margin categories if cost/category exist) and **Cohort Retention Plateau** (Month 1 drop vs. steady-state retention).
5. If the user wants a **Power BI** dashboard, supply the Star Schema model and DAX measures from `references/dax_and_sql_pack.md`.

---

## Output Contract & Guardrails
- **Never fabricate missing metrics:** If `cost`/`cogs` is absent in the source data, report Gross Revenue / Net Revenue accurately and state explicitly that Gross Profit & Margin % could not be computed without unit cost data.
- **Exclude cancellations/voids:** Always exclude cancelled/voided orders before calculating realized revenue, RFM scores, and cohorts.
- **Preserve privacy:** Never include raw customer PII (names/emails) in summary markdown reports unless explicitly requested; keep PII isolated in `rfm_customer_segments.csv` and `winback_targets_at_risk.csv`.
