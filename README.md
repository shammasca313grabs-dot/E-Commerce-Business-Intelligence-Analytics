# E-Commerce Business Intelligence & Customer Analytics

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15%2B-336791.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-Desktop-F2C811.svg?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458.svg?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![SQLite](https://img.shields.io/badge/SQLite-Warehouse-003B57.svg?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Status](https://img.shields.io/badge/Project_Status-Production_Ready-success.svg)]()

> **Project Timeline:** Nov 2025 – Dec 2025  
> **Author:** Muhammed Shammas  
> **Domain:** E-Commerce, Retail Analytics, Growth Engineering, Customer Retention

---

## 📌 Executive Summary

This project delivers an enterprise-grade, end-to-end **Business Intelligence & Customer Analytics Pipeline** built using **Python, SQL, PostgreSQL, and Power BI**. Spanning two full operating years (2024–2025), the analytics suite processes **27,431 completed transactions** across **4,394 transacting accounts**, diagnosing top-line sales velocity, bottom-line profitability, customer retention dynamics, and unit economics.

By integrating statistical **RFM Segmentation (Recency, Frequency, Monetary)** with **Monthly Acquisition Cohort Retention Analysis**, this project uncovers critical revenue concentration patterns, models customer lifetime value (LTV), and produces actionable targeting strategies to defend **\$981K+ in at-risk revenue** while unlocking margin expansion opportunities across product categories.

```
+---------------------------------------------------------------------------------------------------+
|                                  EXECUTIVE SCORECARD AT A GLANCE                                  |
+--------------------------+--------------------------+---------------------+-----------------------+
| TOTAL NET REVENUE        | TOTAL GROSS PROFIT       | BLENDED MARGIN      | TOTAL ORDERS          |
| $11,108,616.50           | $3,533,000.93            | 31.80%              | 27,431 Completed      |
+--------------------------+--------------------------+---------------------+-----------------------+
| AVERAGE ORDER VALUE      | REPEAT PURCHASE RATE     | HISTORICAL CLV      | PARETO CONCENTRATION  |
| $404.97                  | 79.45% (3,491 Buyers)    | $2,528.13           | Top 20% = 61.94% Rev  |
+--------------------------+--------------------------+---------------------+-----------------------+
```

---

## 🏛️ End-to-End System Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["1. Data Ingestion & Storage"]
        RawCSV["Raw Data Sources<br/>(Customers, Orders, Items, Products)"] --> Cleaner["Python Data Cleaning & Validation<br/>(src/data_cleaning.py)"]
        Cleaner --> DB[("Relational Warehouse<br/>PostgreSQL / SQLite Star Schema")]
    end

    subgraph Analytics ["2. Analytics & Modeling Engines"]
        DB --> SQLSuite["Advanced SQL Analytics Suite<br/>(Window Funcs, CTEs, Views)"]
        DB --> RFMEngine["RFM Segmentation Engine<br/>(Quintiles, 9 Strategic Segments)"]
        DB --> CohortEngine["Cohort Retention & LTV Engine<br/>(Triangular Matrices, Churn)"]
        DB --> KPIEngine["Executive KPI Engine<br/>(Unit Economics, MoM, Margins)"]
    end

    subgraph BI ["3. Business Intelligence & Dashboards"]
        SQLSuite --> PowerBI["Power BI Star Schema Model<br/>(DAX Measures Library)"]
        RFMEngine --> PowerBI
        CohortEngine --> PowerBI
        KPIEngine --> PowerBI
        PowerBI --> Dashboards["Interactive Dashboards<br/>• Executive KPI Overview<br/>• RFM Customer Targeting<br/>• Cohort Retention Heatmap<br/>• Category Profitability Matrix"]
    end

    subgraph Decisioning ["4. Strategic Decisioning"]
        Dashboards --> Strategy["Targeted Marketing Campaigns<br/>• VIP Loyalty Retention<br/>• Churn Win-Back Flows<br/>• Cross-Sell Margin Optimization"]
    end
```

---

## 📊 Interactive Dashboard Previews

### 1. Executive KPI & Revenue Trajectory Overview
*Tracks 24-month top-line revenue velocity, gross profit realization, monthly MoM growth rates, category revenue volume, acquisition channel performance, and Pareto spend deciles.*

![Executive KPI Overview](dashboards/visuals/01_executive_kpi_overview.png)

---

### 2. Customer RFM Segmentation & Targeting Matrix
*Segments 4,394 transacting accounts into 9 actionable behavioral tiers using Recency, Frequency, and Monetary scores, mapping specific campaign channels, actions, and incentives to each segment.*

![RFM Segmentation Dashboard](dashboards/visuals/02_rfm_segmentation_dashboard.png)

---

### 3. Monthly Acquisition Cohort Retention & Lifetime Value (LTV)
*Triangular cohort retention matrix tracking customer survival across 12+ operating months alongside empirical customer retention decay curves and cumulative LTV compounding.*

![Cohort Retention Heatmap](dashboards/visuals/03_cohort_retention_heatmap.png)

---

### 4. Product Category Profitability & Margin Architecture
*Identifies margin asymmetry between high-volume hardware categories (Electronics at 19% margin) and high-margin profit drivers (Beauty at 58% and Apparel at 52% margin).*

![Product Profitability Matrix](dashboards/visuals/04_product_profitability_matrix.png)

---

## 🔍 Key Analytical Findings & Business Insights

### 1. The Pareto Principle in Customer Spend (80/20 Rule)
- **Extreme Top-Tier Concentration:** The top 10% of customers (Decile 1) generate **44.07% of company revenue (\$4.89M)** with an average spend of \$11,125.
- **Top 20% Contribution:** Deciles 1 and 2 collectively deliver **61.94% of total net revenue**, while the top 40% account for **82.51%**.
- **Strategic Impact:** Retaining high-tier accounts is 4.2x more impactful to total revenue than acquiring low-tier trial shoppers.

### 2. RFM Segmentation & High-Value Churn Defense
- **The "Champions" Engine:** 993 customers (22.60% of base) generate **59.60% (\$6.62M)** of total revenue, ordering an average of 16.07 times with \$6,668 average spend.
- **Revenue at Immediate Risk:** 
  - **At-Risk Value Customers:** 395 accounts with **\$833,332.85 in past spend** (average 5.24 orders) have lapsed to an average recency of 95 days.
  - **Can't Lose Them:** 39 high-tier accounts representing **\$148,002.86** (average spend \$3,795) have not transacted in 217+ days.
- **Actionable Win-Back:** Automated multi-touch win-back email workflows with limited-time 15% incentives are projected to recover **\$165,000 to \$240,000** in gross revenue.

### 3. Product Profitability & Merchandising Optimization
- **Electronics Asymmetry:** Represents **43.63% of net revenue (\$4.85M)** but yields a low **19.00% gross margin** (\$920.9K profit).
- **High-Margin Engines:** **Apparel & Fashion (51.81% margin)** and **Beauty & Personal Care (58.26% margin)** produce **\$1.01M in gross profit** on only \$1.86M in combined sales.
- **Cross-Selling Recommendation:** Embedding dynamic checkout recommendations for high-margin care and accessories into electronics purchase flows is projected to expand blended gross margin from 31.8% to 33.5% (+170 bps).

### 4. Cohort Retention Dynamics
- **Trial to Habituation Drop:** Average retention drops from Month 0 (100%) to Month 1 (30.7%) as one-time buyers churn out.
- **Remarkable Steady-State Plateau:** From Month 2 through Month 12, customer retention stabilizes between **30.2% and 33.3%**.
- **LTV Expansion:** Average spend per customer expands from **\$405 in Month 0** to **\$810 by Month 3**, **\$1,420 by Month 6**, and exceeds **\$2,500 by Month 12**.

---

## 🛠️ Tech Stack & Implementation Details

| Layer | Technologies Used | Key Responsibilities |
| :--- | :--- | :--- |
| **Data Warehouse** | PostgreSQL 15+, SQLite | Star Schema (Dimensions: `dim_customers`, `dim_products`, Facts: `fact_orders`, `fact_order_items`), ANSI SQL Views |
| **ETL & Data Pipeline**| Python 3.10+, Pandas, NumPy | Data cleaning, type parsing, unit economics derivation, anomaly filtering |
| **Analytics Engines** | Python, Scipy, SQLite3 | RFM quintile engine, monthly acquisition cohort matrix, KPI engine |
| **Exploration** | Jupyter Notebooks (`.ipynb`) | Structured analytical notebooks for EDA, SQL, RFM, and Cohorts |
| **Business Intelligence**| Power BI Desktop, DAX | Dimensional modeling, 25+ DAX measures, time-intelligence, RFM classification |
| **Visualization** | Matplotlib, Seaborn | 300 DPI publication-grade executive dashboard visual exports |

---

## 📁 Repository Directory Structure

```text
E-commerce/
├── README.md                               # Project documentation and executive showcase
├── requirements.txt                        # Python package dependencies
├── .gitignore                              # Git exclusion rules
│
├── data/
│   ├── raw/                                # Raw relational CSV datasets
│   │   ├── customers.csv                   # Customer profiles (5,000 records)
│   │   ├── products.csv                    # Product catalog (240 SKUs across 6 categories)
│   │   ├── orders.csv                      # Order headers (28,000 transactions)
│   │   ├── order_items.csv                 # Line-item details (49,192 records)
│   │   └── ecom_analytics_raw.csv          # Denormalized raw analytical dataset
│   │
│   └── processed/                          # Processed analytics-ready datasets
│       ├── cleaned_transactions.csv        # Cleaned analytical transactions
│       ├── rfm_customer_segments.csv       # Segmented customer profiles with campaign actions
│       ├── rfm_segment_summary.csv         # Segment revenue and customer share summary
│       ├── cohort_retention_counts.csv     # Monthly cohort customer counts (M0-M23)
│       ├── cohort_retention_rate.csv       # Triangular retention rate matrix (%)
│       ├── cohort_cumulative_ltv.csv       # Cumulative LTV trajectory by cohort ($)
│       ├── executive_kpi_summary.json      # Structured JSON KPI export
│       └── sql_results/                    # Automated SQL query execution outputs
│
├── database/
│   ├── ecommerce.db                        # SQLite analytical warehouse (instant zero-setup DB)
│   ├── schema_postgresql.sql               # Production PostgreSQL DDL Star Schema & Views
│   ├── kpi_analysis.sql                    # Production SQL queries (Window funcs, CTEs, RFM)
│   ├── db_setup.py                         # Automated database creation & ETL loader
│   └── run_sql_analytics.py                # Automated SQL execution runner
│
├── src/
│   ├── generate_dataset.py                 # Multi-table e-commerce data synthesizer
│   ├── data_cleaning.py                    # Data validation & financial metric derivation
│   ├── rfm_analysis.py                     # Recency, Frequency, Monetary scoring engine
│   ├── cohort_analysis.py                  # Cohort retention matrix & LTV engine
│   ├── kpi_metrics.py                      # Executive KPI computation engine
│   ├── run_pipeline.py                     # Master end-to-end pipeline runner
│   ├── render_dashboard_visuals.py         # Power BI-style dashboard render script
│   └── generate_notebooks.py               # Jupyter notebook generation script
│
├── notebooks/
│   ├── 01_data_cleaning_and_eda.ipynb      # Exploratory Data Analysis & cleaning
│   ├── 02_sql_analytics_and_profitability.ipynb # SQL window functions & category margins
│   ├── 03_rfm_customer_segmentation.ipynb  # RFM distribution & campaign strategy
│   └── 04_cohort_retention_and_ltv.ipynb   # Cohort retention heatmaps & LTV curves
│
├── dashboards/
│   ├── PowerBI_Data_Model_Architecture.md  # Star schema specification & relationship model
│   ├── dax_measures/
│   │   └── PowerBI_DAX_Formulas.md         # 25+ production DAX formulas & time-intelligence
│   └── visuals/                            # High-resolution dashboard renders (300 DPI)
│       ├── 01_executive_kpi_overview.png
│       ├── 02_rfm_segmentation_dashboard.png
│       ├── 03_cohort_retention_heatmap.png
│       └── 04_product_profitability_matrix.png
│
├── reports/
│   ├── Executive_Business_Intelligence_Report.md # Formal 10-page executive summary & findings
│   └── Data_Dictionary.md                  # Column definitions, business rules & types
│
└── skills/
    └── ecommerce-bi-analytics/             # Portable AI Agent Skill (SKILL.md standard)
        ├── SKILL.md                        # Agent instructions & frontmatter metadata
        ├── scripts/analyze_ecommerce.py    # Generalized CLI (Shopify, WooCommerce, Stripe, CSV, SQLite)
        └── references/                     # Schema mapping guide & SQL/DAX pack
```

---

## 🚀 Quickstart & How to Run

### 1. Clone the Repository
```bash
git clone https://github.com/Muhammed-Shammas/E-Commerce-Business-Intelligence-Analytics.git
cd E-Commerce-Business-Intelligence-Analytics
```

### 2. Set Up Virtual Environment & Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the End-to-End Analytics Pipeline
Execute data cleaning, RFM segmentation, cohort analysis, and KPI computation with a single command:
```bash
python src/run_pipeline.py
```

### 4. Run the SQL Analytics Suite
Execute the analytical SQL suite against the local warehouse:
```bash
python database/run_sql_analytics.py
```

### 5. Re-render Dashboard Visualizations
Regenerate high-resolution visual charts:
```bash
python src/render_dashboard_visuals.py
```

### 6. Launch Interactive Jupyter Notebooks
```bash
jupyter notebook notebooks/
```

### 7. Run as a Portable AI Agent Skill (`SKILL.md`)
Analyze any external Shopify, WooCommerce, Stripe, or custom order export directly via the generalized CLI in `skills/ecommerce-bi-analytics/`:
```bash
python skills/ecommerce-bi-analytics/scripts/analyze_ecommerce.py --input path/to/orders.csv --output-dir ./bi_output
```

---

## 💼 Targeted Campaign Decisioning Playbook

| Customer Segment | Size | Total Spend | Recommended Marketing Campaign | Execution Channel |
| :--- | :--- | :--- | :--- | :--- |
| **Champions** | 993 | \$6.62M | Exclusive VIP program, concierge support, early access to new lines | VIP SMS, Concierge Email |
| **Loyal Customers** | 799 | \$1.98M | Tiered loyalty point multipliers, category cross-sell bundles | In-App Banners, Triggered Email |
| **At-Risk Value Customers**| 395 | \$833K | Multi-touch churn win-back series with dynamic 15% discount code | Automated Email, SMS Alert |
| **Can't Lose Them** | 39 | \$148K | High-touch personal outreach with \$50 instant wallet credit | Executive Phone / Direct Mail |
| **Potential Loyalists** | 307 | \$212K | 14-day post-delivery 10% coupon to trigger critical 2nd purchase | Automated Onboarding Flow |
| **Hibernating** | 485 | \$323K | Reactivation catalog showcase + Free Shipping promotion | Dynamic Meta/Google Retargeting |

---

## 👤 Author & Contact

**Muhammed Shammas**   
- **Email:** [shammasca313grabs@gmail.com](mailto:shammasca313grabs@gmail.com)  
- **LinkedIn:** [linkedin.com/in/muhammed-shammas](https://linkedin.com)  
- **GitHub:** [github.com/Muhammed-Shammas](https://github.com)

---

*Developed as part of the E-Commerce Business Intelligence & Customer Analytics Portfolio (Nov 2025 – Dec 2025).*
