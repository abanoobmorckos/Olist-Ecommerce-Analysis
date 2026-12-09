-- (g) Repeat-purchase rate: how many delivered orders each customer (customer_unique_id) placed.
WITH per_customer AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS orders
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE WHEN orders >= 4 THEN '4+' ELSE CAST(orders AS TEXT) END AS orders_per_customer,
    COUNT(*)                                                      AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)            AS customers_pct
FROM per_customer
GROUP BY orders_per_customer
ORDER BY orders_per_customer;
