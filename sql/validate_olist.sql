-- Run after loading the fact and dimension CSVs into MySQL.

SELECT
    COUNT(*) AS order_count,
    SUM(product_revenue) AS product_revenue,
    AVG(product_revenue) AS average_order_revenue
FROM fact_orders;

SELECT
    purchase_month,
    COUNT(*) AS orders,
    SUM(product_revenue) AS product_revenue,
    SUM(product_revenue) / COUNT(*) AS aov
FROM fact_orders
GROUP BY purchase_month
ORDER BY purchase_month;

SELECT
    delivery_category,
    COUNT(*) AS orders,
    AVG(review_score) AS average_review_score
FROM fact_orders
WHERE is_delivered = 1
GROUP BY delivery_category
ORDER BY orders DESC;
