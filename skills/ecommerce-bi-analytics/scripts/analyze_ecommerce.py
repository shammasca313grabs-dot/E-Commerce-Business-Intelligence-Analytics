"""
Generalized E-Commerce Business Intelligence & Customer Analytics CLI.

Auto-detects common schemas (Shopify, WooCommerce, Stripe, generic BI CSV/Excel/SQLite)
or accepts explicit column flags, then generates KPIs, Pareto deciles, RFM segments,
win-back target lists, cohort retention matrices, 300 DPI dashboards, and reports.
"""

import argparse
import json
import os
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


COLUMN_ALIASES: Dict[str, List[str]] = {
    "order_id": ["order_id", "order_number", "name", "id", "invoice_no", "invoiceno", "transaction_id"],
    "customer_id": [
        "customer_id", "cust_id", "customerid", "email", "customer_email",
        "billing_email", "client_id", "user_id",
    ],
    "order_date": [
        "order_date", "created_at", "created_date", "created date (utc)",
        "date", "invoicedate", "purchase_date", "timestamp",
    ],
    "amount": [
        "net_revenue", "order_net_revenue", "total_price", "total", "subtotal",
        "order_total", "revenue", "sales", "amount", "gross_revenue", "lineitem_price",
    ],
    "quantity": ["quantity", "qty", "lineitem_quantity", "units", "total_items"],
    "cost": ["cogs", "order_cogs", "unit_cost", "cost", "cost_of_goods"],
    "category": ["category", "product_type", "product_category", "department", "lineitem_name"],
    "channel": ["acquisition_channel", "channel", "source", "utm_source", "referrer"],
    "status": ["order_status", "financial_status", "status", "fulfillment_status"],
}

STRATEGY_MAP: Dict[str, Dict[str, str]] = {
    "Champions": {
        "action": "Reward loyalty, invite to VIP tier, exclusive early access",
        "channel": "VIP Concierge, SMS, Priority Email",
        "incentive": "Early access / VIP perks (avoid margin-eroding discounts)",
    },
    "Loyal Customers": {
        "action": "Cross-sell high-margin lines, encourage referrals & reviews",
        "channel": "Personalized Email, In-App Banners",
        "incentive": "Loyalty point multipliers, bundle upgrades",
    },
    "Potential Loyalists": {
        "action": "Convert 1st/2nd purchase into habit within 14 days",
        "channel": "Onboarding Drip Email, Retargeting Ads",
        "incentive": "10% off next order within 14 days",
    },
    "Promising High-Spenders": {
        "action": "Showcase premium collections and white-glove support",
        "channel": "High-Touch Email, Direct Outreach",
        "incentive": "Complimentary gift on premium basket",
    },
    "At-Risk Value Customers": {
        "action": "Launch automated multi-touch win-back & feedback survey",
        "channel": "Win-Back Email Flow, SMS Alert",
        "incentive": "15% limited-time revival voucher",
    },
    "Can't Lose Them": {
        "action": "Immediate high-touch reactivation & personal support outreach",
        "channel": "Customer Success Outreach, Direct Mail, SMS",
        "incentive": "$50 / high-value credit on next qualifying order",
    },
    "Hibernating / Slipping": {
        "action": "Re-establish relevance with trending arrivals & seasonal picks",
        "channel": "Dynamic Catalog Retargeting, Email",
        "incentive": "Free shipping + curated sale spotlight",
    },
    "Lost / Churned": {
        "action": "Low-cost quarterly remarketing; exclude from high-CPA ads",
        "channel": "Automated Churn Flow",
        "incentive": "Deep clearance or reactivation offer",
    },
    "Needs Attention / Mid-Tier": {
        "action": "Nudge with category discovery & seasonal campaigns",
        "channel": "Newsletter, Push Notifications",
        "incentive": "Seasonal threshold promotion",
    },
}


def load_table(path: str, table_name: Optional[str] = None) -> pd.DataFrame:
    """Load CSV, TSV, Excel, or SQLite table into a DataFrame."""
    ext = Path(path).suffix.lower()
    if ext in {".csv", ".txt"}:
        return pd.read_csv(path)
    if ext == ".tsv":
        return pd.read_csv(path, sep="\t")
    if ext in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if ext in {".db", ".sqlite", ".sqlite3"}:
        conn = sqlite3.connect(path)
        try:
            if not table_name:
                tables = pd.read_sql_query(
                    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
                )["name"].tolist()
                if not tables:
                    raise ValueError(f"No tables found in SQLite database: {path}")
                table_name = tables[0]
            return pd.read_sql_query(f'SELECT * FROM "{table_name}"', conn)
        finally:
            conn.close()
    raise ValueError(f"Unsupported file format '{ext}' for {path}")


def resolve_column(df: pd.DataFrame, explicit: Optional[str], aliases: List[str], required: bool = False) -> Optional[str]:
    """Match an explicit column name or auto-detect from normalized aliases."""
    cols_lower = {c.lower().strip(): c for c in df.columns}
    cols_snake = {c.lower().strip().replace(" ", "_"): c for c in df.columns}

    if explicit:
        key = explicit.lower().strip()
        if explicit in df.columns:
            return explicit
        if key in cols_lower:
            return cols_lower[key]
        if key.replace(" ", "_") in cols_snake:
            return cols_snake[key.replace(" ", "_")]
        raise ValueError(f"Requested column '{explicit}' not found. Available: {list(df.columns)}")

    for alias in aliases:
        if alias in cols_lower:
            return cols_lower[alias]
        if alias.replace(" ", "_") in cols_snake:
            return cols_snake[alias.replace(" ", "_")]

    if required:
        raise ValueError(f"Could not auto-detect required column from aliases {aliases}. Available: {list(df.columns)}")
    return None


def assign_quintile_score(series: pd.Series, ascending: bool = True) -> pd.Series:
    """Assign 1..5 quintile scores safely even when cardinality is low or tied."""
    ranked = series.rank(method="first", ascending=ascending)
    try:
        return pd.qcut(ranked, q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    except ValueError:
        scaled = np.ceil((ranked / max(len(ranked), 1)) * 5).clip(1, 5)
        return scaled.astype(int)


def assign_rfm_segment(row: pd.Series) -> str:
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    if r >= 4 and f < 3:
        return "Potential Loyalists"
    if r >= 3 and f >= 1 and m >= 3:
        return "Promising High-Spenders"
    if r == 2 and f >= 3:
        return "At-Risk Value Customers"
    if r <= 2 and f >= 4 and m >= 4:
        return "Can't Lose Them"
    if r == 2 and f <= 2:
        return "Hibernating / Slipping"
    if r == 1 and f == 1:
        return "Lost / Churned"
    return "Needs Attention / Mid-Tier"


def prepare_dataset(args: argparse.Namespace) -> Tuple[pd.DataFrame, Dict[str, Optional[str]]]:
    """Load, optionally join line items, map schema, and clean records."""
    df = load_table(args.input, args.table)
    if args.items_input:
        df_items = load_table(args.items_input, args.items_table)
        join_col = resolve_column(df, args.order_col, COLUMN_ALIASES["order_id"], required=True)
        item_join = resolve_column(df_items, args.order_col, COLUMN_ALIASES["order_id"], required=True)
        overlap = [c for c in df_items.columns if c in df.columns and c != item_join]
        df = df_items.merge(df.drop(columns=overlap, errors="ignore"), left_on=item_join, right_on=join_col, how="inner")

    col_map = {
        "order_id": resolve_column(df, args.order_col, COLUMN_ALIASES["order_id"], required=True),
        "customer_id": resolve_column(df, args.customer_col, COLUMN_ALIASES["customer_id"], required=True),
        "order_date": resolve_column(df, args.date_col, COLUMN_ALIASES["order_date"], required=True),
        "amount": resolve_column(df, args.amount_col, COLUMN_ALIASES["amount"], required=True),
        "quantity": resolve_column(df, args.qty_col, COLUMN_ALIASES["quantity"], required=False),
        "cost": resolve_column(df, args.cost_col, COLUMN_ALIASES["cost"], required=False),
        "category": resolve_column(df, args.category_col, COLUMN_ALIASES["category"], required=False),
        "channel": resolve_column(df, args.channel_col, COLUMN_ALIASES["channel"], required=False),
        "status": resolve_column(df, args.status_col, COLUMN_ALIASES["status"], required=False),
    }

    work = pd.DataFrame({
        "order_id": df[col_map["order_id"]].astype(str),
        "customer_id": df[col_map["customer_id"]].astype(str).str.strip(),
        "order_date": pd.to_datetime(df[col_map["order_date"]], errors="coerce"),
        "net_revenue": pd.to_numeric(df[col_map["amount"]], errors="coerce"),
    })
    work["quantity"] = pd.to_numeric(df[col_map["quantity"]], errors="coerce").fillna(1) if col_map["quantity"] else 1
    if col_map["cost"]:
        raw_cost = pd.to_numeric(df[col_map["cost"]], errors="coerce").fillna(0.0)
        # Treat unit_cost explicitly when column is named unit_cost; otherwise treat as line COGS
        if "unit" in col_map["cost"].lower():
            work["cogs"] = raw_cost * work["quantity"]
        else:
            work["cogs"] = raw_cost
    else:
        work["cogs"] = np.nan

    work["category"] = df[col_map["category"]].astype(str) if col_map["category"] else None
    work["channel"] = df[col_map["channel"]].astype(str) if col_map["channel"] else None
    work["status"] = df[col_map["status"]].astype(str) if col_map["status"] else "completed"

    # Drop invalid dates, missing customer IDs, or non-positive amounts
    work = work.dropna(subset=["order_date", "net_revenue"])
    work = work[(work["customer_id"] != "") & (work["customer_id"].str.lower() != "nan")]

    excluded = {s.strip().lower() for s in args.exclude_statuses.split(",") if s.strip()}
    total_raw_orders = work["order_id"].nunique()
    work["is_excluded"] = work["status"].str.lower().str.strip().isin(excluded)
    valid = work[~work["is_excluded"]].copy()
    valid = valid[valid["net_revenue"] >= 0]

    if valid.empty:
        raise ValueError("No valid rows remained after cleaning and status filtering.")

    has_cost = col_map["cost"] is not None and valid["cogs"].notna().any()
    if has_cost:
        valid["gross_profit"] = valid["net_revenue"] - valid["cogs"]
    else:
        valid["gross_profit"] = np.nan

    col_map["_total_raw_orders"] = str(total_raw_orders)
    col_map["_has_cost"] = str(has_cost)
    return valid, col_map


def compute_kpis_and_trends(valid: pd.DataFrame, col_map: Dict[str, Optional[str]]) -> Tuple[Dict, pd.DataFrame, pd.DataFrame]:
    has_cost = col_map["_has_cost"] == "True"
    total_revenue = float(valid["net_revenue"].sum())
    total_orders = int(valid["order_id"].nunique())
    total_customers = int(valid["customer_id"].nunique())
    total_units = int(valid["quantity"].sum())

    cust_orders = valid.groupby("customer_id")["order_id"].nunique()
    repeat_buyers = int((cust_orders > 1).sum())
    repeat_rate = round((repeat_buyers / max(total_customers, 1)) * 100, 2)

    total_cogs = float(valid["cogs"].sum()) if has_cost else None
    total_profit = float(valid["gross_profit"].sum()) if has_cost else None
    margin_pct = round((total_profit / total_revenue) * 100, 2) if has_cost and total_revenue > 0 else None

    kpis = {
        "total_net_revenue": round(total_revenue, 2),
        "total_cogs": round(total_cogs, 2) if total_cogs is not None else None,
        "total_gross_profit": round(total_profit, 2) if total_profit is not None else None,
        "gross_margin_pct": margin_pct,
        "completed_orders": total_orders,
        "total_units_sold": total_units,
        "average_order_value": round(total_revenue / max(total_orders, 1), 2),
        "units_per_transaction": round(total_units / max(total_orders, 1), 2),
        "active_customers": total_customers,
        "repeat_customers": repeat_buyers,
        "repeat_purchase_rate_pct": repeat_rate,
        "historical_clv": round(total_revenue / max(total_customers, 1), 2),
        "avg_orders_per_customer": round(float(cust_orders.mean()), 2),
        "date_range_start": valid["order_date"].min().strftime("%Y-%m-%d"),
        "date_range_end": valid["order_date"].max().strftime("%Y-%m-%d"),
    }

    # Monthly trends
    valid["order_month"] = valid["order_date"].dt.to_period("M").astype(str)
    agg_dict = {"order_id": "nunique", "customer_id": "nunique", "net_revenue": "sum"}
    if has_cost:
        agg_dict["gross_profit"] = "sum"
    monthly = valid.groupby("order_month").agg(agg_dict).reset_index().sort_values("order_month")
    monthly.rename(columns={"order_id": "orders", "customer_id": "active_customers"}, inplace=True)
    monthly["mom_growth_pct"] = (monthly["net_revenue"].pct_change() * 100).round(2)
    if has_cost:
        monthly["margin_pct"] = np.where(monthly["net_revenue"] > 0, (monthly["gross_profit"] / monthly["net_revenue"] * 100).round(2), 0.0)

    # Pareto deciles
    cust_spend = valid.groupby("customer_id")["net_revenue"].sum().sort_values(ascending=False).reset_index()
    n_deciles = min(10, len(cust_spend))
    cust_spend["decile"] = pd.qcut(cust_spend["net_revenue"].rank(method="first", ascending=False), q=n_deciles, labels=range(1, n_deciles + 1)).astype(int)
    pareto = cust_spend.groupby("decile").agg(customers=("customer_id", "count"), revenue=("net_revenue", "sum")).reset_index()
    pareto["revenue_share_pct"] = (pareto["revenue"] / total_revenue * 100).round(2)
    pareto["cumulative_revenue_pct"] = pareto["revenue_share_pct"].cumsum().round(2)
    pareto["revenue"] = pareto["revenue"].round(2)

    return kpis, monthly, pareto


def compute_rfm(valid: pd.DataFrame, has_cost: bool) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ref_date = valid["order_date"].max() + pd.Timedelta(days=1)
    agg = {
        "order_date": lambda s: (ref_date - s.max()).days,
        "order_id": "nunique",
        "net_revenue": "sum",
    }
    if has_cost:
        agg["gross_profit"] = "sum"

    rfm = valid.groupby("customer_id").agg(agg).reset_index()
    rfm.rename(columns={"order_date": "recency_days", "order_id": "frequency", "net_revenue": "monetary_value"}, inplace=True)
    rfm["monetary_value"] = rfm["monetary_value"].round(2)

    rfm["r_score"] = assign_quintile_score(rfm["recency_days"], ascending=False)
    rfm["f_score"] = assign_quintile_score(rfm["frequency"], ascending=True)
    rfm["m_score"] = assign_quintile_score(rfm["monetary_value"], ascending=True)
    rfm["rfm_code"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
    rfm["customer_segment"] = rfm.apply(assign_rfm_segment, axis=1)

    rfm["recommended_action"] = rfm["customer_segment"].map(lambda s: STRATEGY_MAP[s]["action"])
    rfm["campaign_channel"] = rfm["customer_segment"].map(lambda s: STRATEGY_MAP[s]["channel"])
    rfm["incentive_type"] = rfm["customer_segment"].map(lambda s: STRATEGY_MAP[s]["incentive"])

    summary = rfm.groupby("customer_segment").agg(
        total_customers=("customer_id", "count"),
        avg_recency_days=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_spend=("monetary_value", "mean"),
        total_revenue=("monetary_value", "sum"),
    ).reset_index()

    total_rev = summary["total_revenue"].sum()
    total_cust = summary["total_customers"].sum()
    summary["customer_share_pct"] = (summary["total_customers"] / max(total_cust, 1) * 100).round(2)
    summary["revenue_share_pct"] = (summary["total_revenue"] / max(total_rev, 1) * 100).round(2)
    summary["avg_recency_days"] = summary["avg_recency_days"].round(1)
    summary["avg_frequency"] = summary["avg_frequency"].round(2)
    summary["avg_spend"] = summary["avg_spend"].round(2)
    summary["total_revenue"] = summary["total_revenue"].round(2)
    summary.sort_values("total_revenue", ascending=False, inplace=True)

    winback = rfm[rfm["customer_segment"].isin(["At-Risk Value Customers", "Can't Lose Them"])].sort_values(
        "monetary_value", ascending=False
    )
    return rfm, summary, winback


def compute_cohorts(valid: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    first_order = valid.groupby("customer_id")["order_date"].min().dt.to_period("M").rename("cohort_month")
    df = valid.merge(first_order, on="customer_id", how="left")
    df["order_period"] = df["order_date"].dt.to_period("M")
    df["cohort_index"] = (
        (df["order_period"].dt.year - df["cohort_month"].dt.year) * 12
        + (df["order_period"].dt.month - df["cohort_month"].dt.month)
    )

    counts = df.groupby(["cohort_month", "cohort_index"])["customer_id"].nunique().reset_index()
    pivot_counts = counts.pivot(index="cohort_month", columns="cohort_index", values="customer_id")
    cohort_sizes = pivot_counts.iloc[:, 0]
    retention_rate = (pivot_counts.divide(cohort_sizes, axis=0) * 100.0).round(2)

    rev = df.groupby(["cohort_month", "cohort_index"])["net_revenue"].sum().reset_index()
    pivot_rev = rev.pivot(index="cohort_month", columns="cohort_index", values="net_revenue").fillna(0.0)
    cumulative_ltv = pivot_rev.cumsum(axis=1).divide(cohort_sizes, axis=0).round(2)

    retention_rate.index = retention_rate.index.astype(str)
    cumulative_ltv.index = cumulative_ltv.index.astype(str)
    return retention_rate, cumulative_ltv


def compute_category_profitability(valid: pd.DataFrame, has_cost: bool) -> Optional[pd.DataFrame]:
    if valid["category"].isna().all():
        return None
    agg = {"order_id": "nunique", "quantity": "sum", "net_revenue": "sum"}
    if has_cost:
        agg["cogs"] = "sum"
        agg["gross_profit"] = "sum"
    cat = valid.groupby("category").agg(agg).reset_index()
    cat.rename(columns={"order_id": "total_orders", "quantity": "units_sold"}, inplace=True)
    total_rev = cat["net_revenue"].sum()
    cat["revenue_share_pct"] = (cat["net_revenue"] / max(total_rev, 1) * 100).round(2)
    cat["net_revenue"] = cat["net_revenue"].round(2)
    if has_cost:
        cat["cogs"] = cat["cogs"].round(2)
        cat["gross_profit"] = cat["gross_profit"].round(2)
        cat["gross_margin_pct"] = np.where(cat["net_revenue"] > 0, (cat["gross_profit"] / cat["net_revenue"] * 100).round(2), 0.0)
        cat.sort_values("gross_profit", ascending=False, inplace=True)
    else:
        cat.sort_values("net_revenue", ascending=False, inplace=True)
    return cat


def render_charts(
    visuals_dir: str,
    kpis: Dict,
    monthly: pd.DataFrame,
    pareto: pd.DataFrame,
    rfm: pd.DataFrame,
    rfm_summary: pd.DataFrame,
    retention_rate: pd.DataFrame,
    cumulative_ltv: pd.DataFrame,
    cat_df: Optional[pd.DataFrame],
    has_cost: bool,
) -> None:
    os.makedirs(visuals_dir, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

    # 1. Executive KPI Overview
    fig = plt.figure(figsize=(15, 9), facecolor="#F8FAFC")
    fig.text(0.04, 0.94, "Executive KPI & Revenue Trajectory Overview", fontsize=16, weight="bold", color="#0F172A")
    fig.text(0.04, 0.91, f"Horizon: {kpis['date_range_start']} to {kpis['date_range_end']} | Orders: {kpis['completed_orders']:,} | AOV: ${kpis['average_order_value']:,.2f}", fontsize=10, color="#475569")

    ax1 = fig.add_axes([0.05, 0.50, 0.58, 0.35], facecolor="#FFFFFF")
    ax1.plot(monthly["order_month"], monthly["net_revenue"] / 1000.0, marker="o", color="#2563EB", lw=2.4, label="Net Revenue ($K)")
    if has_cost and "gross_profit" in monthly.columns:
        ax1.plot(monthly["order_month"], monthly["gross_profit"] / 1000.0, marker="s", color="#10B981", lw=2.0, label="Gross Profit ($K)")
    ax1.set_title("Monthly Revenue Trajectory", fontsize=12, weight="bold")
    ax1.set_ylabel("USD ($ Thousands)")
    step = max(1, len(monthly) // 10)
    ax1.set_xticks(range(0, len(monthly), step))
    ax1.set_xticklabels(monthly["order_month"].iloc[::step], rotation=25, ha="right", fontsize=8.5)
    ax1.legend(loc="upper left")

    ax2 = fig.add_axes([0.68, 0.50, 0.28, 0.35], facecolor="#FFFFFF")
    dec_labels = [f"D{d}" for d in pareto["decile"]]
    ax2.bar(dec_labels, pareto["revenue_share_pct"], color="#6366F1", alpha=0.75, label="Decile Share %")
    ax2.plot(dec_labels, pareto["cumulative_revenue_pct"], color="#EF4444", marker="o", lw=2, label="Cumulative %")
    ax2.axhline(80, color="#DC2626", ls=":", lw=1.3)
    ax2.set_title("Pareto Customer Spend Deciles", fontsize=12, weight="bold")
    ax2.set_ylabel("Revenue Share (%)")
    ax2.legend(fontsize=8)

    ax3 = fig.add_axes([0.05, 0.08, 0.91, 0.32], facecolor="#FFFFFF")
    ax3.axis("off")
    kpi_rows = [
        ["Net Revenue", f"${kpis['total_net_revenue']:,.2f}", "Completed Orders", f"{kpis['completed_orders']:,}"],
        ["Gross Profit", f"${kpis['total_gross_profit']:,.2f}" if has_cost else "N/A (No COGS)", "Average Order Value", f"${kpis['average_order_value']:,.2f}"],
        ["Gross Margin %", f"{kpis['gross_margin_pct']:.2f}%" if has_cost else "N/A", "Repeat Buyer Rate", f"{kpis['repeat_purchase_rate_pct']:.2f}%"],
        ["Active Customers", f"{kpis['active_customers']:,}", "Historical CLV", f"${kpis['historical_clv']:,.2f}"],
    ]
    tbl = ax3.table(cellText=kpi_rows, colLabels=["Financial Metric", "Value", "Customer / Order Metric", "Value"], loc="center", cellLoc="left")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(10)
    tbl.scale(1.0, 2.0)
    for (r, _), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#1E3A8A")
            cell.set_text_props(color="white", weight="bold")
    fig.savefig(os.path.join(visuals_dir, "01_executive_kpi_overview.png"), dpi=300)
    plt.close(fig)

    # 2. RFM Segmentation
    fig = plt.figure(figsize=(15, 9), facecolor="#F8FAFC")
    fig.text(0.04, 0.94, "RFM Customer Segmentation & Revenue Contribution", fontsize=16, weight="bold", color="#0F172A")

    ax_sc = fig.add_axes([0.05, 0.12, 0.43, 0.75], facecolor="#FFFFFF")
    for seg, sub in rfm.groupby("customer_segment"):
        ax_sc.scatter(sub["recency_days"], sub["monetary_value"].clip(lower=1), alpha=0.6, s=20, label=f"{seg} ({len(sub):,})")
    ax_sc.set_yscale("log")
    ax_sc.set_xlabel("Recency (Days Since Last Order)")
    ax_sc.set_ylabel("Total Spend ($, log scale)")
    ax_sc.set_title("Recency vs. Monetary Value")
    ax_sc.legend(fontsize=7.5, loc="upper right")

    ax_bar = fig.add_axes([0.55, 0.12, 0.41, 0.75], facecolor="#FFFFFF")
    s_sorted = rfm_summary.sort_values("revenue_share_pct", ascending=True)
    y = np.arange(len(s_sorted))
    ax_bar.barh(y + 0.18, s_sorted["revenue_share_pct"], height=0.35, color="#2563EB", label="Revenue Share %")
    ax_bar.barh(y - 0.18, s_sorted["customer_share_pct"], height=0.35, color="#94A3B8", label="Customer Share %")
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(s_sorted["customer_segment"], fontsize=9)
    ax_bar.set_xlabel("Share (%)")
    ax_bar.set_title("Segment Volume vs. Revenue Share")
    ax_bar.legend(loc="lower right")
    fig.savefig(os.path.join(visuals_dir, "02_rfm_segmentation_dashboard.png"), dpi=300)
    plt.close(fig)

    # 3. Cohort Retention Heatmap
    fig = plt.figure(figsize=(15, 8.5), facecolor="#F8FAFC")
    fig.text(0.04, 0.94, "Monthly Acquisition Cohort Retention & Cumulative LTV", fontsize=16, weight="bold", color="#0F172A")

    ax_h = fig.add_axes([0.06, 0.10, 0.56, 0.78], facecolor="#FFFFFF")
    sub_ret = retention_rate.iloc[:16, :13]
    sns.heatmap(sub_ret, annot=True, fmt=".1f", cmap="Blues", ax=ax_h, linewidths=0.4, vmin=0, vmax=100)
    ax_h.set_title("Cohort Retention Matrix (%)")
    ax_h.set_xlabel("Months After First Purchase")
    ax_h.set_ylabel("Cohort Month")

    ax_c1 = fig.add_axes([0.68, 0.52, 0.28, 0.36], facecolor="#FFFFFF")
    avg_ret = retention_rate.mean(axis=0).head(13)
    ax_c1.plot(range(len(avg_ret)), avg_ret.values, marker="o", color="#2563EB", lw=2.3)
    ax_c1.set_title("Average Retention Decay Curve")
    ax_c1.set_ylabel("Retention (%)")

    ax_c2 = fig.add_axes([0.68, 0.10, 0.28, 0.34], facecolor="#FFFFFF")
    avg_ltv = cumulative_ltv.mean(axis=0).head(13)
    ax_c2.plot(range(len(avg_ltv)), avg_ltv.values, marker="s", color="#10B981", lw=2.3)
    ax_c2.set_title("Cumulative LTV Growth ($)")
    ax_c2.set_xlabel("Months Since Acquisition")
    ax_c2.set_ylabel("Cumulative Spend ($)")
    fig.savefig(os.path.join(visuals_dir, "03_cohort_retention_heatmap.png"), dpi=300)
    plt.close(fig)

    # 4. Product Category Profitability
    if cat_df is not None and not cat_df.empty:
        top_cat = cat_df.head(12)
        fig = plt.figure(figsize=(14, 8), facecolor="#F8FAFC")
        fig.text(0.04, 0.94, "Category Revenue & Profitability Architecture", fontsize=16, weight="bold", color="#0F172A")

        ax_left = fig.add_axes([0.16, 0.12, 0.36, 0.75], facecolor="#FFFFFF")
        yc = np.arange(len(top_cat))
        if has_cost:
            ax_left.barh(yc + 0.18, top_cat["net_revenue"] / 1000.0, height=0.35, color="#3B82F6", label="Net Revenue ($K)")
            ax_left.barh(yc - 0.18, top_cat["gross_profit"] / 1000.0, height=0.35, color="#10B981", label="Gross Profit ($K)")
        else:
            ax_left.barh(yc, top_cat["net_revenue"] / 1000.0, height=0.5, color="#3B82F6", label="Net Revenue ($K)")
        ax_left.set_yticks(yc)
        ax_left.set_yticklabels(top_cat["category"], fontsize=9)
        ax_left.set_xlabel("USD ($ Thousands)")
        ax_left.set_title("Top Categories by Scale")
        ax_left.legend()

        ax_right = fig.add_axes([0.58, 0.12, 0.38, 0.75], facecolor="#FFFFFF")
        if has_cost:
            ax_right.scatter(top_cat["net_revenue"] / 1000.0, top_cat["gross_margin_pct"], s=140, color="#6366F1", alpha=0.8)
            for _, row in top_cat.iterrows():
                ax_right.annotate(f"{row['category'][:18]}\n({row['gross_margin_pct']:.1f}%)", (row["net_revenue"] / 1000.0, row["gross_margin_pct"]), fontsize=8, xytext=(4, 4), textcoords="offset points")
            ax_right.set_ylabel("Gross Margin (%)")
            ax_right.set_title("Revenue Scale vs. Margin %")
        else:
            ax_right.pie(top_cat["revenue_share_pct"], labels=top_cat["category"].str[:18], autopct="%1.1f%%", textprops={"fontsize": 8})
            ax_right.set_title("Revenue Share Mix")
        ax_right.set_xlabel("Net Revenue ($K)" if has_cost else "")
        fig.savefig(os.path.join(visuals_dir, "04_product_profitability_matrix.png"), dpi=300)
        plt.close(fig)


def write_reports_and_html(
    output_dir: str,
    kpis: Dict,
    pareto: pd.DataFrame,
    rfm_summary: pd.DataFrame,
    winback: pd.DataFrame,
    cat_df: Optional[pd.DataFrame],
    has_cost: bool,
) -> None:
    profit_line = f"- **Total Gross Profit:** ${kpis['total_gross_profit']:,.2f} ({kpis['gross_margin_pct']:.2f}% Gross Margin)\n" if has_cost else "- **Gross Profit / Margin:** *Not computed (no cost/COGS column in source file)*\n"
    at_risk_rev = float(winback["monetary_value"].sum()) if not winback.empty else 0.0
    top20 = pareto[pareto["decile"] <= 2]["revenue_share_pct"].sum()

    report_md = f"""# E-Commerce Executive BI & Customer Analytics Report

**Analysis Window:** {kpis['date_range_start']} to {kpis['date_range_end']}

## 1. Executive KPI Scorecard
- **Total Net Revenue:** ${kpis['total_net_revenue']:,.2f}
{profit_line}- **Completed Orders:** {kpis['completed_orders']:,} | **AOV:** ${kpis['average_order_value']:,.2f}
- **Active Customers:** {kpis['active_customers']:,} | **Repeat Purchase Rate:** {kpis['repeat_purchase_rate_pct']:.2f}%
- **Historical CLV:** ${kpis['historical_clv']:,.2f} | **Avg Orders/Customer:** {kpis['avg_orders_per_customer']:.2f}

## 2. Pareto Concentration & Revenue at Risk
- **Top 20% Customer Share:** {top20:.2f}% of total net revenue.
- **High-Value Win-Back Opportunity:** {len(winback):,} slipping accounts (*At-Risk Value Customers* & *Can't Lose Them*) representing **${at_risk_rev:,.2f}** in historical spend. Exported to `data/winback_targets_at_risk.csv`.

## 3. RFM Segment Breakdown
{rfm_summary.to_markdown(index=False)}
"""
    with open(os.path.join(output_dir, "EXECUTIVE_REPORT.md"), "w", encoding="utf-8") as f:
        f.write(report_md)

    cat_img = '<img src="visuals/04_product_profitability_matrix.png" alt="Category Profitability" class="w-full rounded-lg border border-slate-700" />' if (cat_df is not None and not cat_df.empty) else '<p class="text-sm text-slate-400">No category column detected in source data.</p>'
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>E-Commerce BI Analytics Dashboard</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-slate-950 text-slate-100 p-6">
  <div class="max-w-6xl mx-auto space-y-6">
    <header class="border-b border-slate-800 pb-4 flex flex-wrap justify-between items-center gap-4">
      <div>
        <h1 class="text-2xl font-bold">E-Commerce BI & Customer Analytics</h1>
        <p class="text-sm text-slate-400">{kpis['date_range_start']} to {kpis['date_range_end']}</p>
      </div>
      <div class="flex gap-6 text-right">
        <div><div class="text-xs text-slate-400">Net Revenue</div><div class="text-xl font-bold text-blue-400">${kpis['total_net_revenue']:,.2f}</div></div>
        <div><div class="text-xs text-slate-400">Repeat Rate</div><div class="text-xl font-bold text-emerald-400">{kpis['repeat_purchase_rate_pct']:.2f}%</div></div>
        <div><div class="text-xs text-slate-400">At-Risk Spend</div><div class="text-xl font-bold text-rose-400">${at_risk_rev:,.2f}</div></div>
      </div>
    </header>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4"><h2 class="font-semibold mb-2">Executive KPI Overview</h2><img src="visuals/01_executive_kpi_overview.png" class="w-full rounded-lg" /></div>
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4"><h2 class="font-semibold mb-2">RFM Segmentation</h2><img src="visuals/02_rfm_segmentation_dashboard.png" class="w-full rounded-lg" /></div>
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4"><h2 class="font-semibold mb-2">Cohort Retention & LTV</h2><img src="visuals/03_cohort_retention_heatmap.png" class="w-full rounded-lg" /></div>
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4"><h2 class="font-semibold mb-2">Product Profitability</h2>{cat_img}</div>
    </div>
  </div>
</body>
</html>"""
    with open(os.path.join(output_dir, "dashboard.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generalized E-Commerce BI, RFM, Cohort & Profitability Analyzer")
    parser.add_argument("--input", required=True, help="Path to orders/transactions CSV, TSV, XLSX, or SQLite DB")
    parser.add_argument("--output-dir", default="./bi_output", help="Directory to store analytics outputs")
    parser.add_argument("--table", default=None, help="SQLite table name if --input is a .db/.sqlite file")
    parser.add_argument("--items-input", default=None, help="Optional separate line-items file")
    parser.add_argument("--items-table", default=None, help="Optional SQLite table for --items-input")
    parser.add_argument("--order-col", default=None)
    parser.add_argument("--customer-col", default=None)
    parser.add_argument("--date-col", default=None)
    parser.add_argument("--amount-col", default=None)
    parser.add_argument("--qty-col", default=None)
    parser.add_argument("--cost-col", default=None)
    parser.add_argument("--category-col", default=None)
    parser.add_argument("--channel-col", default=None)
    parser.add_argument("--status-col", default=None)
    parser.add_argument("--exclude-statuses", default="cancelled,canceled,voided", help="Comma-separated statuses to exclude")
    args = parser.parse_args()

    out_data = os.path.join(args.output_dir, "data")
    out_visuals = os.path.join(args.output_dir, "visuals")
    os.makedirs(out_data, exist_ok=True)

    valid, col_map = prepare_dataset(args)
    has_cost = col_map["_has_cost"] == "True"

    kpis, monthly, pareto = compute_kpis_and_trends(valid, col_map)
    rfm, rfm_summary, winback = compute_rfm(valid, has_cost)
    retention_rate, cumulative_ltv = compute_cohorts(valid)
    cat_df = compute_category_profitability(valid, has_cost)

    with open(os.path.join(out_data, "executive_kpi_summary.json"), "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)
    pd.DataFrame([{"metric": k, "value": v} for k, v in kpis.items()]).to_csv(os.path.join(out_data, "executive_kpi_summary.csv"), index=False)
    monthly.to_csv(os.path.join(out_data, "monthly_trends.csv"), index=False)
    pareto.to_csv(os.path.join(out_data, "pareto_deciles.csv"), index=False)
    rfm.to_csv(os.path.join(out_data, "rfm_customer_segments.csv"), index=False)
    rfm_summary.to_csv(os.path.join(out_data, "rfm_segment_summary.csv"), index=False)
    winback.to_csv(os.path.join(out_data, "winback_targets_at_risk.csv"), index=False)
    retention_rate.to_csv(os.path.join(out_data, "cohort_retention_rate.csv"))
    cumulative_ltv.to_csv(os.path.join(out_data, "cohort_cumulative_ltv.csv"))
    if cat_df is not None:
        cat_df.to_csv(os.path.join(out_data, "category_profitability.csv"), index=False)

    render_charts(out_visuals, kpis, monthly, pareto, rfm, rfm_summary, retention_rate, cumulative_ltv, cat_df, has_cost)
    write_reports_and_html(args.output_dir, kpis, pareto, rfm_summary, winback, cat_df, has_cost)

    print(f"Analytics complete! Output written to: {os.path.abspath(args.output_dir)}")
    print(f" - Net Revenue: ${kpis['total_net_revenue']:,.2f} | Orders: {kpis['completed_orders']:,} | Repeat Rate: {kpis['repeat_purchase_rate_pct']:.2f}%")
    print(f" - Win-back targets identified: {len(winback):,} accounts (${winback['monetary_value'].sum():,.2f} historical spend)")


if __name__ == "__main__":
    main()
