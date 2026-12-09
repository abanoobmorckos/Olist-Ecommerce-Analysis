-- (e) How delivery delay relates to the review score.
-- days_vs_estimate = delivery date - estimated date (negative = early).
-- An order can have several reviews, so scores are averaged per order first.
WITH order_review AS (
    SELECT order_id, AVG(review_score) AS score
    FROM order_reviews
    GROUP BY order_id
),
delays AS (
    SELECT
        r.score,
        julianday(date(o.order_delivered_customer_date))
          - julianday(date(o.order_estimated_delivery_date)) AS days_vs_estimate
    FROM orders AS o
    JOIN order_review AS r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
),
bucketed AS (
    SELECT
        score,
        CASE
            WHEN days_vs_estimate <= -7 THEN '1. 7+ days early'
            WHEN days_vs_estimate <=  0 THEN '2. On time (0-6 days early)'
            WHEN days_vs_estimate <=  3 THEN '3. 1-3 days late'
            WHEN days_vs_estimate <=  7 THEN '4. 4-7 days late'
            WHEN days_vs_estimate <= 14 THEN '5. 8-14 days late'
            ELSE                             '6. 15+ days late'
        END AS delivery_bucket
    FROM delays
)
SELECT
    delivery_bucket,
    COUNT(*)                                                  AS orders,
    ROUND(AVG(score), 2)                                      AS avg_review_score,
    ROUND(100.0 * AVG(CASE WHEN score <= 2 THEN 1 ELSE 0 END), 1) AS low_score_pct
FROM bucketed
GROUP BY delivery_bucket
ORDER BY delivery_bucket;
