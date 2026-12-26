-- =====================================================
-- Retail Store Sales - SQL Queries
-- Tables: customers, categories, items, transactions
-- =====================================================

-- ---------- 1) SELECT + WHERE ----------

-- 1.1 Online transactions with a discount and total above 200
SELECT transaction_id, customer_id, total_spent, transaction_date
FROM transactions
WHERE location = 'Online'
  AND discount_applied = 1
  AND total_spent > 200
ORDER BY total_spent DESC
LIMIT 20;

-- 1.2 Cash or Credit Card payments in 2023 (IN + BETWEEN)
SELECT transaction_id, payment_method, total_spent, transaction_date
FROM transactions
WHERE payment_method IN ('Cash', 'Credit Card')
  AND transaction_date BETWEEN '2023-01-01' AND '2023-12-31'
LIMIT 20;

-- 1.3 Transactions with missing item information (IS NULL)
SELECT transaction_id, category_id, total_spent
FROM transactions
WHERE item_id IS NULL
LIMIT 20;

-- ---------- 2) JOIN ----------

-- 2.1 Full transaction details (4 tables)
SELECT t.transaction_id,
       c.customer_id,
       c.segment,
       cat.category_name,
       i.item_name,
       t.quantity,
       t.total_spent,
       t.transaction_date
FROM transactions t
JOIN customers  c   ON c.customer_id  = t.customer_id
JOIN categories cat ON cat.category_id = t.category_id
LEFT JOIN items i   ON i.item_id       = t.item_id
LIMIT 20;

-- 2.2 Items that were never sold (LEFT JOIN + IS NULL)
SELECT i.item_name
FROM items i
LEFT JOIN transactions t ON t.item_id = i.item_id
WHERE t.transaction_id IS NULL;

-- ---------- 3) Aggregate functions ----------

-- 3.1 Overall sales summary
SELECT COUNT(*)                    AS total_transactions,
       COUNT(DISTINCT customer_id) AS unique_customers,
       SUM(total_spent)            AS total_revenue,
       ROUND(AVG(total_spent), 2)  AS avg_transaction,
       MIN(total_spent)            AS min_transaction,
       MAX(total_spent)            AS max_transaction
FROM transactions;

-- ---------- 4) GROUP BY ----------

-- 4.1 Revenue and units per category
SELECT cat.category_name,
       COUNT(*)                   AS transactions,
       SUM(t.quantity)            AS units_sold,
       SUM(t.total_spent)         AS revenue,
       ROUND(AVG(t.total_spent), 2) AS avg_transaction
FROM transactions t
JOIN categories cat ON cat.category_id = t.category_id
GROUP BY cat.category_name
ORDER BY revenue DESC;

-- 4.2 Revenue per payment method
SELECT payment_method,
       COUNT(*)           AS transactions,
       SUM(total_spent)   AS revenue
FROM transactions
GROUP BY payment_method
ORDER BY revenue DESC;

-- 4.3 Monthly revenue (all years combined, matches the notebook)
SELECT CAST(strftime('%m', transaction_date) AS INTEGER) AS month,
       SUM(total_spent)             AS revenue,
       COUNT(DISTINCT customer_id)  AS active_customers
FROM transactions
GROUP BY month
ORDER BY month;

-- 4.4 Revenue by customer segment
SELECT c.segment,
       COUNT(DISTINCT c.customer_id) AS customers,
       SUM(t.total_spent)            AS revenue,
       ROUND(AVG(t.total_spent), 2)  AS avg_transaction
FROM transactions t
JOIN customers c ON c.customer_id = t.customer_id
GROUP BY c.segment
ORDER BY revenue DESC;

-- 4.5 Discount impact on average transaction value
SELECT discount_applied,
       COUNT(*)                     AS transactions,
       ROUND(AVG(total_spent), 2)   AS avg_transaction
FROM transactions
GROUP BY discount_applied;

-- ---------- 5) HAVING ----------

-- 5.1 Customers who spent more than the average customer
SELECT customer_id,
       COUNT(*)         AS transactions,
       SUM(total_spent) AS total_spent
FROM transactions
GROUP BY customer_id
HAVING SUM(total_spent) > (
    SELECT AVG(cust_total)
    FROM (SELECT SUM(total_spent) AS cust_total FROM transactions GROUP BY customer_id)
)
ORDER BY total_spent DESC;

-- 5.2 Categories with more than 100 transactions and above-average transaction value
SELECT cat.category_name,
       COUNT(*)                     AS transactions,
       ROUND(AVG(t.total_spent), 2) AS avg_transaction
FROM transactions t
JOIN categories cat ON cat.category_id = t.category_id
GROUP BY cat.category_name
HAVING COUNT(*) > 100
   AND AVG(t.total_spent) > (SELECT AVG(total_spent) FROM transactions);

-- 5.3 Top 10 customers by spending (with segment)
SELECT c.customer_id, c.segment, SUM(t.total_spent) AS total_spent
FROM transactions t
JOIN customers c ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.segment
ORDER BY total_spent DESC
LIMIT 10;
