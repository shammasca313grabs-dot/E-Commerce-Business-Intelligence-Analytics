# Agensi.io Marketplace Listing Guide

Use the copy below when listing **`ecommerce-bi-analytics`** at [https://www.agensi.io/sell](https://www.agensi.io/sell).

---

## 1. Marketplace Listing Fields (Copy & Paste)

- **Skill Name / Slug:** `ecommerce-bi-analytics`
- **Title:** `E-Commerce BI, RFM Segmentation & Cohort Retention Engine`
- **Tagline (Short Description):**
  > Turn any Shopify, WooCommerce, Stripe, or SQL/CSV order export into RFM segments, churn win-back lists, cohort retention heatmaps, and executive BI dashboards in seconds.
- **Category / Tags:** `analytics`, `e-commerce`, `business-intelligence`, `rfm`, `cohort-analysis`, `power-bi`, `sql`, `python`
- **Recommended Price:**
  - **Option A (Free Lead Magnet):** `$0` — Best for maximizing downloads, GitHub stars, and portfolio visibility.
  - **Option B (Impulse Paid Tier):** `$5` – `$9` — Low-friction price point for founders, marketers, and analysts who want instant RFM win-back lists + Power BI DAX templates.

---

## 2. Full Marketplace Description

```markdown
Stop spending hours building pivot tables and SQL queries from scratch.

**E-Commerce BI & Customer Analytics** transforms any store transaction export (Shopify, WooCommerce, Stripe, CSV, Excel, or SQLite/PostgreSQL) into an executive Business Intelligence suite directly inside your AI coding agent (Claude Code, Cursor, Codex, Antigravity, etc.).

### What It Generates Automatically:
1. **Executive KPI Scorecard:** Net Revenue, Gross Profit & Margin % (when COGS provided), AOV, Units Per Transaction, Repeat Purchase Rate, and Historical CLV.
2. **9-Tier RFM Customer Segmentation:** Scores every buyer on Recency, Frequency, and Monetary quintiles (`Champions`, `Loyal Customers`, `At-Risk Value Customers`, `Can't Lose Them`, etc.) with tailored marketing channel and incentive playbooks.
3. **Ready-to-Launch Churn Win-Back CSV (`winback_targets_at_risk.csv`):** Isolates high-spend slipping customers sorted by historical spend so you can import them straight into Klaviyo/Mailchimp/CRM.
4. **Monthly Cohort Retention & Cumulative LTV:** Generates triangular cohort survival matrices (M0–M12+) and cumulative LTV growth curves.
5. **Pareto 80/20 Spend Concentration & Category Margins:** Identifies top revenue deciles and margin asymmetries across product lines.
6. **Visual BI Pack + Power BI Starter Kit:** Exports four 300 DPI charts, a standalone interactive HTML dashboard (`dashboard.html`), an executive Markdown report (`EXECUTIVE_REPORT.md`), plus production PostgreSQL Star Schema DDL and Power BI DAX formulas.

### Example Prompts After Installing:
- *"Analyze `shopify_orders.csv`, find my at-risk high spenders, and generate an executive dashboard."*
- *"Run RFM segmentation and monthly cohort retention on `data/orders.xlsx`."*
- *"Give me the PostgreSQL Star Schema and Power BI DAX formulas for this e-commerce dataset."*
```

---

## 3. Packaging & Upload Checklist

1. **Archive ready to upload:** `skills/ecommerce-bi-analytics.zip` (or upload the `skills/ecommerce-bi-analytics/` folder directly).
2. **Verify folder structure inside archive:**
   ```text
   ecommerce-bi-analytics/
   ├── SKILL.md
   ├── scripts/
   │   └── analyze_ecommerce.py
   └── references/
       ├── schema_mapping_guide.md
       └── dax_and_sql_pack.md
   ```
3. **Payout Setup Note:** In **Creator Studio → Payouts**, configure **Stripe Connect** (US/Canada/UK/EEA/Switzerland/Gibraltar) or **Zoneless (USDC on Solana)** for global payouts.
