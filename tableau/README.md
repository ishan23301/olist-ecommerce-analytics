# Tableau Dashboard Build Guide

## Recommended Tableau Desktop setup

Use Tableau Desktop for macOS. Tableau Public can also host the final dashboards, but Tableau Public files cannot contain private or locally restricted data.

## Data connections

Primary fact table:
- `../data/processed/fact_orders.csv`

Supporting tables:
- `dim_customer.csv`
- `dim_product.csv`
- `dim_seller.csv`
- `dim_date.csv`
- `fact_order_items.csv`
- `rfm_customer.csv`
- `cohort_retention.csv`
- `monthly_kpis.csv`
- `category_performance.csv`
- `seller_performance.csv`
- `geo_state.csv`

## Relationships

- `fact_orders[customer_key]` -> `dim_customer[customer_key]`
- `fact_orders[purchase_date]` -> `dim_date[date]`
- `fact_order_items[customer_unique_id]` -> `dim_customer[customer_key]`
- `fact_order_items[product_id]` -> `dim_product[product_id]`
- `fact_order_items[seller_id]` -> `dim_seller[seller_id]`

Use relationships rather than materialized joins where possible. Tableau will create join-like query behavior based on the dashboard view.

## Dashboard 1: Executive Summary

Headline KPIs:
- Total orders
- Product revenue
- Average order value
- Repeat-purchase rate
- Late-delivery rate
- Average review score

Charts:
- Revenue and AOV trend by month
- Revenue by top 10 categories
- Revenue and average review score by customer state
- Delivery-status distribution

Filters:
- Purchase month
- Customer state
- Order status
- Category

## Dashboard 2: Customer Analytics

- RFM segment mix
- Recency vs frequency scatter plot
- Cohort retention heatmap
- Repeat-customer state view
- Customer ranking table

Fields:
- `rfm_customer.segment`
- `rfm_customer.recency`
- `rfm_customer.frequency`
- `rfm_customer.monetary`
- `cohort_retention.cohort_month`
- `cohort_retention.cohort_index`
- `cohort_retention.retention_rate`

## Dashboard 3: Logistics

- Late-delivery rate by state
- Average review score by delivery delay category
- Scatter plot of delivery delay vs review score
- State-level revenue and logistics map
- Seller-level delivery performance table

Use `delivery_category` and `delivery_vs_estimate_days` from `fact_orders.csv`.

## Dashboard 4: Product and Seller

- Revenue and units by category
- Revenue vs average review score scatter
- Top sellers by revenue
- Top categories and sellers with ranking filters

## Dashboard 5: Recommendations

Place findings and decisions directly on the dashboard:
- Investigate state and category combinations with high late-delivery rates.
- Prioritize customer segments with high monetary value and declining recency.
- Review sellers with high volume and low review scores.
- Compare high-performing cohorts with low-performing cohorts.

## Calculated fields

```tableau
Revenue = SUM([product_revenue])
```

```tableau
AOV = SUM([product_revenue]) / COUNTD([order_id])
```

```tableau
Late Delivery Rate =
SUM(IF [delivery_vs_estimate_days] > 0 THEN 1 ELSE 0 END)
/ COUNT([order_id])
```

```tableau
Repeat Customer =
IF COUNTD([order_id]) > 1 THEN "Repeat" ELSE "One-time" END
```

## Publication checklist

- Add source and methodology text.
- Add a “Last refreshed” date.
- Confirm that every chart has a title and meaningful tooltip.
- Avoid displaying Brazilian state names without plain-language context.
- Export a PDF or screenshot for the GitHub repository.
- Publish to Tableau Public and add the public link to `README.md`.
