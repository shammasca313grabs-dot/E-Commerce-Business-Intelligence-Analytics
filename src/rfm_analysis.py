"""
RFM Customer Segmentation & Targeted Campaign Strategy Module
Computes Recency, Frequency, and Monetary scores, segments the customer base,
and outputs tactical marketing campaign recommendations.
"""

import os
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def calculate_rfm_segments(cleaned_data_path=None, output_dir=None):
    if cleaned_data_path is None:
        cleaned_data_path = os.path.join(PROJECT_ROOT, "data", "processed", "cleaned_transactions.csv")
    if output_dir is None:
        output_dir = os.path.join(PROJECT_ROOT, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    print("\n--- STEP 2: RFM CUSTOMER SEGMENTATION ENGINE ---")
    
    df = pd.read_csv(cleaned_data_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    
    # Filter out cancelled orders for realized RFM metrics
    df_valid = df[df["order_status"] != "Cancelled"].copy()
    
    # Snapshot reference date (1 day after the latest order)
    reference_date = df_valid["order_date"].max() + pd.Timedelta(days=1)
    print(f"Reference analysis date: {reference_date.strftime('%Y-%m-%d')}")

    # 1. Aggregate Customer Metrics
    rfm = df_valid.groupby("customer_id").agg({
        "order_date": lambda dates: (reference_date - dates.max()).days, # Recency
        "order_id": "nunique",                                            # Frequency
        "net_revenue": "sum",                                            # Monetary Value
        "gross_profit": "sum"                                            # Total Profitability
    }).reset_index()

    rfm.rename(columns={
        "order_date": "recency_days",
        "order_id": "frequency",
        "net_revenue": "monetary_value",
        "gross_profit": "customer_profit"
    }, inplace=True)

    rfm["monetary_value"] = rfm["monetary_value"].round(2)
    rfm["customer_profit"] = rfm["customer_profit"].round(2)
    rfm["customer_margin_pct"] = np.where(
        rfm["monetary_value"] > 0,
        (rfm["customer_profit"] / rfm["monetary_value"] * 100).round(2),
        0.0
    )

    # 2. Assign RFM Scores (1 to 5)
    # Recency: Lower days = Higher Score (5 is top tier)
    rfm["r_score"] = pd.qcut(rfm["recency_days"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    
    # Frequency: Higher frequency = Higher Score (use rank to handle tied values)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # Monetary: Higher spend = Higher Score
    rfm["m_score"] = pd.qcut(rfm["monetary_value"], q=5, labels=[1, 2, 3, 4, 5]).astype(int)

    rfm["rfm_code"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
    rfm["rfm_score"] = ((rfm["r_score"] + rfm["f_score"] + rfm["m_score"]) / 3.0).round(2)

    # 3. Rule-Based Customer Segmentation
    def assign_segment(row):
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        elif r >= 3 and f >= 3 and m >= 3:
            return "Loyal Customers"
        elif r >= 4 and f < 3:
            return "Potential Loyalists"
        elif r >= 3 and f >= 1 and m >= 3:
            return "Promising High-Spenders"
        elif r == 2 and f >= 3:
            return "At-Risk Value Customers"
        elif r <= 2 and f >= 4 and m >= 4:
            return "Can't Lose Them"
        elif r == 2 and f <= 2:
            return "Hibernating / Slipping"
        elif r == 1 and f == 1:
            return "Lost / Churned"
        else:
            return "Needs Attention / Mid-Tier"

    rfm["customer_segment"] = rfm.apply(assign_segment, axis=1)

    # 4. Actionable Marketing Strategies & Campaigns
    strategy_mapping = {
        "Champions": {
            "action": "Reward loyalty, invite to VIP program, exclusive pre-launches",
            "campaign_channel": "VIP Concierge, Exclusive SMS, Priority Email",
            "incentive_type": "Early Access / Tier Perks (No heavy discount needed)"
        },
        "Loyal Customers": {
            "action": "Cross-sell high-margin categories, solicit product reviews and referrals",
            "campaign_channel": "Personalized Email, In-app Banners",
            "incentive_type": "Loyalty Point Multipliers, Bundle Upgrades"
        },
        "Potential Loyalists": {
            "action": "Offer subscription / membership, recommend complementary top-sellers",
            "campaign_channel": "Automated Email Sequences, Retargeting Ads",
            "incentive_type": "10% off next order within 14 days"
        },
        "Promising High-Spenders": {
            "action": "Highlight premium product collections, white-glove customer support",
            "campaign_channel": "Direct Mail, High-Touch Email",
            "incentive_type": "Complimentary gift with premium purchase"
        },
        "At-Risk Value Customers": {
            "action": "Send personalized win-back campaigns, customer satisfaction surveys",
            "campaign_channel": "Re-engagement Email, SMS Alert",
            "incentive_type": "15-20% limited-time revival discount"
        },
        "Can't Lose Them": {
            "action": "Aggressive reactivation, high-value incentives, feedback phone outreach",
            "campaign_channel": "Customer Success Outreach, Direct Mail, Push Alerts",
            "incentive_type": "$50 credit on orders over $150"
        },
        "Hibernating / Slipping": {
            "action": "Recreate brand relevance, showcase trending new arrivals",
            "campaign_channel": "Meta / Google Dynamic Retargeting, Email",
            "incentive_type": "Free Shipping + Clearance Sale invitation"
        },
        "Lost / Churned": {
            "action": "Low-cost quarterly remarketing, churn post-mortem survey",
            "campaign_channel": "Automated Churn Flow, Meta Lookalike Exclusions",
            "incentive_type": "Last-chance deep discount"
        },
        "Needs Attention / Mid-Tier": {
            "action": "Nudge with category discovery recommendations, seasonal sales",
            "campaign_channel": "Standard Marketing Newsletter, Push Notifications",
            "incentive_type": "Seasonal promotions"
        }
    }

    rfm["recommended_action"] = rfm["customer_segment"].map(lambda s: strategy_mapping.get(s, {}).get("action", ""))
    rfm["campaign_channel"] = rfm["customer_segment"].map(lambda s: strategy_mapping.get(s, {}).get("campaign_channel", ""))
    rfm["incentive_type"] = rfm["customer_segment"].map(lambda s: strategy_mapping.get(s, {}).get("incentive_type", ""))

    # Merge customer demographics
    df_cust = df[["customer_id", "first_name", "last_name", "email", "city", "state", "country", "acquisition_channel", "signup_date"]].drop_duplicates()
    rfm_enriched = rfm.merge(df_cust, on="customer_id", how="left")

    # 5. Segment Summary Table
    segment_summary = rfm.groupby("customer_segment").agg(
        total_customers=("customer_id", "count"),
        avg_recency_days=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_spend=("monetary_value", "mean"),
        total_revenue=("monetary_value", "sum"),
        total_profit=("customer_profit", "sum")
    ).reset_index()

    total_rev = segment_summary["total_revenue"].sum()
    total_cust = segment_summary["total_customers"].sum()

    segment_summary["customer_share_pct"] = (segment_summary["total_customers"] / total_cust * 100).round(2)
    segment_summary["revenue_share_pct"] = (segment_summary["total_revenue"] / total_rev * 100).round(2)
    segment_summary["blended_margin_pct"] = (segment_summary["total_profit"] / segment_summary["total_revenue"] * 100).round(2)
    segment_summary["avg_recency_days"] = segment_summary["avg_recency_days"].round(1)
    segment_summary["avg_frequency"] = segment_summary["avg_frequency"].round(2)
    segment_summary["avg_spend"] = segment_summary["avg_spend"].round(2)
    segment_summary["total_revenue"] = segment_summary["total_revenue"].round(2)
    segment_summary["total_profit"] = segment_summary["total_profit"].round(2)

    segment_summary.sort_values(by="total_revenue", ascending=False, inplace=True)

    # Save to disk
    rfm_customers_path = os.path.join(output_dir, "rfm_customer_segments.csv")
    rfm_summary_path = os.path.join(output_dir, "rfm_segment_summary.csv")

    rfm_enriched.to_csv(rfm_customers_path, index=False)
    segment_summary.to_csv(rfm_summary_path, index=False)

    print("\nRFM Customer Segmentation Summary:")
    print(segment_summary.to_string(index=False))
    print(f"\nSaved detailed customer segments to: {rfm_customers_path}")
    print(f"Saved segment executive summary to:  {rfm_summary_path}")

    return rfm_enriched, segment_summary

if __name__ == "__main__":
    calculate_rfm_segments()
