-- 05 — Top-earning product in each category (CORRELATED MAX subquery).
-- The pattern to learn: for each product row, the subquery asks for
-- the biggest revenue inside that row's own category only — the
-- correlation (pr2.category = pr.category) is what makes it
-- per-category instead of one global winner. Ties would return both
-- products; this data has no ties, so each category returns exactly one.
WITH product_revenue AS (
    SELECT p.product_id, p.name, p.category,
           COALESCE(SUM(oi.quantity * oi.unit_price_at_sale), 0) AS revenue
    FROM products AS p
    LEFT JOIN order_items AS oi ON oi.product_id = p.product_id
    GROUP BY p.product_id, p.name, p.category
),
ranked AS (
    SELECT category, name, revenue,
           ROW_NUMBER() OVER (
               PARTITION BY category ORDER BY revenue DESC, product_id
           ) AS rn
    FROM product_revenue
)
SELECT category, name, revenue AS revenue_pkr
FROM ranked
WHERE rn = 1
ORDER BY revenue_pkr DESC, category;
