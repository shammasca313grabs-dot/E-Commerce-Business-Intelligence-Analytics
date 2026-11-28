# Power BI Dimensional Data Model Architecture (Star Schema)

This document specifies the relational data model design, schema relationships, cardinalities, and filter direction for the **E-Commerce Business Intelligence & Customer Analytics** solution.

---

## 1. Dimensional Architecture Diagram (Star Schema)

```
       +-----------------------+              +-----------------------+
       |     dim_customers     |              |     dim_products      |
       +-----------------------+              +-----------------------+
       | PK  customer_id       |              | PK  product_id        |
       |     first_name        |              |     product_name      |
       |     last_name         |              |     category          |
       |     email             |              |     sub_category      |
       |     city, state       |              |     unit_cost         |
       |     country           |              |     unit_price        |
       |     acq_channel       |              +-----------+-----------+
       +-----------+-----------+                          |
                   | 1                                    | 1
                   |                                      |
                   | *                                    | *
       +-----------v-----------+              +-----------v-----------+
       |      fact_orders      | 1          * |    fact_order_items   |
       +-----------------------+--------------+-----------------------+
       | PK  order_id          |              | PK  order_item_id     |
       | FK  customer_id       |              | FK  order_id          |
       |     order_date        |              | FK  product_id        |
       |     shipping_date     |              |     quantity          |
       |     order_status      |              |     unit_price        |
       |     shipping_cost     |              |     discount_applied  |
       |     payment_method    |              |     net_revenue       |
       |     order_net_revenue |              |     cogs              |
       |     order_gross_profit|              |     gross_profit      |
       +-----------^-----------+              +-----------------------+
                   | *
                   |
                   | 1
       +-----------+-----------+
       |       dim_date        |
       +-----------------------+
       | PK  Date              |
       |     Year, Month, Day  |
       |     Year-Month (Str)  |
       |     Quarter           |
       |     DayOfWeek         |
       +-----------------------+
```

---

## 2. Table Cardinalities & Cross-Filtering

| From Table | To Table | Join Keys | Cardinality | Cross-Filter Direction |
| :--- | :--- | :--- | :--- | :--- |
| `dim_customers` | `fact_orders` | `customer_id` = `customer_id` | 1-to-Many (`1:*`) | Single (`dim` filters `fact`) |
| `dim_products` | `fact_order_items` | `product_id` = `product_id` | 1-to-Many (`1:*`) | Single (`dim` filters `fact`) |
| `fact_orders` | `fact_order_items` | `order_id` = `order_id` | 1-to-Many (`1:*`) | Both (Order attributes filter items) |
| `dim_date` | `fact_orders` | `Date` = `order_date` (Date) | 1-to-Many (`1:*`) | Single (`dim_date` filters `fact_orders`) |

---

## 3. Dedicated Date Dimension (dim_date) DAX Generation
In Power BI Desktop, click **Modeling** > **New Table** and paste:

```dax
dim_date = 
ADDCOLUMNS(
    CALENDAR(DATE(2024, 1, 1), DATE(2025, 12, 31)),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month Name", FORMAT([Date], "MMMM"),
    "Month Short", FORMAT([Date], "MMM"),
    "Year-Month", FORMAT([Date], "YYYY-MM"),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "Day of Week", FORMAT([Date], "dddd"),
    "Day Number of Week", WEEKDAY([Date], 2)
)
```

---

## 4. Power BI Dashboard Layout & Visual Pages

### Page 1: Executive KPI & Sales Overview
- **Header KPI Cards:** Total Net Revenue (\$11.11M), Gross Profit (\$3.53M), Gross Margin (31.8%), Total Orders (27,431), AOV (\$404.97).
- **Line & Clustered Column Chart:** Monthly Net Revenue vs Gross Profit with MoM % growth line.
- **Bar Chart:** Revenue contribution by Product Category.
- **Donut Chart:** Acquisition Channel revenue split.
- **Slicers:** Date Range, Product Category, Payment Method, Order Status.

### Page 2: Customer Analytics & RFM Segmentation
- **Scatter Plot:** Recency (Days) vs Monetary Spend (\$) by Segment with bubble size as Frequency.
- **Decomposition Tree:** Revenue decomposition by Customer Segment -> Acquisition Channel -> Category.
- **Segment Matrix Table:** Segment name, Customer count, Share %, Average Spend, Recommended Action, Preferred Campaign Channel.
- **Slicers:** RFM Segment filter, State/City geo filter.

### Page 3: Cohort Retention Dynamics
- **Matrix Heatmap:** Cohort Month vs Lifecycle Month (M0 to M12) formatted with conditional color gradient.
- **Line Chart:** Average Customer Retention Decay curve and Cumulative LTV expansion curve.
- **Card:** Overall Repeat Purchase Rate (79.45%).

### Page 4: Product Merchandising & Profitability
- **Scatter/Bubble Plot:** Category Net Revenue vs Gross Margin % with bubble size as Gross Profit.
- **Table / Matrix:** Top 20 Best-Selling Products by Revenue and Gross Margin %.
- **Co-Purchase Analysis:** Top Cross-Selling Subcategory Pairs.
