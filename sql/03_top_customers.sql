-- (c1) Top 10 customers by total spend (price + freight, delivered orders).
-- customer_unique_id identifies a person; customer_id changes with every order.
SELECT
    c.customer_unique_id,
    c.customer_state,
    COUNT(DISTINCT o.order_id)                  AS orders,
    ROUND(SUM(oi.price + oi.freight_value), 2)  AS total_spent,
    MAX(date(o.order_purchase_timestamp))       AS last_purchase
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id, c.customer_state
ORDER BY total_spent DESC
LIMIT 10;
