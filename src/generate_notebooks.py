"""
Jupyter Notebooks Generator
Generates clean, fully executable .ipynb notebooks for EDA, SQL Analytics, RFM Segmentation,
and Cohort Retention with explanatory markdown, equations, and code cells.
"""

import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_DIR = os.path.join(PROJECT_ROOT, "notebooks")
os.makedirs(NB_DIR, exist_ok=True)

def create_notebook(cells, filename):
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.11.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }
    path = os.path.join(NB_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"Created notebook: {path}")

def build_all_notebooks():
    # ---------------------------------------------------------
    # Notebook 1: Data Cleaning & Exploratory Data Analysis (EDA)
    # ---------------------------------------------------------
    cells_nb1 = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# E-Commerce Business Intelligence: Data Cleaning & Exploratory Data Analysis (EDA)\n",
                "**Author:** Muhammed Shammas | E-Commerce Business Intelligence & Customer Analytics  \n",
                "**Period:** Nov 2025 – Dec 2025  \n",
                "**Scope:** Transaction auditing, unit economics validation, seasonality discovery, and anomaly detection across 28,000+ orders."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import os\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "import seaborn as sns\n",
                "\n",
                "# Aesthetics\n",
                "plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')\n",
                "pd.set_option('display.max_columns', 25)\n",
                "pd.set_option('display.float_format', lambda x: '%.2f' % x)\n",
                "print('Environment initialized successfully!')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Load Raw Datasets\n",
                "We inspect `orders.csv`, `order_items.csv`, `customers.csv`, and `products.csv`."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "df_orders = pd.read_csv('../data/raw/orders.csv')\n",
                "df_items = pd.read_csv('../data/raw/order_items.csv')\n",
                "df_cust = pd.read_csv('../data/raw/customers.csv')\n",
                "df_prod = pd.read_csv('../data/raw/products.csv')\n",
                "\n",
                "print(f'Orders shape: {df_orders.shape}')\n",
                "print(f'Items shape:  {df_items.shape}')\n",
                "print(f'Cust shape:   {df_cust.shape}')\n",
                "print(f'Prod shape:   {df_prod.shape}')\n",
                "df_orders.head()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Data Cleaning & Integrity Auditing\n",
                "- Missing value identification\n",
                "- Datetime formatting and conversion\n",
                "- Filtering cancelled/returned orders for realized revenue"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "df_clean = pd.read_csv('../data/processed/cleaned_transactions.csv')\n",
                "df_clean['order_date'] = pd.to_datetime(df_clean['order_date'])\n",
                "print(f'Total cleaned transactional line items: {len(df_clean):,}')\n",
                "df_clean.info()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 3. Order Status & Cancellation Distribution"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "status_counts = df_orders['order_status'].value_counts()\n",
                "print(status_counts)\n",
                "\n",
                "plt.figure(figsize=(8, 4))\n",
                "sns.barplot(x=status_counts.index, y=status_counts.values, palette='Blues_r')\n",
                "plt.title('Order Fulfillment Status Distribution', fontsize=12, weight='bold')\n",
                "plt.ylabel('Order Count')\n",
                "plt.xticks(rotation=20)\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 4. Sales Seasonality & Day-of-Week Patterns"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "daily_orders = df_clean.groupby('order_day_name')['net_revenue'].sum().reindex(\n",
                "    ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']\n",
                ")\n",
                "\n",
                "plt.figure(figsize=(9, 4))\n",
                "daily_orders.plot(kind='bar', color='#3B82F6', edgecolor='#1D4ED8')\n",
                "plt.title('Total Realized Net Revenue by Day of Week', fontsize=12, weight='bold')\n",
                "plt.ylabel('Net Revenue ($)')\n",
                "plt.xlabel('Day of Week')\n",
                "plt.xticks(rotation=0)\n",
                "plt.show()"
            ]
        }
    ]
    create_notebook(cells_nb1, "01_data_cleaning_and_eda.ipynb")

    # ---------------------------------------------------------
    # Notebook 2: SQL Analytics & Profitability Deep Dive
    # ---------------------------------------------------------
    cells_nb2 = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# E-Commerce Business Intelligence: SQL Analytics & Profitability Deep Dive\n",
                "**Author:** Muhammed Shammas | E-Commerce Business Intelligence & Customer Analytics  \n",
                "**Scope:** Relational database querying, Window functions (LAG, LEAD, NTILE), Cohort CTEs, and Unit Economics."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import sqlite3\n",
                "import pandas as pd\n",
                "import matplotlib.pyplot as plt\n",
                "\n",
                "conn = sqlite3.connect('../database/ecommerce.db')\n",
                "print('Connected to SQLite analytical warehouse successfully!')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Executive KPIs via SQL"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "q_kpi = '''\n",
                "SELECT \n",
                "    COUNT(DISTINCT order_id) AS total_orders,\n",
                "    COUNT(DISTINCT customer_id) AS total_customers,\n",
                "    ROUND(SUM(order_net_revenue), 2) AS net_revenue,\n",
                "    ROUND(SUM(order_gross_profit), 2) AS gross_profit,\n",
                "    ROUND((SUM(order_gross_profit) / SUM(order_net_revenue)) * 100, 2) AS gross_margin_pct,\n",
                "    ROUND(AVG(order_net_revenue), 2) AS aov\n",
                "FROM fact_orders\n",
                "WHERE order_status NOT IN ('Cancelled');\n",
                "'''\n",
                "pd.read_sql_query(q_kpi, conn)"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Month-over-Month (MoM) Growth Analysis with LAG() Window Function"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "q_mom = '''\n",
                "WITH monthly AS (\n",
                "    SELECT \n",
                "        STRFTIME('%Y-%m', order_date) AS month,\n",
                "        ROUND(SUM(order_net_revenue), 2) AS revenue,\n",
                "        ROUND(SUM(order_gross_profit), 2) AS profit\n",
                "    FROM fact_orders\n",
                "    WHERE order_status NOT IN ('Cancelled')\n",
                "    GROUP BY 1\n",
                ")\n",
                "SELECT \n",
                "    month,\n",
                "    revenue,\n",
                "    LAG(revenue, 1) OVER (ORDER BY month) AS prev_month_revenue,\n",
                "    ROUND(((revenue - LAG(revenue, 1) OVER (ORDER BY month)) / LAG(revenue, 1) OVER (ORDER BY month)) * 100, 2) AS mom_growth_pct,\n",
                "    profit,\n",
                "    ROUND((profit / revenue) * 100, 2) AS margin_pct\n",
                "FROM monthly\n",
                "ORDER BY month;\n",
                "'''\n",
                "df_mom = pd.read_sql_query(q_mom, conn)\n",
                "df_mom.tail(12)"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 3. Category Profitability Breakdown"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "q_cat = '''\n",
                "SELECT \n",
                "    category,\n",
                "    SUM(quantity) AS units_sold,\n",
                "    ROUND(SUM(net_revenue), 2) AS net_revenue,\n",
                "    ROUND(SUM(gross_profit), 2) AS gross_profit,\n",
                "    ROUND((SUM(gross_profit) / SUM(net_revenue)) * 100, 2) AS gross_margin_pct\n",
                "FROM fact_order_items\n",
                "GROUP BY category\n",
                "ORDER BY gross_profit DESC;\n",
                "'''\n",
                "df_cat = pd.read_sql_query(q_cat, conn)\n",
                "df_cat"
            ]
        }
    ]
    create_notebook(cells_nb2, "02_sql_analytics_and_profitability.ipynb")

    # ---------------------------------------------------------
    # Notebook 3: RFM Customer Segmentation & Targeting
    # ---------------------------------------------------------
    cells_nb3 = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# E-Commerce Business Intelligence: RFM Customer Segmentation & Campaign Decisioning\n",
                "**Author:** Muhammed Shammas | E-Commerce Business Intelligence & Customer Analytics  \n",
                "**Scope:** Recency, Frequency, Monetary quintiles, behavioral profiling, and targeted marketing strategy mapping."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "import seaborn as sns\n",
                "\n",
                "df_rfm = pd.read_csv('../data/processed/rfm_customer_segments.csv')\n",
                "df_summary = pd.read_csv('../data/processed/rfm_segment_summary.csv')\n",
                "print(f'Loaded {len(df_rfm):,} segmented customers.')\n",
                "df_summary"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Segment Revenue vs Customer Volume Share"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "plt.figure(figsize=(10, 5))\n",
                "sns.barplot(x='revenue_share_pct', y='customer_segment', data=df_summary, palette='Blues_r')\n",
                "plt.title('Revenue Contribution (%) by RFM Customer Segment', fontsize=12, weight='bold')\n",
                "plt.xlabel('Revenue Share (%)')\n",
                "plt.ylabel('Customer Segment')\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Champions vs. At-Risk Customers Strategy Matrix\n",
                "We evaluate the strategic trade-offs between defending high-value churners and driving referral volume in Champions."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "key_segments = df_summary[df_summary['customer_segment'].isin(['Champions', 'Loyal Customers', 'At-Risk Value Customers', \"Can't Lose Them\"])]\n",
                "key_segments[['customer_segment', 'total_customers', 'avg_recency_days', 'avg_frequency', 'avg_spend', 'total_revenue', 'revenue_share_pct']]"
            ]
        }
    ]
    create_notebook(cells_nb3, "03_rfm_customer_segmentation.ipynb")

    # ---------------------------------------------------------
    # Notebook 4: Cohort Retention & Lifetime Value (LTV)
    # ---------------------------------------------------------
    cells_nb4 = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# E-Commerce Business Intelligence: Cohort Retention & Customer Lifetime Value (LTV)\n",
                "**Author:** Muhammed Shammas | E-Commerce Business Intelligence & Customer Analytics  \n",
                "**Scope:** Monthly acquisition cohort matrices, churn rates, and cumulative LTV expansion."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "import seaborn as sns\n",
                "\n",
                "df_rates = pd.read_csv('../data/processed/cohort_retention_rate.csv', index_col=0)\n",
                "df_ltv = pd.read_csv('../data/processed/cohort_cumulative_ltv.csv', index_col=0)\n",
                "print(f'Cohort retention matrix loaded: {df_rates.shape}')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Triangular Retention Heatmap (Months 0 to 12)"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "plt.figure(figsize=(14, 8))\n",
                "sns.heatmap(\n",
                "    df_rates.iloc[:16, :13],\n",
                "    annot=True,\n",
                "    fmt='.1f',\n",
                "    cmap='Blues',\n",
                "    vmin=10,\n",
                "    vmax=100\n",
                ")\n",
                "plt.title('Monthly Acquisition Cohort Retention Heatmap (%)', fontsize=13, weight='bold')\n",
                "plt.xlabel('Months Since First Order')\n",
                "plt.ylabel('Cohort Month')\n",
                "plt.show()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Average Retention Decay Curve Across All Cohorts"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "avg_retention = df_rates.mean(axis=0).head(13)\n",
                "plt.figure(figsize=(9, 4))\n",
                "avg_retention.plot(marker='o', color='#2563EB', linewidth=2.5)\n",
                "plt.title('Average Customer Retention Rate Decay Curve (Months 0-12)', fontsize=12, weight='bold')\n",
                "plt.ylabel('Retention Rate (%)')\n",
                "plt.xlabel('Months Since Acquisition')\n",
                "plt.grid(True, linestyle='--')\n",
                "plt.show()"
            ]
        }
    ]
    create_notebook(cells_nb4, "04_cohort_retention_and_ltv.ipynb")

if __name__ == "__main__":
    build_all_notebooks()
