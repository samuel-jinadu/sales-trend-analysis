-- Business Question: Which individual products generate the most revenue?

SELECT
	product as Product,
	SUM(quantity * "price ($)") AS "Total Revenue"

FROM Orders

GROUP BY Product