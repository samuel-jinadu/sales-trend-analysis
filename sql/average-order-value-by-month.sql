-- Business Question: How does the average order value change each month?

SELECT
	date AS Date,
	strftime('%Y-%m', date) AS "Year-Month", 
    SUM(quantity * "price ($)") AS "Total Revenue",
	COUNT(*) AS "Number Of Orders",
	SUM(quantity * "price ($)") / COUNT(*)  AS "Average Order Value"
FROM Orders

GROUP BY "Year-Month"
ORDER BY "Year-Month"