-- Business Question: Which product categories drive the most revenue?


SELECT
	p."Product Category" AS Category,
	SUM(o.quantity * o."price ($)") AS "Total Revenue"
	
FROM Orders o JOIN Products p ON o.sku = p."Product ID"

GROUP BY p."Product Category"