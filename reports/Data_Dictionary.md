# E-Commerce Data Dictionary & Schema Documentation

This document provides complete column-level definitions, data types, business calculation logic, and constraints for all relational and analytical tables.

---

## 1. Relational Database Tables

### Table: `dim_customers`
Primary dimension table storing customer profile and acquisition metadata.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `customer_id` | TEXT / VARCHAR(20) | Primary Key | Unique customer identifier (e.g., `CUST-00001`) |
| `first_name` | TEXT / VARCHAR(100) | NOT NULL | Customer first name |
| `last_name` | TEXT / VARCHAR(100) | NOT NULL | Customer surname |
| `email` | TEXT / VARCHAR(255) | UNIQUE | Customer primary email address |
| `city` | TEXT / VARCHAR(100) | NOT NULL | Customer city location |
| `state` | TEXT / VARCHAR(50) | NOT NULL | State or province abbreviation |
| `country` | TEXT / VARCHAR(50) | NOT NULL | Country code or name (e.g., USA, Canada, UK) |
| `acquisition_channel` | TEXT / VARCHAR(100) | NOT NULL | Channel through which user signed up (Organic, Paid Social, etc.) |
| `signup_date` | DATE | NOT NULL | Initial account creation timestamp |

---

### Table: `dim_products`
Product catalog dimension table detailing pricing and margin parameters.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `product_id` | TEXT / VARCHAR(20) | Primary Key | Unique product SKU identifier (e.g., `PROD-0001`) |
| `product_name` | TEXT / VARCHAR(255) | NOT NULL | Descriptive product title |
| `category` | TEXT / VARCHAR(100) | NOT NULL | Top-level product category (Electronics, Apparel, etc.) |
| `sub_category` | TEXT / VARCHAR(100) | NOT NULL | Granular product sub-category (Smartphones, Footwear, etc.) |
| `unit_cost` | REAL / NUMERIC(10,2) | >= 0 | Procurement/manufacturing cost per unit |
| `unit_price` | REAL / NUMERIC(10,2) | >= unit_cost | Standard retail selling price per unit |
| `standard_discount_rate` | REAL / NUMERIC(4,2) | 0.0 to 1.0 | Baseline promotional discount rate |

---

### Table: `fact_orders`
Header-level transaction fact table capturing order status and payment terms.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `order_id` | TEXT / VARCHAR(20) | Primary Key | Unique order identifier (e.g., `ORD-000001`) |
| `customer_id` | TEXT / VARCHAR(20) | Foreign Key -> `dim_customers` | Customer reference who placed the order |
| `order_date` | DATETIME | NOT NULL | Order transaction timestamp |
| `shipping_date` | DATE | Nullable | Date order was dispatched |
| `order_status` | TEXT / VARCHAR(50) | NOT NULL | Status: Delivered, Shipped, Processing, Cancelled, Returned |
| `shipping_cost` | REAL / NUMERIC(10,2) | >= 0 | Shipping fees charged to customer |
| `payment_method` | TEXT / VARCHAR(50) | NOT NULL | Credit Card, PayPal, Debit Card, Apple/Google Pay, Net Banking |
| `total_items` | INTEGER | > 0 | Total number of line items in order |
| `order_gross_amount` | REAL / NUMERIC(12,2) | >= 0 | Gross merchandise value prior to discounts |
| `order_discount_amount`| REAL / NUMERIC(12,2)| >= 0 | Total promotional discounts applied to order |
| `order_net_revenue` | REAL / NUMERIC(12,2) | >= 0 | Realized revenue = Gross Amount - Discounts |
| `order_cogs` | REAL / NUMERIC(12,2) | >= 0 | Total cost of goods sold for all items in order |
| `order_gross_profit` | REAL / NUMERIC(12,2) | Realized | Realized profit = Net Revenue - COGS |

---

### Table: `fact_order_items`
Granular line-item fact table capturing item-level volumes, discounts, and margins.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `order_item_id` | TEXT / VARCHAR(20) | Primary Key | Unique line-item ID (e.g., `ITEM-0000001`) |
| `order_id` | TEXT / VARCHAR(20) | Foreign Key -> `fact_orders` | Order header reference |
| `product_id` | TEXT / VARCHAR(20) | Foreign Key -> `dim_products`| Product SKU reference |
| `quantity` | INTEGER | > 0 | Quantity purchased |
| `unit_price` | REAL / NUMERIC(10,2) | NOT NULL | Unit list price |
| `unit_cost` | REAL / NUMERIC(10,2) | NOT NULL | Unit base cost |
| `discount_applied` | REAL / NUMERIC(10,2) | >= 0 | Total discount amount on this line item |
| `gross_revenue` | REAL / NUMERIC(12,2) | = unit_price * qty | Line item gross revenue |
| `net_revenue` | REAL / NUMERIC(12,2) | = gross_revenue - discount | Line item net revenue |
| `cogs` | REAL / NUMERIC(12,2) | = unit_cost * qty | Line item total cost |
| `gross_profit` | REAL / NUMERIC(12,2) | = net_revenue - cogs | Line item gross margin |
| `profit_margin_pct` | REAL / NUMERIC(6,2) | % | (Gross Profit / Net Revenue) * 100 |

---

## 2. Processed Analytical Tables

### Table: `rfm_customer_segments.csv`
Enriched customer segmentation table for campaign execution.

| Column Name | Description |
| :--- | :--- |
| `customer_id` | Unique customer identifier |
| `recency_days` | Number of days between analysis date and customer's last order |
| `frequency` | Total distinct completed orders placed by customer |
| `monetary_value` | Total realized net revenue generated by customer across all orders |
| `customer_profit` | Total cumulative gross profit realized from customer |
| `customer_margin_pct` | Customer-level gross margin % |
| `r_score` | Recency quintile rank (1 = Least recent, 5 = Most recent) |
| `f_score` | Frequency quintile rank (1 = Single purchase, 5 = Highest volume) |
| `m_score` | Monetary quintile rank (1 = Lowest spend, 5 = Highest spend) |
| `rfm_code` | Concatenated 3-digit score (e.g., `555`, `455`, `111`) |
| `rfm_score` | Arithmetic mean of (R + F + M) / 3.0 |
| `customer_segment` | Strategic segment classification (Champions, At-Risk, etc.) |
| `recommended_action` | Actionable business guidance for customer engagement |
| `campaign_channel` | Best marketing channel (VIP Concierge, SMS, Retargeting) |
| `incentive_type` | Recommended promotional incentive |
