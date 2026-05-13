-- Business Question: What is the total revenue for each month?

SELECT
	strftime('%Y-%m', date) AS "Year-Month",   -- '2025-01'
	MAX(date) AS "Last Date of Month",
    SUM(quantity * "price ($)") AS "Total Revenue"
FROM Orders

GROUP BY "Year-Month"