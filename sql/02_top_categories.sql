-- (b) Top 10 product categories by revenue (item price, delivered orders), English names.
-- share_pct is the category's share of total revenue across ALL categories.
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
    COUNT(DISTINCT o.order_id)                                                     AS orders,
    ROUND(SUM(oi.price), 2)                                                        AS revenue,
    ROUND(100.0 * SUM(oi.price) / SUM(SUM(oi.price)) OVER (), 1)                   AS share_pct,
    ROUND(AVG(oi.price), 2)                                                        AS avg_item_price
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS p ON p.product_id = oi.product_id
LEFT JOIN category_translation AS t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;
