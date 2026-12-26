-- 1) JOIN + GROUP BY + aggregates: sales per branch and product
SELECT s.branch, p.product, SUM(f.demand) total_units, ROUND(AVG(f.demand),1) avg_weekly,
       SUM(f.demand*p.price) revenue
FROM sales f JOIN stores s USING(store_id) JOIN products p USING(product_id)
GROUP BY s.branch, p.product;
-- 2) SLICE: one dimension (year = 2026)
SELECT p.product, SUM(f.demand) units FROM sales f JOIN products p USING(product_id)
WHERE f.year=2026 GROUP BY p.product;
-- 3) DICE: several dimensions (year, branch, product)
SELECT s.branch, f.month, SUM(f.demand) units FROM sales f
JOIN stores s USING(store_id) JOIN products p USING(product_id)
WHERE f.year=2026 AND s.branch IN ('Minia','Cairo') AND p.product='Juice Pack' AND f.month<=3
GROUP BY s.branch, f.month;
-- 4) ROLL-UP: month level up to year level
SELECT year, SUM(demand) units FROM sales GROUP BY year;
-- 5) DRILL-DOWN: year 2026 down to months
SELECT year, month, SUM(demand) units FROM sales WHERE year=2026 GROUP BY year, month;
