-- ============================================================================
-- IS431 Decision Support Systems (DSS) Mini-Project
-- Smart Inventory Replenishment DSS — OLAP Operations
-- Demonstrates: 1. Roll-up  2. Drill-down  3. Slice  4. Dice
-- ============================================================================

-- [OLAP-1] ROLL-UP:
-- Roll up sales & net profit from Region + Year -> Region Subtotal -> Grand Total
SELECT
    s.region AS region,
    CAST(d.year AS TEXT) AS time_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY s.region, d.year

UNION ALL

SELECT
    s.region AS region,
    'ALL YEARS (Region Subtotal)' AS time_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY s.region

UNION ALL

SELECT
    'ALL REGIONS (Grand Total)' AS region,
    'ALL YEARS' AS time_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
ORDER BY region, time_level;

-- [OLAP-2] DRILL-DOWN:
-- Drill down Product Hierarchy: Category -> Sub-Category -> Individual Product
SELECT
    p.category,
    p.sub_category,
    p.product_name,
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_weekly_demand,
    SUM(f.leftover_qty) AS total_leftover,
    SUM(f.unmet_demand_qty) AS total_unmet,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category, p.sub_category, p.product_id, p.product_name
ORDER BY p.category, total_net_profit DESC;

-- [OLAP-3] SLICE:
-- Fix a single dimension value (quarter = 'Q4') across Stores and Categories
SELECT
    s.region,
    p.category,
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_demand_q4,
    ROUND(SUM(f.revenue), 2) AS q4_revenue,
    ROUND(SUM(f.net_profit), 2) AS q4_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Product p ON f.product_id = p.product_id
WHERE d.quarter = 'Q4'
GROUP BY s.region, p.category
ORDER BY q4_net_profit DESC;

-- [OLAP-4] DICE:
-- Multi-dimensional sub-cube:
-- Region in ('Greater Cairo', 'Delta & Coast')
-- AND Category in ('Electronics', 'Home Appliances')
-- AND Season in ('Autumn', 'Winter') AND Year = 2026
SELECT
    d.year,
    d.season,
    s.region,
    p.category,
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_demand,
    ROUND(SUM(f.sold_qty) * 100.0 / SUM(f.demand_qty), 2) AS fill_rate_pct,
    ROUND(SUM(f.holding_waste_cost + f.stockout_penalty_cost), 2) AS friction_cost,
    ROUND(SUM(f.net_profit), 2) AS net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Product p ON f.product_id = p.product_id
WHERE d.year = 2026
  AND d.season IN ('Autumn', 'Winter')
  AND s.region IN ('Greater Cairo', 'Delta & Coast')
  AND p.category IN ('Electronics', 'Home Appliances')
GROUP BY d.year, d.season, s.region, p.category
ORDER BY d.season, net_profit DESC;
