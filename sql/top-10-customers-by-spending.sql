-- Business Question: Who are the top 10 customers by total spending?

SELECT
	"customer id" as "Customer ID",
	"customer name" as "Customer Name",
	SUM(quantity * "price ($)") AS "Spending"

FROM Orders

GROUP BY "Customer ID"
ORDER BY "Spending" DESC
LIMIT 10