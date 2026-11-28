# Power BI DAX Measures & Business Intelligence Calculations

This repository contains the complete production DAX measures library used in the **E-Commerce Executive & Customer Analytics Power BI Dashboard**.

---

## 1. Core Financial & Revenue Measures

### Total Net Revenue
```dax
Total Net Revenue = 
CALCULATE(
    SUM(fact_order_items[net_revenue]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Total Gross Revenue (GMV)
```dax
Total GMV = 
CALCULATE(
    SUM(fact_order_items[gross_revenue]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Total Discount Amount
```dax
Total Discounts = 
CALCULATE(
    SUM(fact_order_items[discount_applied]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Effective Discount Depth %
```dax
Discount Depth % = 
DIVIDE([Total Discounts], [Total GMV], 0)
```

---

## 2. Profitability & Unit Economics

### Total COGS (Cost of Goods Sold)
```dax
Total COGS = 
CALCULATE(
    SUM(fact_order_items[cogs]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Total Gross Profit
```dax
Total Gross Profit = [Total Net Revenue] - [Total COGS]
```

### Gross Profit Margin %
```dax
Gross Profit Margin % = 
DIVIDE([Total Gross Profit], [Total Net Revenue], 0)
```

---

## 3. Order & Transaction Efficiency

### Total Completed Orders
```dax
Total Completed Orders = 
CALCULATE(
    DISTINCTCOUNT(fact_orders[order_id]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE([Total Net Revenue], [Total Completed Orders], 0)
```

### Units Per Transaction (UPT)
```dax
Units Per Transaction = 
DIVIDE(
    CALCULATE(SUM(fact_order_items[quantity]), fact_orders[order_status] <> "Cancelled"),
    [Total Completed Orders],
    0
)
```

---

## 4. Time Intelligence & Growth Calculations

### Prior Month Net Revenue (MoM Base)
```dax
Revenue Prior Month = 
CALCULATE(
    [Total Net Revenue],
    DATEADD('dim_date'[Date], -1, MONTH)
)
```

### Month-over-Month (MoM) Revenue Growth %
```dax
MoM Revenue Growth % = 
DIVIDE(
    [Total Net Revenue] - [Revenue Prior Month],
    [Revenue Prior Month],
    0
)
```

### Year-to-Date (YTD) Net Revenue
```dax
Revenue YTD = 
TOTALYTD(
    [Total Net Revenue],
    'dim_date'[Date]
)
```

### Year-over-Year (YoY) Revenue Growth %
```dax
Revenue YoY Growth % = 
VAR PriorYearRevenue = 
    CALCULATE(
        [Total Net Revenue],
        SAMEPERIODLASTYEAR('dim_date'[Date])
    )
RETURN
    DIVIDE([Total Net Revenue] - PriorYearRevenue, PriorYearRevenue, 0)
```

### Rolling 3-Month Net Revenue
```dax
Revenue Rolling 3M = 
CALCULATE(
    [Total Net Revenue],
    DATESINPERIOD('dim_date'[Date], LASTDATE('dim_date'[Date]), -3, MONTH)
)
```

---

## 5. Customer Analytics, Retention & Lifetime Value (LTV)

### Total Active Customers
```dax
Active Transacting Customers = 
CALCULATE(
    DISTINCTCOUNT(fact_orders[customer_id]),
    fact_orders[order_status] <> "Cancelled"
)
```

### Repeat Customer Count
```dax
Repeat Customer Count = 
COUNTROWS(
    FILTER(
        VALUES(dim_customers[customer_id]),
        CALCULATE([Total Completed Orders]) > 1
    )
)
```

### Repeat Purchase Rate %
```dax
Repeat Purchase Rate % = 
DIVIDE([Repeat Customer Count], [Active Transacting Customers], 0)
```

### Historical Customer Lifetime Value (CLV)
```dax
Historical CLV = 
DIVIDE([Total Net Revenue], [Active Transacting Customers], 0)
```

---

## 6. Dynamic RFM Segmentation DAX Engine

### Dynamic Recency Days
```dax
Customer Recency Days = 
VAR MaxOrderDate = CALCULATE(MAX(fact_orders[order_date]), ALL(fact_orders))
VAR LastCustOrder = MAX(fact_orders[order_date])
RETURN
    DATEDIFF(LastCustOrder, MaxOrderDate, DAY)
```

### Customer RFM Segment Tag
```dax
Customer RFM Segment = 
VAR R_Score = 
    SWITCH(
        TRUE(),
        [Customer Recency Days] <= 30, 5,
        [Customer Recency Days] <= 60, 4,
        [Customer Recency Days] <= 120, 3,
        [Customer Recency Days] <= 240, 2,
        1
    )
VAR F_Score = 
    SWITCH(
        TRUE(),
        [Total Completed Orders] >= 10, 5,
        [Total Completed Orders] >= 5, 4,
        [Total Completed Orders] >= 3, 3,
        [Total Completed Orders] >= 2, 2,
        1
    )
VAR M_Score = 
    SWITCH(
        TRUE(),
        [Total Net Revenue] >= 5000, 5,
        [Total Net Revenue] >= 2500, 4,
        [Total Net Revenue] >= 1000, 3,
        [Total Net Revenue] >= 400, 2,
        1
    )
RETURN
    SWITCH(
        TRUE(),
        R_Score >= 4 && F_Score >= 4 && M_Score >= 4, "Champions",
        R_Score >= 3 && F_Score >= 3 && M_Score >= 3, "Loyal Customers",
        R_Score >= 4 && F_Score < 3, "Potential Loyalists",
        R_Score >= 3 && M_Score >= 3, "Promising High-Spenders",
        R_Score = 2 && F_Score >= 3, "At-Risk Value Customers",
        R_Score <= 2 && F_Score >= 4, "Can't Lose Them",
        R_Score = 2 && F_Score <= 2, "Hibernating",
        R_Score = 1 && F_Score = 1, "Lost / Churned",
        "Needs Attention"
    )
```
