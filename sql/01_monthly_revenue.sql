-- (a) Monthly revenue, orders and month-over-month growth.
-- Revenue = item price + freight of delivered orders.
-- Window: Jan 2017 - Aug 2018 (complete months; 2016 and Sep-Oct 2018 are too sparse).
WITH monthly AS (
    SELECT
        strftime('%Y-%m', o.order_purchase_timestamp) AS month,
        COUNT(DISTINCT o.order_id)                    AS orders,
        SUM(oi.price + oi.freight_value)              AS revenue
    FROM orders AS o
    JOIN order_items AS oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp >= '2017-01-01'
      AND o.order_purchase_timestamp <  '2018-09-01'
    GROUP BY month
)
SELECT
    month,
    orders,
    ROUND(revenue, 2)          AS revenue,
    ROUND(revenue / orders, 2) AS avg_order_value,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / LAG(revenue) OVER (ORDER BY month), 1) AS revenue_growth_pct
FROM monthly
ORDER BY month;
