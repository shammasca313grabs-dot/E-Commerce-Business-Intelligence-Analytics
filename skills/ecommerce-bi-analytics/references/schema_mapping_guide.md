# E-Commerce Schema Mapping Guide

Use this reference when adapting raw exports from common e-commerce platforms for `scripts/analyze_ecommerce.py`.

## 1. Platform Column Presets

| Logical Field | Generic BI | Shopify Orders CSV | WooCommerce Export | Stripe Payments CSV |
| :--- | :--- | :--- | :--- | :--- |
| **Order ID** | `order_id` | `Name` (e.g., `#1001`) | `Order ID` | `id` or `PaymentIntent ID` |
| **Customer ID** | `customer_id`, `email` | `Email` | `Customer Email` / `Billing Email` | `Customer Email` / `Customer ID` |
| **Order Date** | `order_date`, `created_at` | `Created at` | `Order Date` | `Created date (UTC)` |
| **Net Revenue** | `net_revenue`, `total_amount` | `Total` (or `Subtotal`) | `Order Total` | `Amount` (check cents vs dollars!) |
| **Quantity** | `quantity`, `qty` | `Lineitem quantity` | `Quantity` | `1` (order-level) |
| **Unit Cost / COGS** | `unit_cost`, `cogs` | *(Usually absent — map from product catalog)* | *(Optional Cost of Goods plugin)* | *(Absent)* |
| **Category** | `category`, `sub_category` | `Lineitem name` (product fallback) | `Category` | `Description` |
| **Order Status** | `order_status`, `status` | `Financial Status` (`paid`, `refunded`, `voided`) | `Status` (`completed`, `cancelled`, `refunded`) | `Status` (`Succeeded`, `Refunded`, `Failed`) |

## 2. Multi-Table Handling (Shopify Line-Item Exports)
Shopify exports one row per line item where `Total`, `Discount Amount`, and `Shipping` appear **only on the first row of each order**.
- When passing a Shopify CSV directly:
  - Pass `--amount-col "Lineitem price"` with `--qty-col "Lineitem quantity"` for accurate line-item revenue, **OR** deduplicate by `order_id` when using order-level `Total`.
  - Our script `scripts/analyze_ecommerce.py` handles order-level vs line-item-level aggregation cleanly when mapped properly.

## 3. Currency & Units Check
- **Stripe CSVs** sometimes export `Amount` in **cents** (e.g. `4999` instead of `49.99`). Always verify the first 5 rows before running and scale by `0.01` if needed.
- **Mixed Currencies:** Filter to a single currency or convert to a base reporting currency before computing Monetary ($M$) scores and AOV.
