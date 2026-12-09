-- (d) Delivery performance by customer state (delivered orders with a delivery date).
-- Late = delivered after the estimated delivery date (calendar day).
WITH deliveries AS (
    SELECT
        c.customer_state AS state,
        julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) AS delivery_days,
        CASE WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date)
             THEN 1 ELSE 0 END AS is_late
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    state,
    COUNT(*)                          AS orders,
    ROUND(AVG(delivery_days), 1)      AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 1)    AS late_pct
FROM deliveries
GROUP BY state
UNION ALL
SELECT 'ALL', COUNT(*), ROUND(AVG(delivery_days), 1), ROUND(100.0 * AVG(is_late), 1)
FROM deliveries
ORDER BY late_pct DESC;
