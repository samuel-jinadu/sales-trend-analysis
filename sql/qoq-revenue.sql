-- Business Question: What is the quarter-over-quarter revenue growth?


WITH quarterly_revenue AS (
    SELECT
        strftime('%Y', date) || '-Q' ||
        CAST((CAST(strftime('%m', date) AS INTEGER) + 2) / 3 AS TEXT) AS quarter,
        SUM(quantity * "price ($)") AS revenue
    FROM Orders
    GROUP BY quarter
)
SELECT
    *,
    LAG(revenue) OVER (ORDER BY quarter) AS previous_quarter_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY quarter)) * 100.0
        / LAG(revenue) OVER (ORDER BY quarter),
        2
    ) AS pct_change
FROM quarterly_revenue
ORDER BY quarter;