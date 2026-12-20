# SQL query results

## Q1 - Sales of high-demand periods in Greater Cairo  (SELECT & WHERE)

```sql
SELECT sale_id, sale_date, store_name, product_name, units_sold
FROM v_sales
WHERE region = 'Greater Cairo' AND demand_regime = 'High'
ORDER BY units_sold DESC
LIMIT 10;
```

| sale_id | sale_date | store_name | product_name | units_sold |
|---|---|---|---|---|
| 153 | 2026-07-23 | Cairo Branch | USB-C Multiport Hub | 380 |
| 56 | 2026-03-16 | Cairo Branch | USB-C Multiport Hub | 365 |
| 129 | 2026-06-22 | Cairo Branch | USB-C Multiport Hub | 360 |
| 121 | 2026-06-11 | Cairo Branch | Wireless Mouse | 340 |
| 193 | 2026-09-16 | Cairo Branch | Wireless Mouse | 330 |
| 169 | 2026-08-14 | Cairo Branch | Wireless Mouse | 325 |
| 97 | 2026-05-09 | Cairo Branch | Wireless Mouse | 320 |
| 226 | 2026-10-29 | Giza Branch | USB-C Multiport Hub | 320 |
| 25 | 2026-02-03 | Giza Branch | Wireless Mouse | 300 |
| 137 | 2026-07-02 | Cairo Branch | 1080p HD Webcam | 300 |

## Q2 - Large sales (over 250 units) for products priced above 40  (SELECT & WHERE)

```sql
SELECT sale_id, sale_date, product_name, store_name, units_sold, unit_price
FROM v_sales
WHERE units_sold > 250 AND unit_price > 40
ORDER BY units_sold DESC;
```

| sale_id | sale_date | product_name | store_name | units_sold | unit_price |
|---|---|---|---|---|---|
| 137 | 2026-07-02 | 1080p HD Webcam | Cairo Branch | 300 | 45.0 |
| 41 | 2026-02-24 | 1080p HD Webcam | Cairo Branch | 285 | 45.0 |
| 125 | 2026-06-16 | Mechanical Keyboard | Cairo Branch | 275 | 60.0 |
| 18 | 2026-01-23 | 1080p HD Webcam | Giza Branch | 270 | 45.0 |
| 233 | 2026-11-07 | 1080p HD Webcam | Cairo Branch | 270 | 45.0 |
| 211 | 2026-10-08 | 1080p HD Webcam | Alex Branch | 255 | 45.0 |

## Q3 - Sales with store and product details (INNER JOIN of 3 tables)  (JOIN)

```sql
SELECT s.sale_id, s.sale_date, st.store_name, st.region, p.product_name, p.category, s.units_sold
FROM sales s
JOIN stores   st ON st.store_id  = s.store_id
JOIN products p  ON p.product_id = s.product_id
WHERE s.quarter = 'Q1'
ORDER BY s.sale_date
LIMIT 10;
```

| sale_id | sale_date | store_name | region | product_name | category | units_sold |
|---|---|---|---|---|---|---|
| 1 | 2026-01-02 | Giza Branch | Greater Cairo | Wireless Mouse | Peripherals | 290 |
| 2 | 2026-01-03 | Cairo Branch | Greater Cairo | Wireless Mouse | Peripherals | 235 |
| 3 | 2026-01-03 | Alex Branch | North Coast | Wireless Mouse | Peripherals | 95 |
| 4 | 2026-01-07 | Mansoura Branch | Delta | Wireless Mouse | Peripherals | 105 |
| 5 | 2026-01-07 | Cairo Branch | Greater Cairo | Mechanical Keyboard | Peripherals | 185 |
| 6 | 2026-01-07 | Giza Branch | Greater Cairo | Mechanical Keyboard | Peripherals | 110 |
| 7 | 2026-01-09 | Alex Branch | North Coast | Mechanical Keyboard | Peripherals | 210 |
| 8 | 2026-01-10 | Mansoura Branch | Delta | Mechanical Keyboard | Peripherals | 70 |
| 9 | 2026-01-13 | Cairo Branch | Greater Cairo | USB-C Multiport Hub | Accessories | 235 |
| 10 | 2026-01-13 | Giza Branch | Greater Cairo | USB-C Multiport Hub | Accessories | 205 |

## Q4 - Stores that never recorded a Low-demand sale of a given product (LEFT JOIN)  (JOIN)

```sql
SELECT st.store_name, p.product_name, COUNT(s.sale_id) AS low_demand_sales
FROM stores st
CROSS JOIN products p
LEFT JOIN sales s ON s.store_id = st.store_id AND s.product_id = p.product_id AND s.demand_regime = 'Low'
GROUP BY st.store_name, p.product_name
HAVING COUNT(s.sale_id) = 0
ORDER BY st.store_name, p.product_name;
```

| store_name | product_name | low_demand_sales |
|---|---|---|
| Cairo Branch | Wireless Mouse | 0 |

## Q5 - Overall KPIs (COUNT, SUM, AVG, MIN, MAX)  (Aggregates)

```sql
SELECT COUNT(*) AS records, SUM(units_sold) AS total_units, ROUND(AVG(units_sold),2) AS avg_units,
       MIN(units_sold) AS min_units, MAX(units_sold) AS max_units,
       ROUND(SUM(revenue),2) AS total_revenue, ROUND(SUM(profit),2) AS total_profit
FROM v_sales;
```

| records | total_units | avg_units | min_units | max_units | total_revenue | total_profit |
|---|---|---|---|---|---|---|
| 240 | 41255 | 171.9 | 60 | 380 | 2214650.0 | 830465.0 |

## Q6 - Revenue and profit by product  (GROUP BY)

```sql
SELECT product_name, category, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue,
       ROUND(SUM(profit),2) AS profit, ROUND(AVG(units_sold),1) AS avg_units_per_sale
FROM v_sales
GROUP BY product_id, product_name, category
ORDER BY revenue DESC;
```

| product_name | category | units | revenue | profit | avg_units_per_sale |
|---|---|---|---|---|---|
| Portable SSD 1TB | Storage | 5725 | 543875.0 | 171750.0 | 143.1 |
| Noise-Cancelling Headset | Audio | 5595 | 475575.0 | 184635.0 | 139.9 |
| Mechanical Keyboard | Peripherals | 6255 | 375300.0 | 137610.0 | 156.4 |
| 1080p HD Webcam | Video | 7140 | 321300.0 | 128520.0 | 178.5 |
| USB-C Multiport Hub | Accessories | 8510 | 297850.0 | 127650.0 | 212.8 |
| Wireless Mouse | Peripherals | 8030 | 200750.0 | 80300.0 | 200.8 |

## Q7 - Units sold by store and region  (GROUP BY)

```sql
SELECT store_name, region, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
GROUP BY store_name, region
ORDER BY units DESC;
```

| store_name | region | units | revenue |
|---|---|---|---|
| Cairo Branch | Greater Cairo | 12050 | 638675.0 |
| Giza Branch | Greater Cairo | 10325 | 560950.0 |
| Alex Branch | North Coast | 10015 | 538975.0 |
| Mansoura Branch | Delta | 8865 | 476050.0 |

## Q8 - Products whose average demand per sale exceeds 160 units  (GROUP BY & HAVING)

```sql
SELECT product_name, ROUND(AVG(units_sold),1) AS avg_units, COUNT(*) AS sales_count
FROM v_sales
GROUP BY product_id, product_name
HAVING AVG(units_sold) > 160
ORDER BY avg_units DESC;
```

| product_name | avg_units | sales_count |
|---|---|---|
| USB-C Multiport Hub | 212.8 | 40 |
| Wireless Mouse | 200.8 | 40 |
| 1080p HD Webcam | 178.5 | 40 |

## Q9 - Store/product pairs with more than 400 total units  (GROUP BY & HAVING)

```sql
SELECT store_name, product_name, SUM(units_sold) AS total_units
FROM v_sales
GROUP BY store_name, product_name
HAVING SUM(units_sold) > 400
ORDER BY total_units DESC;
```

| store_name | product_name | total_units |
|---|---|---|
| Cairo Branch | Wireless Mouse | 2550 |
| Cairo Branch | USB-C Multiport Hub | 2535 |
| Giza Branch | USB-C Multiport Hub | 2105 |
| Alex Branch | USB-C Multiport Hub | 2025 |
| Cairo Branch | 1080p HD Webcam | 1935 |
| Giza Branch | Wireless Mouse | 1920 |
| Alex Branch | Wireless Mouse | 1870 |
| Giza Branch | 1080p HD Webcam | 1860 |
| Mansoura Branch | USB-C Multiport Hub | 1845 |
| Cairo Branch | Mechanical Keyboard | 1805 |
| Alex Branch | 1080p HD Webcam | 1760 |
| Mansoura Branch | Wireless Mouse | 1690 |
| Alex Branch | Mechanical Keyboard | 1670 |
| Cairo Branch | Portable SSD 1TB | 1670 |
| Mansoura Branch | 1080p HD Webcam | 1585 |
| Cairo Branch | Noise-Cancelling Headset | 1555 |
| Giza Branch | Portable SSD 1TB | 1530 |
| Giza Branch | Mechanical Keyboard | 1485 |
| Giza Branch | Noise-Cancelling Headset | 1425 |
| Alex Branch | Noise-Cancelling Headset | 1360 |
| Alex Branch | Portable SSD 1TB | 1330 |
| Mansoura Branch | Mechanical Keyboard | 1295 |
| Mansoura Branch | Noise-Cancelling Headset | 1255 |
| Mansoura Branch | Portable SSD 1TB | 1195 |

## Q10 - Historical probability of each state of nature (used for EMV)  (Probabilities)

```sql
SELECT state, occurrences, probability FROM demand_states ORDER BY probability;
```

| state | occurrences | probability |
|---|---|---|
| Low | 64 | 0.2667 |
| High | 72 | 0.3 |
| Medium | 104 | 0.4333 |

## Q11 - Average units sold per product in each demand state (used in the payoff matrix)  (Demand means)

```sql
SELECT p.product_name,
       ROUND(AVG(CASE WHEN s.demand_regime = 'Low'    THEN s.units_sold END), 1) AS low_demand,
       ROUND(AVG(CASE WHEN s.demand_regime = 'Medium' THEN s.units_sold END), 1) AS medium_demand,
       ROUND(AVG(CASE WHEN s.demand_regime = 'High'   THEN s.units_sold END), 1) AS high_demand
FROM sales s JOIN products p ON p.product_id = s.product_id
GROUP BY p.product_id, p.product_name
ORDER BY p.product_name;
```

| product_name | low_demand | medium_demand | high_demand |
|---|---|---|---|
| 1080p HD Webcam | 99.5 | 166.7 | 243.0 |
| Mechanical Keyboard | 93.8 | 156.8 | 224.1 |
| Noise-Cancelling Headset | 83.0 | 132.2 | 198.8 |
| Portable SSD 1TB | 90.0 | 144.2 | 211.7 |
| USB-C Multiport Hub | 130.6 | 207.1 | 298.5 |
| Wireless Mouse | 106.4 | 190.0 | 280.0 |

## Q12 - Units and revenue by region and quarter, with region subtotals  (OLAP Roll-up)

```sql
SELECT * FROM (
    SELECT region, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
    FROM v_sales GROUP BY region, quarter
    UNION ALL
    SELECT region, 'ALL QUARTERS', SUM(units_sold), ROUND(SUM(revenue),2)
    FROM v_sales GROUP BY region
)
ORDER BY region, (quarter = 'ALL QUARTERS'), quarter;
```

| region | quarter | units | revenue |
|---|---|---|---|
| Delta | Q1 | 2710 | 143075.0 |
| Delta | Q2 | 2290 | 111275.0 |
| Delta | Q3 | 2630 | 144175.0 |
| Delta | Q4 | 1235 | 77525.0 |
| Delta | ALL QUARTERS | 8865 | 476050.0 |
| Greater Cairo | Q1 | 6230 | 317175.0 |
| Greater Cairo | Q2 | 6650 | 357350.0 |
| Greater Cairo | Q3 | 6685 | 366200.0 |
| Greater Cairo | Q4 | 2810 | 158900.0 |
| Greater Cairo | ALL QUARTERS | 22375 | 1199625.0 |
| North Coast | Q1 | 2590 | 140225.0 |
| North Coast | Q2 | 2915 | 161450.0 |
| North Coast | Q3 | 3045 | 150300.0 |
| North Coast | Q4 | 1465 | 87000.0 |
| North Coast | ALL QUARTERS | 10015 | 538975.0 |

## Q13 - Roll-up to the top level: total per quarter  (OLAP Roll-up)

```sql
SELECT quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales GROUP BY quarter ORDER BY quarter;
```

| quarter | units | revenue |
|---|---|---|
| Q1 | 11530 | 600475.0 |
| Q2 | 11855 | 630075.0 |
| Q3 | 12360 | 660675.0 |
| Q4 | 5510 | 323425.0 |

## Q14 - Q3 drilled from quarter to month to store (more detail)  (OLAP Drill-down)

```sql
SELECT quarter, month, store_name, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE quarter = 'Q3'
GROUP BY quarter, month, store_name
ORDER BY month, store_name;
```

| quarter | month | store_name | units | revenue |
|---|---|---|---|---|
| Q3 | 2026-07 | Alex Branch | 1135 | 55700.0 |
| Q3 | 2026-07 | Cairo Branch | 1480 | 78125.0 |
| Q3 | 2026-07 | Giza Branch | 965 | 57000.0 |
| Q3 | 2026-07 | Mansoura Branch | 900 | 52325.0 |
| Q3 | 2026-08 | Alex Branch | 795 | 36975.0 |
| Q3 | 2026-08 | Cairo Branch | 1235 | 63775.0 |
| Q3 | 2026-08 | Giza Branch | 920 | 52325.0 |
| Q3 | 2026-08 | Mansoura Branch | 755 | 37075.0 |
| Q3 | 2026-09 | Alex Branch | 1115 | 57625.0 |
| Q3 | 2026-09 | Cairo Branch | 1200 | 67850.0 |
| Q3 | 2026-09 | Giza Branch | 885 | 47125.0 |
| Q3 | 2026-09 | Mansoura Branch | 975 | 54775.0 |

## Q15 - Slice on region = 'Greater Cairo' (one dimension fixed)  (OLAP Slice)

```sql
SELECT product_name, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE region = 'Greater Cairo'
GROUP BY product_name, quarter
ORDER BY product_name, quarter;
```

| product_name | quarter | units | revenue |
|---|---|---|---|
| 1080p HD Webcam | Q1 | 1115 | 50175.0 |
| 1080p HD Webcam | Q2 | 840 | 37800.0 |
| 1080p HD Webcam | Q3 | 1015 | 45675.0 |
| 1080p HD Webcam | Q4 | 825 | 37125.0 |
| Mechanical Keyboard | Q1 | 895 | 53700.0 |
| Mechanical Keyboard | Q2 | 1030 | 61800.0 |
| Mechanical Keyboard | Q3 | 1085 | 65100.0 |
| Mechanical Keyboard | Q4 | 280 | 16800.0 |
| Noise-Cancelling Headset | Q1 | 930 | 79050.0 |
| Noise-Cancelling Headset | Q2 | 910 | 77350.0 |
| Noise-Cancelling Headset | Q3 | 825 | 70125.0 |
| Noise-Cancelling Headset | Q4 | 315 | 26775.0 |
| Portable SSD 1TB | Q1 | 540 | 51300.0 |
| Portable SSD 1TB | Q2 | 1000 | 95000.0 |
| Portable SSD 1TB | Q3 | 1115 | 105925.0 |
| Portable SSD 1TB | Q4 | 545 | 51775.0 |
| USB-C Multiport Hub | Q1 | 1420 | 49700.0 |
| USB-C Multiport Hub | Q2 | 1365 | 47775.0 |
| USB-C Multiport Hub | Q3 | 1325 | 46375.0 |
| USB-C Multiport Hub | Q4 | 530 | 18550.0 |
| Wireless Mouse | Q1 | 1330 | 33250.0 |
| Wireless Mouse | Q2 | 1505 | 37625.0 |
| Wireless Mouse | Q3 | 1320 | 33000.0 |
| Wireless Mouse | Q4 | 315 | 7875.0 |

## Q16 - Dice: products {Headset, Webcam}, stores {Cairo, Alex}, quarters {Q2, Q3}  (OLAP Dice)

```sql
SELECT product_name, store_name, quarter, SUM(units_sold) AS units, ROUND(SUM(revenue),2) AS revenue
FROM v_sales
WHERE product_name IN ('Noise-Cancelling Headset', '1080p HD Webcam')
  AND store_name   IN ('Cairo Branch', 'Alex Branch')
  AND quarter      IN ('Q2', 'Q3')
GROUP BY product_name, store_name, quarter
ORDER BY product_name, store_name, quarter;
```

| product_name | store_name | quarter | units | revenue |
|---|---|---|---|---|
| 1080p HD Webcam | Alex Branch | Q2 | 485 | 21825.0 |
| 1080p HD Webcam | Alex Branch | Q3 | 600 | 27000.0 |
| 1080p HD Webcam | Cairo Branch | Q2 | 360 | 16200.0 |
| 1080p HD Webcam | Cairo Branch | Q3 | 595 | 26775.0 |
| Noise-Cancelling Headset | Alex Branch | Q2 | 385 | 32725.0 |
| Noise-Cancelling Headset | Alex Branch | Q3 | 315 | 26775.0 |
| Noise-Cancelling Headset | Cairo Branch | Q2 | 490 | 41650.0 |
| Noise-Cancelling Headset | Cairo Branch | Q3 | 470 | 39950.0 |
