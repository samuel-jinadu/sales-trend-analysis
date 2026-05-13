-- Business Question: What is the month-over-month change in revenue (absolute and percentage)?

WITH MonthlyRevenue AS (

	SELECT
		strftime('%Y-%m', date) AS "Year-Month",   -- '2025-01'
		date AS Date,
		SUM(quantity * "price ($)") AS "Total Revenue"
	FROM Orders

	GROUP BY "Year-Month"

)

SELECT *,
	"Total Revenue" - LAG("Total Revenue") OVER(ORDER BY "Year-Month") AS "Change in Revenue",
	("Total Revenue" - LAG("Total Revenue") OVER(ORDER BY "Year-Month"))/LAG("Total Revenue") OVER(ORDER BY "Year-Month") * 100 AS "Change in Revenue (%)"
FROM MonthlyRevenue