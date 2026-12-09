-- (c2) RFM segmentation of customers with delivered orders.
-- Recency and Monetary are scored 1-5 with NTILE(5) (5 = most recent / highest spend).
-- Frequency uses the real order count: about 97% of customers ordered once,
-- so NTILE on frequency would split identical values at random.
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp,
        SUM(oi.price + oi.freight_value) AS order_value
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    JOIN order_items AS oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id, o.order_id, o.order_purchase_timestamp
),
rfm AS (
    SELECT
        customer_unique_id,
        julianday((SELECT MAX(order_purchase_timestamp) FROM customer_orders))
          - julianday(MAX(order_purchase_timestamp)) AS recency_days,
        COUNT(*)                                     AS frequency,
        SUM(order_value)                             AS monetary
    FROM customer_orders
    GROUP BY customer_unique_id
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score
    FROM rfm
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN frequency >= 2 AND r_score >= 3   THEN 'Loyal (repeat, recent)'
            WHEN frequency >= 2                    THEN 'Repeat, lapsing'
            WHEN r_score >= 4 AND m_score >= 4     THEN 'New high-value'
            WHEN r_score >= 4                      THEN 'New low-value'
            WHEN r_score <= 2 AND m_score >= 4     THEN 'High-value at risk'
            WHEN r_score <= 2                      THEN 'Hibernating'
            ELSE 'Need attention'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                              AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)    AS customers_pct,
    ROUND(AVG(recency_days), 0)                           AS avg_recency_days,
    ROUND(AVG(frequency), 2)                              AS avg_orders,
    ROUND(AVG(monetary), 2)                               AS avg_spent,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_pct
FROM segmented
GROUP BY segment
ORDER BY revenue_pct DESC;
