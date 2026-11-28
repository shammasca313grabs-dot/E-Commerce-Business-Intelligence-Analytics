"""
E-Commerce Transaction & Customer Dataset Generator
Generates realistic relational and analytical e-commerce datasets spanning 2024-2025:
- Customers (demographics, acquisition channel, sign-up dates)
- Products (hierarchical categories, cost, price, margin profiles)
- Orders (timestamps, status, shipping, payment channels)
- Order Items (line items, volume, discount tiers, net sales, COGS, gross margin)
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_ecommerce_data(
    num_customers=5000,
    num_products=250,
    num_orders=28000,
    output_dir="data/raw",
    seed=42
):
    np.random.seed(seed)
    random.seed(seed)
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating E-Commerce data with seed={seed}...")

    # 1. Product Catalog
    categories = {
        "Electronics": {
            "subcategories": ["Smartphones", "Laptops", "Audio & Headphones", "Wearables", "Accessories"],
            "price_range": (25.0, 1200.0),
            "margin_range": (0.18, 0.38) # Margin % (Gross Margin = (Price - Cost) / Price)
        },
        "Apparel & Fashion": {
            "subcategories": ["Men's Wear", "Women's Wear", "Footwear", "Activewear", "Winter Outerwear"],
            "price_range": (15.0, 220.0),
            "margin_range": (0.45, 0.70)
        },
        "Home & Kitchen": {
            "subcategories": ["Cookware", "Small Appliances", "Bedding & Bath", "Furniture", "Home Decor"],
            "price_range": (20.0, 450.0),
            "margin_range": (0.35, 0.55)
        },
        "Beauty & Personal Care": {
            "subcategories": ["Skincare", "Haircare", "Fragrances", "Makeup", "Personal Hygiene"],
            "price_range": (10.0, 140.0),
            "margin_range": (0.50, 0.75)
        },
        "Sports & Outdoors": {
            "subcategories": ["Fitness Equipment", "Camping & Hiking", "Cycling", "Athletic Gear", "Team Sports"],
            "price_range": (18.0, 380.0),
            "margin_range": (0.30, 0.52)
        },
        "Books & Stationery": {
            "subcategories": ["Fiction", "Business & Finance", "Self-Help", "Office Supplies", "Notebooks & Planners"],
            "price_range": (8.0, 65.0),
            "margin_range": (0.40, 0.60)
        }
    }

    products = []
    prod_counter = 1
    for cat, details in categories.items():
        for subcat in details["subcategories"]:
            items_per_subcat = max(3, num_products // (len(categories) * len(details["subcategories"])))
            for i in range(items_per_subcat):
                pid = f"PROD-{prod_counter:04d}"
                prod_counter += 1
                base_price = round(np.random.uniform(details["price_range"][0], details["price_range"][1]), 2)
                margin = np.random.uniform(details["margin_range"][0], details["margin_range"][1])
                unit_cost = round(base_price * (1.0 - margin), 2)
                std_discount = random.choice([0.0, 0.05, 0.10, 0.15, 0.20])
                
                products.append({
                    "product_id": pid,
                    "product_name": f"{subcat} Model {chr(65 + (i % 26))}{i + 1}",
                    "category": cat,
                    "sub_category": subcat,
                    "unit_cost": unit_cost,
                    "unit_price": base_price,
                    "standard_discount_rate": std_discount
                })
    
    df_products = pd.DataFrame(products)
    print(f"Generated {len(df_products)} products across {len(categories)} categories.")

    # 2. Customers
    channels = ["Organic Search", "Paid Social (Meta/IG)", "Google Ads (PMax)", "Email Referral", "Affiliates", "Direct Traffic"]
    channel_weights = [0.28, 0.25, 0.22, 0.12, 0.08, 0.05]
    
    cities = [
        ("New York", "NY", "USA"), ("Los Angeles", "CA", "USA"), ("Chicago", "IL", "USA"),
        ("Houston", "TX", "USA"), ("Phoenix", "AZ", "USA"), ("Austin", "TX", "USA"),
        ("Seattle", "WA", "USA"), ("Atlanta", "GA", "USA"), ("Miami", "FL", "USA"),
        ("Denver", "CO", "USA"), ("Boston", "MA", "USA"), ("San Francisco", "CA", "USA"),
        ("Toronto", "ON", "Canada"), ("Vancouver", "BC", "Canada"), ("London", "ENG", "UK")
    ]
    city_weights = [0.15, 0.12, 0.09, 0.08, 0.07, 0.06, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05, 0.05, 0.03, 0.03]

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    total_days = (end_date - start_date).days

    customers = []
    first_names = ["James", "Emma", "Liam", "Olivia", "Noah", "Sophia", "Oliver", "Isabella", "Elijah", "Mia",
                   "Lucas", "Harper", "Mason", "Evelyn", "Ethan", "Abigail", "Logan", "Emily", "Aiden", "Elizabeth",
                   "Alexander", "Mila", "Daniel", "Ella", "Matthew", "Avery", "Henry", "Sofia", "Joseph", "Camila"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                  "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
                  "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"]

    for i in range(1, num_customers + 1):
        cid = f"CUST-{i:05d}"
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        email = f"{fname.lower()}.{lname.lower()}{i}@example.com"
        
        # Acquisition date skewed toward 2024
        signup_day_offset = int(np.random.beta(1.5, 2.0) * total_days)
        signup_dt = start_date + timedelta(days=signup_day_offset)
        
        loc_idx = np.random.choice(len(cities), p=city_weights)
        city, state, country = cities[loc_idx]
        channel = np.random.choice(channels, p=channel_weights)
        
        # Repeat propensity (Pareto distribution)
        # Some customers are single-order buyers; top 20% order repeatedly
        purchase_propensity = np.random.pareto(a=2.5) + 0.1
        
        customers.append({
            "customer_id": cid,
            "first_name": fname,
            "last_name": lname,
            "email": email,
            "city": city,
            "state": state,
            "country": country,
            "acquisition_channel": channel,
            "signup_date": signup_dt.strftime("%Y-%m-%d"),
            "_propensity": purchase_propensity,
            "_signup_dt": signup_dt
        })
    df_customers = pd.DataFrame(customers)
    print(f"Generated {len(df_customers)} customer profiles.")

    # 3. Orders and Order Items
    orders = []
    order_items = []
    
    payment_methods = ["Credit Card", "Debit Card", "PayPal", "Apple Pay / Google Pay", "Net Banking"]
    payment_weights = [0.45, 0.20, 0.20, 0.10, 0.05]
    
    order_statuses = ["Delivered", "Delivered", "Delivered", "Delivered", "Shipped", "Processing", "Cancelled", "Returned"]
    order_status_weights = [0.82, 0.05, 0.03, 0.02, 0.03, 0.01, 0.02, 0.02]

    # Calculate probability distribution for customer purchase frequency
    propensities = df_customers["_propensity"].values
    propensities /= propensities.sum()

    order_counter = 1
    item_counter = 1

    prod_records = df_products.to_dict(orient="records")
    
    # We will simulate orders across the timeline with seasonal spikes in Q4 (Nov-Dec)
    print("Generating simulated orders & line items across 2024-2025...")
    
    for _ in range(num_orders):
        oid = f"ORD-{order_counter:06d}"
        order_counter += 1
        
        # Select customer weighted by propensity
        cust_idx = np.random.choice(len(df_customers), p=propensities)
        cust = df_customers.iloc[cust_idx]
        cust_signup = cust["_signup_dt"]
        
        # Order date must be on or after customer signup date
        available_days = (end_date - cust_signup).days
        if available_days <= 0:
            order_dt = cust_signup
        else:
            # Add seasonal weighting: holiday season (November - December) has 2.2x traffic
            random_offset = np.random.randint(0, available_days + 1)
            candidate_dt = cust_signup + timedelta(days=random_offset, hours=np.random.randint(8, 23), minutes=np.random.randint(0, 59))
            
            # Acceptance-rejection sampling for holiday seasonality
            month = candidate_dt.month
            season_multiplier = 2.2 if month in [11, 12] else (1.4 if month in [5, 6, 7] else 1.0)
            if np.random.uniform(0, 2.5) > season_multiplier:
                # Re-sample a closer date with higher seasonal probability
                if random.random() < 0.4:
                    # Target holiday season
                    year = random.choice([2024, 2025])
                    target_month = random.choice([11, 12])
                    day = random.randint(1, 28)
                    candidate_dt = datetime(year, target_month, day, random.randint(8, 22), random.randint(0, 59))
                    if candidate_dt < cust_signup:
                        candidate_dt = cust_signup + timedelta(days=random_offset)
            order_dt = candidate_dt

        # Order Status
        status = np.random.choice(order_statuses, p=order_status_weights)
        
        # Shipping Details
        ship_lag_days = random.randint(1, 4) if status in ["Delivered", "Shipped", "Returned"] else 0
        ship_dt = (order_dt + timedelta(days=ship_lag_days)).strftime("%Y-%m-%d") if ship_lag_days > 0 else ""
        shipping_cost = round(random.choice([0.0, 5.99, 9.99, 14.99]), 2) # 0.0 is free shipping threshold
        payment_method = np.random.choice(payment_methods, p=payment_weights)
        
        # Basket size (1 to 5 distinct items)
        basket_size = np.random.choice([1, 2, 3, 4, 5], p=[0.55, 0.25, 0.12, 0.05, 0.03])
        chosen_prods = random.sample(prod_records, basket_size)
        
        order_total_revenue = 0.0
        order_total_cogs = 0.0
        order_total_discount = 0.0
        
        for p in chosen_prods:
            qty = np.random.choice([1, 2, 3, 4], p=[0.78, 0.15, 0.05, 0.02])
            unit_price = p["unit_price"]
            unit_cost = p["unit_cost"]
            
            # Apply dynamic discount depending on seasonality / standard discount
            disc_rate = p["standard_discount_rate"]
            if order_dt.month in [11, 12] and random.random() < 0.6:
                disc_rate = min(0.35, disc_rate + 0.10)
            
            discount_amount = round(unit_price * qty * disc_rate, 2)
            line_revenue = round((unit_price * qty) - discount_amount, 2)
            line_cogs = round(unit_cost * qty, 2)
            line_gross_profit = round(line_revenue - line_cogs, 2)
            
            order_total_revenue += line_revenue
            order_total_cogs += line_cogs
            order_total_discount += discount_amount
            
            order_items.append({
                "order_item_id": f"ITEM-{item_counter:07d}",
                "order_id": oid,
                "product_id": p["product_id"],
                "product_name": p["product_name"],
                "category": p["category"],
                "sub_category": p["sub_category"],
                "quantity": qty,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "discount_applied": discount_amount,
                "gross_revenue": round(unit_price * qty, 2),
                "net_revenue": line_revenue,
                "cogs": line_cogs,
                "gross_profit": line_gross_profit,
                "profit_margin_pct": round((line_gross_profit / line_revenue) * 100, 2) if line_revenue > 0 else 0.0
            })
            item_counter += 1

        orders.append({
            "order_id": oid,
            "customer_id": cust["customer_id"],
            "order_date": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "shipping_date": ship_dt,
            "order_status": status,
            "shipping_cost": shipping_cost,
            "payment_method": payment_method,
            "total_items": basket_size,
            "order_gross_amount": round(order_total_revenue + order_total_discount, 2),
            "order_discount_amount": round(order_total_discount, 2),
            "order_net_revenue": round(order_total_revenue, 2),
            "order_cogs": round(order_total_cogs, 2),
            "order_gross_profit": round(order_total_revenue - order_total_cogs, 2)
        })

    df_orders = pd.DataFrame(orders)
    df_order_items = pd.DataFrame(order_items)
    
    # Drop temporary customer columns
    df_customers_clean = df_customers.drop(columns=["_propensity", "_signup_dt"])
    
    # Create single denormalized analytical table for rapid exploration
    df_analytical = df_order_items.merge(
        df_orders[["order_id", "customer_id", "order_date", "shipping_date", "order_status", "shipping_cost", "payment_method"]],
        on="order_id",
        how="inner"
    ).merge(
        df_customers_clean[["customer_id", "city", "state", "country", "acquisition_channel", "signup_date"]],
        on="customer_id",
        how="inner"
    )

    # Save to disk
    df_products.to_csv(os.path.join(output_dir, "products.csv"), index=False)
    df_customers_clean.to_csv(os.path.join(output_dir, "customers.csv"), index=False)
    df_orders.to_csv(os.path.join(output_dir, "orders.csv"), index=False)
    df_order_items.to_csv(os.path.join(output_dir, "order_items.csv"), index=False)
    df_analytical.to_csv(os.path.join(output_dir, "ecom_analytics_raw.csv"), index=False)

    print("\nDataset Generation Complete:")
    print(f" -> Customers:   {len(df_customers_clean):,} records in {os.path.join(output_dir, 'customers.csv')}")
    print(f" -> Products:    {len(df_products):,} records in {os.path.join(output_dir, 'products.csv')}")
    print(f" -> Orders:      {len(df_orders):,} records in {os.path.join(output_dir, 'orders.csv')}")
    print(f" -> Order Items: {len(df_order_items):,} records in {os.path.join(output_dir, 'order_items.csv')}")
    print(f" -> Analytical:  {len(df_analytical):,} records in {os.path.join(output_dir, 'ecom_analytics_raw.csv')}")

if __name__ == "__main__":
    generate_ecommerce_data()
