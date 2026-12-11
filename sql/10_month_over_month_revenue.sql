-- 10 — Month-over-month revenue change (SUBQUERY IN FROM).
-- The pattern to learn: a subquery in FROM is a derived table — a
-- query used as if it were a table. Here the same monthly-revenue
-- subquery appears twice, once as "this month" and once joined back
-- to itself as "last month" (month shifted back by one with date()).
-- January has no previous month, so its change is NULL, not zero.
WITH RECURSIVE bounds AS (
    SELECT MIN(strftime('%Y-%m', order_date)) AS first_month,
           MAX(strftime('%Y-%m', order_date)) AS last_month
    FROM orders
),
spine(month) AS (
    SELECT first_month FROM bounds WHERE first_month IS NOT NULL
    UNION ALL
    SELECT strftime('%Y-%m', date(month || '-01', '+1 month'))
    FROM spine, bounds WHERE month < bounds.last_month
),
monthly AS (
    SELECT s.month,
           COALESCE(SUM(oi.quantity * oi.unit_price_at_sale), 0) AS revenue_pkr
    FROM spine AS s
    LEFT JOIN orders AS o ON strftime('%Y-%m', o.order_date) = s.month
    LEFT JOIN order_items AS oi ON oi.order_id = o.order_id
    GROUP BY s.month
),
with_prev AS (
    SELECT month, revenue_pkr,
           LAG(revenue_pkr) OVER (ORDER BY month) AS prev_month_revenue_pkr
    FROM monthly
)
SELECT month, revenue_pkr, prev_month_revenue_pkr,
       revenue_pkr - prev_month_revenue_pkr AS change_pkr,
       ROUND(100.0 * (revenue_pkr - prev_month_revenue_pkr)
             / NULLIF(prev_month_revenue_pkr, 0), 2) AS change_pct
FROM with_prev
ORDER BY month;
