"""
Dashboard Visuals Generator
Renders publication-grade, high-resolution Power BI-style dashboard visual representations
for Executive KPI Overview, RFM Segmentation, Cohort Retention Heatmap, and Product Profitability.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "dashboards", "visuals")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

# Set aesthetic style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#CCCCCC'
plt.rcParams['axes.linewidth'] = 0.8

def render_executive_kpi_dashboard():
    print("Rendering Visual 1: Executive KPI Dashboard...")
    df_monthly = pd.read_csv(os.path.join(PROCESSED_DIR, "sql_results", "02_monthly_trend_mom.csv"))
    df_cat = pd.read_csv(os.path.join(PROCESSED_DIR, "sql_results", "03_category_profitability.csv"))
    
    fig = plt.figure(figsize=(16, 10), facecolor="#F8F9FA")
    gs = fig.add_gridspec(3, 3, height_ratios=[0.8, 2.2, 2.2], hspace=0.35, wspace=0.25)

    # 1. KPI Cards (Top Row)
    kpis = [
        ("Total Net Revenue", "$11.11M", "+21.4% MoM Avg", "#1E3A8A"),
        ("Total Gross Profit", "$3.53M", "31.8% Blended Margin", "#047857"),
        ("Total Completed Orders", "27,431", "Avg Order Value: $404.97", "#D97706"),
        ("Active Transacting Base", "4,394", "79.5% Repeat Rate", "#7C3AED")
    ]
    
    for i, (title, val, subtitle, color) in enumerate(kpis):
        ax_card = fig.add_subplot(gs[0, i] if i < 3 else gs[0, 2])
        # We can map 4 cards across top by custom positioning or mini grid
    
    # Redo top row as 4 subplots cleanly
    fig.clf()
    fig.patch.set_facecolor("#F8F9FA")
    
    ax_card1 = fig.add_axes([0.05, 0.85, 0.20, 0.10], facecolor="#FFFFFF")
    ax_card2 = fig.add_axes([0.28, 0.85, 0.20, 0.10], facecolor="#FFFFFF")
    ax_card3 = fig.add_axes([0.51, 0.85, 0.20, 0.10], facecolor="#FFFFFF")
    ax_card4 = fig.add_axes([0.74, 0.85, 0.21, 0.10], facecolor="#FFFFFF")

    card_axes = [
        (ax_card1, "NET REVENUE", "$11,108,616", "24-Month Operating Total", "#1E3A8A"),
        (ax_card2, "GROSS PROFIT", "$3,533,001", "31.8% Blended Gross Margin", "#059669"),
        (ax_card3, "TOTAL ORDERS", "27,431", "Avg Order Value: $404.97", "#D97706"),
        (ax_card4, "REPEAT BUYER RATE", "79.45%", "4,394 Unique Customers", "#7C3AED")
    ]

    for ax, label, val, sub, border_col in card_axes:
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(border_col)
            spine.set_linewidth(2.0)
        ax.text(0.08, 0.70, label, fontsize=10, weight="bold", color="#6B7280", transform=ax.transAxes)
        ax.text(0.08, 0.35, val, fontsize=18, weight="bold", color=border_col, transform=ax.transAxes)
        ax.text(0.08, 0.12, sub, fontsize=8.5, color="#4B5563", transform=ax.transAxes)

    # Main Chart 1: Monthly Revenue & Profit Trend
    ax_trend = fig.add_axes([0.05, 0.45, 0.58, 0.32], facecolor="#FFFFFF")
    months = df_monthly["order_month"]
    rev = df_monthly["net_revenue"] / 1000.0 # in thousands
    profit = df_monthly["gross_profit"] / 1000.0

    ax_trend.plot(months, rev, marker='o', color='#2563EB', linewidth=2.5, label='Net Revenue ($K)')
    ax_trend.fill_between(range(len(months)), rev, color='#93C5FD', alpha=0.25)
    ax_trend.plot(months, profit, marker='s', color='#10B981', linewidth=2.2, label='Gross Profit ($K)')
    ax_trend.fill_between(range(len(months)), profit, color='#A7F3D0', alpha=0.20)
    
    ax_trend.set_title("Monthly Revenue & Gross Profit Trajectory (2024 - 2025)", fontsize=13, weight="bold", pad=12, color="#111827")
    ax_trend.set_ylabel("USD (Thousands)", fontsize=10, weight="bold")
    ax_trend.set_xticks(range(0, len(months), 2))
    ax_trend.set_xticklabels([months.iloc[i] for i in range(0, len(months), 2)], rotation=30, ha='right', fontsize=8.5)
    ax_trend.grid(True, linestyle="--", alpha=0.5)
    ax_trend.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", framealpha=0.9)

    # Main Chart 2: Category Revenue vs Margin %
    ax_cat = fig.add_axes([0.68, 0.45, 0.27, 0.32], facecolor="#FFFFFF")
    cat_names = df_cat["category"]
    cat_rev = df_cat["net_revenue"] / 1e6
    colors = ['#3B82F6', '#10B981', '#F59E0B', '#EC4899', '#8B5CF6', '#64748B']
    
    bars = ax_cat.barh(cat_names[::-1], cat_rev[::-1], color=colors[::-1], edgecolor="#E5E7EB")
    ax_cat.set_title("Revenue by Product Category ($M)", fontsize=12, weight="bold", pad=12, color="#111827")
    ax_cat.set_xlabel("Net Revenue ($ Millions)", fontsize=9.5, weight="bold")
    ax_cat.grid(axis='x', linestyle="--", alpha=0.5)
    
    for bar in bars:
        w = bar.get_width()
        ax_cat.text(w + 0.05, bar.get_y() + bar.get_height()/2, f"${w:.2f}M", va='center', fontsize=8.5, weight="bold", color="#374151")

    # Bottom Chart 1: Acquisition Channels Performance
    ax_channel = fig.add_axes([0.05, 0.08, 0.43, 0.28], facecolor="#FFFFFF")
    df_channel = pd.read_csv(os.path.join(PROCESSED_DIR, "sql_results", "05_acquisition_channel_roi.csv"))
    channels = df_channel["acquisition_channel"]
    ch_rev = df_channel["total_revenue"] / 1e6
    
    sns.barplot(x=channels, y=ch_rev, hue=channels, ax=ax_channel, palette="Blues_r", legend=False)
    ax_channel.set_title("Revenue by Acquisition Channel ($M)", fontsize=12, weight="bold", pad=10, color="#111827")
    ax_channel.set_ylabel("Revenue ($ Millions)", fontsize=9.5, weight="bold")
    ax_channel.set_xticks(range(len(channels)))
    ax_channel.set_xticklabels(channels, rotation=25, ha='right', fontsize=8.5)
    ax_channel.grid(axis='y', linestyle="--", alpha=0.5)

    # Bottom Chart 2: Pareto Deciles (80/20 Rule)
    ax_pareto = fig.add_axes([0.54, 0.08, 0.41, 0.28], facecolor="#FFFFFF")
    df_pareto = pd.read_csv(os.path.join(PROCESSED_DIR, "sql_results", "06_pareto_deciles.csv"))
    deciles = [f"D{d}" for d in df_pareto["decile"]]
    cum_share = df_pareto["cumulative_revenue_pct"]
    
    ax_pareto.bar(deciles, df_pareto["revenue_share_pct"], color="#6366F1", alpha=0.7, label="Decile Share %")
    ax_pareto.plot(deciles, cum_share, color="#EF4444", marker='o', linewidth=2, label="Cumulative %")
    ax_pareto.axhline(80, color="#DC2626", linestyle=":", linewidth=1.5, label="80% Revenue Threshold")
    
    ax_pareto.set_title("Pareto Analysis: Customer Spend Deciles", fontsize=12, weight="bold", pad=10, color="#111827")
    ax_pareto.set_ylabel("Revenue Share (%)", fontsize=9.5, weight="bold")
    ax_pareto.grid(True, linestyle="--", alpha=0.5)
    ax_pareto.legend(loc="center right", fontsize=8, frameon=True)

    out_file = os.path.join(OUTPUT_DIR, "01_executive_kpi_overview.png")
    fig.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f" -> Saved: {out_file}")

def render_rfm_dashboard():
    print("Rendering Visual 2: RFM Customer Segmentation Dashboard...")
    df_rfm = pd.read_csv(os.path.join(PROCESSED_DIR, "rfm_segment_summary.csv"))
    df_cust = pd.read_csv(os.path.join(PROCESSED_DIR, "rfm_customer_segments.csv"))

    fig = plt.figure(figsize=(16, 10), facecolor="#F8F9FA")

    # Header title
    fig.text(0.05, 0.95, "Customer RFM Segmentation & Targeted Campaign Matrix", fontsize=16, weight="bold", color="#111827")
    fig.text(0.05, 0.925, "Strategic classification based on Recency, Frequency, and Monetary Value across 4,394 transacting accounts", fontsize=10.5, color="#6B7280")

    # Subplot 1: Recency vs Monetary Scatter (Customer Level)
    ax_scatter = fig.add_axes([0.05, 0.48, 0.45, 0.40], facecolor="#FFFFFF")
    
    segment_colors = {
        "Champions": "#059669",
        "Loyal Customers": "#2563EB",
        "At-Risk Value Customers": "#DC2626",
        "Needs Attention / Mid-Tier": "#D97706",
        "Hibernating / Slipping": "#6B7280",
        "Potential Loyalists": "#06B6D4",
        "Lost / Churned": "#9CA3AF",
        "Can't Lose Them": "#B91C1C",
        "Promising High-Spenders": "#8B5CF6"
    }

    for seg, col in segment_colors.items():
        subset = df_cust[df_cust["customer_segment"] == seg]
        ax_scatter.scatter(
            subset["recency_days"],
            subset["monetary_value"],
            c=col,
            label=f"{seg} ({len(subset):,})",
            alpha=0.65,
            s=22,
            edgecolors='none'
        )
    
    ax_scatter.set_title("Customer Value Distribution: Recency vs. Monetary Spend", fontsize=12, weight="bold", pad=10)
    ax_scatter.set_xlabel("Recency (Days Since Last Order)", fontsize=10, weight="bold")
    ax_scatter.set_ylabel("Total Monetary Spend ($)", fontsize=10, weight="bold")
    ax_scatter.set_yscale('log')
    ax_scatter.grid(True, linestyle="--", alpha=0.5)
    ax_scatter.legend(loc="upper right", fontsize=7.5, frameon=True, framealpha=0.9)

    # Subplot 2: Segment Size vs Revenue Contribution (Dual Bar Chart)
    ax_comp = fig.add_axes([0.55, 0.48, 0.40, 0.40], facecolor="#FFFFFF")
    df_sorted = df_rfm.sort_values(by="revenue_share_pct", ascending=True)
    y_pos = np.arange(len(df_sorted))
    bar_height = 0.38

    ax_comp.barh(y_pos + bar_height/2, df_sorted["revenue_share_pct"], height=bar_height, color="#2563EB", label="Revenue Share (%)")
    ax_comp.barh(y_pos - bar_height/2, df_sorted["customer_share_pct"], height=bar_height, color="#94A3B8", label="Customer Share (%)")
    
    ax_comp.set_yticks(y_pos)
    ax_comp.set_yticklabels(df_sorted["customer_segment"], fontsize=9, weight="bold")
    ax_comp.set_xlabel("Share Percentage (%)", fontsize=10, weight="bold")
    ax_comp.set_title("Customer Share (%) vs. Revenue Contribution (%)", fontsize=12, weight="bold", pad=10)
    ax_comp.grid(axis='x', linestyle="--", alpha=0.5)
    ax_comp.legend(loc="lower right", fontsize=8.5, frameon=True)

    # Subplot 3: Actionable Strategy Matrix Table
    ax_table = fig.add_axes([0.05, 0.06, 0.90, 0.35], facecolor="#FFFFFF")
    ax_table.axis('off')

    table_data = []
    for _, row in df_rfm.head(8).iterrows():
        seg = row["customer_segment"]
        cust_cnt = f"{int(row['total_customers']):,}"
        rev_share = f"{row['revenue_share_pct']}%"
        avg_spend = f"${row['avg_spend']:,.0f}"
        
        # Strategy mapping text
        cust_match = df_cust[df_cust["customer_segment"] == seg].iloc[0]
        action = cust_match["recommended_action"]
        channel = cust_match["campaign_channel"]
        incentive = cust_match["incentive_type"]
        
        table_data.append([seg, cust_cnt, rev_share, avg_spend, action[:45] + "...", channel[:30], incentive[:35]])

    cols = ["Customer Segment", "Accounts", "Rev Share", "Avg Spend", "Recommended Action", "Primary Channel", "Targeted Incentive"]
    tab = ax_table.table(
        cellText=table_data,
        colLabels=cols,
        loc="center",
        cellLoc="left"
    )
    tab.auto_set_font_size(False)
    tab.set_fontsize(8.5)
    tab.scale(1.0, 1.8)

    # Style header row
    for (r, c), cell in tab.get_celld().items():
        if r == 0:
            cell.set_facecolor("#1E3A8A")
            cell.set_text_props(color="white", weight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#F1F5F9")

    out_file = os.path.join(OUTPUT_DIR, "02_rfm_segmentation_dashboard.png")
    fig.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f" -> Saved: {out_file}")

def render_cohort_dashboard():
    print("Rendering Visual 3: Cohort Retention Heatmap...")
    df_rates = pd.read_csv(os.path.join(PROCESSED_DIR, "cohort_retention_rate.csv"), index_col=0)
    df_ltv = pd.read_csv(os.path.join(PROCESSED_DIR, "cohort_cumulative_ltv.csv"), index_col=0)
    
    # Select first 16 cohorts and 13 months for heatmap clarity
    df_rates_sub = df_rates.iloc[:16, :13]
    
    fig = plt.figure(figsize=(16, 9), facecolor="#F8F9FA")
    
    fig.text(0.05, 0.94, "Monthly Customer Acquisition Cohort Retention & Lifetime Value (LTV)", fontsize=16, weight="bold", color="#111827")
    fig.text(0.05, 0.915, "Percentage of acquired customers returning in subsequent operating months (M0 to M12)", fontsize=10.5, color="#6B7280")

    # Heatmap Subplot
    ax_heat = fig.add_axes([0.05, 0.10, 0.58, 0.77], facecolor="#FFFFFF")
    
    sns.heatmap(
        df_rates_sub,
        annot=True,
        fmt=".1f",
        cmap="Blues",
        cbar_kws={'label': 'Retention Rate (%)'},
        ax=ax_heat,
        linewidths=0.5,
        linecolor="#E2E8F0",
        vmin=10,
        vmax=100
    )
    ax_heat.set_title("Cohort Retention Matrix (%)", fontsize=12, weight="bold", pad=10)
    ax_heat.set_xlabel("Operating Months After Acquisition (Cohort Index)", fontsize=10, weight="bold")
    ax_heat.set_ylabel("Acquisition Cohort Month", fontsize=10, weight="bold")

    # Retention Decay Curve (Right Top)
    ax_curve = fig.add_axes([0.69, 0.52, 0.28, 0.35], facecolor="#FFFFFF")
    avg_decay = df_rates.mean(axis=0).head(13)
    
    ax_curve.plot(range(len(avg_decay)), avg_decay, marker='o', color='#2563EB', linewidth=2.5)
    ax_curve.set_title("Average Retention Decay Curve", fontsize=11, weight="bold", pad=10)
    ax_curve.set_xlabel("Months Since First Order", fontsize=9, weight="bold")
    ax_curve.set_ylabel("Retention Rate (%)", fontsize=9, weight="bold")
    ax_curve.set_xticks(range(len(avg_decay)))
    ax_curve.grid(True, linestyle="--", alpha=0.5)

    # Cumulative LTV Trajectory (Right Bottom)
    ax_ltv = fig.add_axes([0.69, 0.10, 0.28, 0.34], facecolor="#FFFFFF")
    avg_ltv = df_ltv.mean(axis=0).head(13)
    
    ax_ltv.plot(range(len(avg_ltv)), avg_ltv, marker='s', color='#10B981', linewidth=2.5)
    ax_ltv.set_title("Cumulative LTV Growth by Month ($)", fontsize=11, weight="bold", pad=10)
    ax_ltv.set_xlabel("Months Since First Order", fontsize=9, weight="bold")
    ax_ltv.set_ylabel("Cumulative Spend / Customer ($)", fontsize=9, weight="bold")
    ax_ltv.set_xticks(range(len(avg_ltv)))
    ax_ltv.grid(True, linestyle="--", alpha=0.5)

    out_file = os.path.join(OUTPUT_DIR, "03_cohort_retention_heatmap.png")
    fig.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f" -> Saved: {out_file}")

def render_profitability_dashboard():
    print("Rendering Visual 4: Product Profitability & Margin Matrix...")
    df_cat = pd.read_csv(os.path.join(PROCESSED_DIR, "sql_results", "03_category_profitability.csv"))
    
    fig = plt.figure(figsize=(16, 9), facecolor="#F8F9FA")
    
    fig.text(0.05, 0.94, "Product Merchandising & Category Profitability Architecture", fontsize=16, weight="bold", color="#111827")
    fig.text(0.05, 0.915, "Margin contributions, discount sensitivity, and unit economics across categories", fontsize=10.5, color="#6B7280")

    # Chart 1: Revenue vs Gross Profit Waterfall Comparison
    ax_waterfall = fig.add_axes([0.05, 0.12, 0.42, 0.75], facecolor="#FFFFFF")
    cats = df_cat["category"]
    rev = df_cat["net_revenue"] / 1e6
    profit = df_cat["gross_profit"] / 1e6
    margins = df_cat["gross_margin_pct"]

    y = np.arange(len(cats))
    h = 0.35
    ax_waterfall.barh(y + h/2, rev, height=h, color="#3B82F6", label="Net Revenue ($M)")
    ax_waterfall.barh(y - h/2, profit, height=h, color="#10B981", label="Gross Profit ($M)")
    
    ax_waterfall.set_yticks(y)
    ax_waterfall.set_yticklabels(cats, fontsize=10, weight="bold")
    ax_waterfall.set_xlabel("USD ($ Millions)", fontsize=10, weight="bold")
    ax_waterfall.set_title("Revenue vs. Profit Realization by Category", fontsize=12, weight="bold", pad=12)
    ax_waterfall.grid(axis='x', linestyle="--", alpha=0.5)
    ax_waterfall.legend(loc="lower right", fontsize=9, frameon=True)

    # Chart 2: Margin % vs Revenue Bubble Chart
    ax_bubble = fig.add_axes([0.53, 0.12, 0.42, 0.75], facecolor="#FFFFFF")
    
    scatter = ax_bubble.scatter(
        df_cat["net_revenue"] / 1e6,
        df_cat["gross_margin_pct"],
        s=df_cat["gross_profit"] / 1500, # bubble size = gross profit
        c=df_cat["gross_margin_pct"],
        cmap="viridis",
        alpha=0.75,
        edgecolors="#374151",
        linewidths=1.5
    )
    
    for _, r in df_cat.iterrows():
        ax_bubble.annotate(
            f"{r['category']}\n({r['gross_margin_pct']}% Margin)",
            (r['net_revenue']/1e6, r['gross_margin_pct']),
            xytext=(0, 10),
            textcoords='offset points',
            ha='center',
            fontsize=8.5,
            weight='bold'
        )

    ax_bubble.set_title("Profitability Matrix: Revenue Scale vs. Margin Health", fontsize=12, weight="bold", pad=12)
    ax_bubble.set_xlabel("Net Revenue ($ Millions)", fontsize=10, weight="bold")
    ax_bubble.set_ylabel("Gross Margin (%)", fontsize=10, weight="bold")
    ax_bubble.grid(True, linestyle="--", alpha=0.5)

    out_file = os.path.join(OUTPUT_DIR, "04_product_profitability_matrix.png")
    fig.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f" -> Saved: {out_file}")

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    render_executive_kpi_dashboard()
    render_rfm_dashboard()
    render_cohort_dashboard()
    render_profitability_dashboard()
    print("All 4 dashboard visuals rendered successfully!")
