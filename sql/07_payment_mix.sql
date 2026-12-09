-- (f) Payment method mix for delivered orders.
-- An order can be paid with several methods, so shares are based on payment value.
SELECT
    p.payment_type,
    COUNT(DISTINCT p.order_id)                                           AS orders,
    ROUND(SUM(p.payment_value), 2)                                       AS payment_value,
    ROUND(100.0 * SUM(p.payment_value) / SUM(SUM(p.payment_value)) OVER (), 1) AS value_share_pct,
    ROUND(AVG(p.payment_value), 2)                                       AS avg_payment,
    ROUND(AVG(p.payment_installments), 1)                                AS avg_installments
FROM order_payments AS p
JOIN orders AS o ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
  AND p.payment_type <> 'not_defined'
GROUP BY p.payment_type
ORDER BY payment_value DESC;
