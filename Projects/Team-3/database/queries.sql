-- Smart Inventory Replenishment DSS - SQL analysis
-- Each query starts with "-- Q<n> | <section> | <title>" and ends with ';'

-- Q1 | SELECT & WHERE | Sales of high-demand periods in Greater Cairo
SELECT sale_id, sale_date, store_name, product_name, units_sold
FROM v_sales
WHERE region = 'Greater Cairo' AND demand_regime = 'High'
ORDER BY units_sold DESC
LIMIT 10;

-- Q2 | SELECT & WHERE | Large sales (over 250 units) for products priced above 40
SELECT sale_id, sale_date, product_name, store_name, units_sold, unit_price
FROM v_sales
WHERE units_sold > 250 AND unit_price > 40
ORDER BY units_sold DESC;

-- Q3 | JOIN | Sales with store and product details (INNER JOIN of 3 tables)
SELECT s.sale_id, s.sale_date, st.store_name, st.region, p.product_name, p.category, s.units_sold
FROM sales s
JOIN stores   st ON st.store_id  = s.store_id
JOIN products p  ON p.product_id = s.product_id
WHERE s.quarter = 'Q1'
ORDER BY s.sale_date
LIMIT 10;

-- Q4 | JOIN | Stores that never recorded a Low-demand sale of a given product (LEFT JOIN)
SELECT st.store_name, p.product_name, COUNT(s.sale_id) AS low_demand_sales
FROM stores st
CROSS JOIN products p
LEFT JOIN sales s ON s.store_id = st.store_id AND s.product_id = p.product_id AND s.demand_regime = 'Low'
GROUP BY st.store_name, p.product_name
HAVING COUNT(s.sale_id) = 0
ORDER BY st.store_name, p.product_name;

-- Q5 | Aggregates | Overall KPIs (COUNT, SUM, AVG, MIN, MAX)
SELECT COUNT(*) AS records, SUM(units_sold) AS total_units, ROUND(AVG(units_sold),2) AS avg_units,
       MIN(units_sold) AS min_units, MAX(units_sold) AS max_units,
       ROUND(SUM(revenue),2) AS total_revenue, ROUND(SUM(profit),2) AS total_profit
FROM v_sales;

-- Q6 | GROUP BY | Revenue and profit by product
SELECT product_name, category, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue,
       ROUND(SUM(profit),2) AS profit, ROUND(AVG(units_sold),1) AS avg_units_per_sale
FROM v_sales
GROUP BY product_id, product_name, category
ORDER BY revenue DESC;

-- Q7 | GROUP BY | Units sold by store and region
SELECT store_name, region, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
GROUP BY store_name, region
ORDER BY units DESC;

-- Q8 | GROUP BY & HAVING | Products whose average demand per sale exceeds 160 units
SELECT product_name, ROUND(AVG(units_sold),1) AS avg_units, COUNT(*) AS sales_count
FROM v_sales
GROUP BY product_id, product_name
HAVING AVG(units_sold) > 160
ORDER BY avg_units DESC;

-- Q9 | GROUP BY & HAVING | Store/product pairs with more than 400 total units
SELECT store_name, product_name, SUM(units_sold) AS total_units
FROM v_sales
GROUP BY store_name, product_name
HAVING SUM(units_sold) > 400
ORDER BY total_units DESC;

-- Q10 | Probabilities | Historical probability of each state of nature (used for EMV)
SELECT state, occurrences, probability FROM demand_states ORDER BY probability;

-- Q11 | Demand means | Average units sold per product in each demand state (used in the payoff matrix)
SELECT p.product_name,
       ROUND(AVG(CASE WHEN s.demand_regime = 'Low'    THEN s.units_sold END), 1) AS low_demand,
       ROUND(AVG(CASE WHEN s.demand_regime = 'Medium' THEN s.units_sold END), 1) AS medium_demand,
       ROUND(AVG(CASE WHEN s.demand_regime = 'High'   THEN s.units_sold END), 1) AS high_demand
FROM sales s JOIN products p ON p.product_id = s.product_id
GROUP BY p.product_id, p.product_name
ORDER BY p.product_name;

-- Q12 | OLAP Roll-up | Units and revenue by region and quarter, with region subtotals
SELECT * FROM (
    SELECT region, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
    FROM v_sales GROUP BY region, quarter
    UNION ALL
    SELECT region, 'ALL QUARTERS', SUM(units_sold), ROUND(SUM(revenue),2)
    FROM v_sales GROUP BY region
)
ORDER BY region, (quarter = 'ALL QUARTERS'), quarter;

-- Q13 | OLAP Roll-up | Roll-up to the top level: total per quarter
SELECT quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales GROUP BY quarter ORDER BY quarter;

-- Q14 | OLAP Drill-down | Q3 drilled from quarter to month to store (more detail)
SELECT quarter, month, store_name, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE quarter = 'Q3'
GROUP BY quarter, month, store_name
ORDER BY month, store_name;

-- Q15 | OLAP Slice | Slice on region = 'Greater Cairo' (one dimension fixed)
SELECT product_name, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE region = 'Greater Cairo'
GROUP BY product_name, quarter
ORDER BY product_name, quarter;

-- Q16 | OLAP Dice | Dice: products {Headset, Webcam}, stores {Cairo, Alex}, quarters {Q2, Q3}
SELECT product_name, store_name, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE product_name IN ('Noise-Cancelling Headset', '1080p HD Webcam')
  AND store_name   IN ('Cairo Branch', 'Alex Branch')
  AND quarter      IN ('Q2', 'Q3')
GROUP BY product_name, store_name, quarter
ORDER BY product_name, store_name, quarter;
