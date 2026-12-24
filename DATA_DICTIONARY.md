# Data Dictionary

## fact_orders

| Field | Type | Description |
|---|---|---|
| order_id | identifier | Unique marketplace order |
| customer_key | identifier | Unique customer identifier |
| purchase_date | date | Normalized order purchase date |
| purchase_month | text | YYYY-MM order month |
| product_revenue | number | Sum of item prices for the order |
| freight_value | number | Sum of item freight values |
| gross_revenue | number | Product revenue plus freight |
| delivery_days | number | Calendar days from purchase to customer delivery |
| delivery_vs_estimate_days | number | Delivered date minus estimated date; positive is late |
| delivery_category | category | Early, on time, 1-3 days late, 4+ days late, or not delivered |
| is_delivered | boolean | Whether customer delivery timestamp exists |
| is_late | boolean | Whether delivery was later than estimate |
| review_score | number | Average review score for the order |

## fact_order_items

| Field | Type | Description |
|---|---|---|
| order_id | identifier | Parent order |
| order_item_id | identifier | Item sequence within the order |
| product_id | identifier | Product |
| seller_id | identifier | Seller |
| line_revenue | number | Item price |
| line_freight | number | Item freight charge |
| product_category_name_english | category | English product category |

## rfm_customer

| Field | Type | Description |
|---|---|---|
| recency | number | Days since latest purchase |
| frequency | number | Distinct orders |
| monetary | number | Product revenue |
| r_score | number | Recency score from 1 to 5 |
| f_score | number | Frequency score from 1 to 5 |
| m_score | number | Monetary score from 1 to 5 |
| rfm_score | text | Combined RFM score |
| segment | category | Customer segment |

## cohort_retention

| Field | Type | Description |
|---|---|---|
| cohort_month | text | First purchase month |
| cohort_index | number | Months since first purchase |
| active_customers | number | Distinct customers active in the month |
| cohort_size | number | Distinct customers in the first month |
| retention_rate | number | Active customers divided by cohort size |
