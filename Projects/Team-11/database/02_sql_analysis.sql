-- ============================================================================
-- IS431 Decision Support Systems (DSS) Mini-Project
-- Smart Inventory Replenishment DSS — Core SQL Analysis Queries
-- Demonstrates: SELECT, WHERE, JOIN, COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING
-- ============================================================================

-- [SQL-1] SELECT + WHERE + JOIN:
-- High-waste or stockout replenishment cycles for perishable items in 2026
SELECT
    d.week_start_date,
    d.quarter,
    s.store_name,
    p.product_name,
    f.ordered_qty,
    f.demand_qty,
    f.leftover_qty,
    f.unmet_demand_qty,
    ROUND(f.holding_waste_cost + f.stockout_penalty_cost, 2) AS inefficiency_cost,
    ROUND(f.net_profit, 2) AS net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Product p ON f.product_id = p.product_id
WHERE d.year = 2026
  AND p.is_perishable = 1
  AND (f.leftover_qty >= 80 OR f.unmet_demand_qty >= 80)
ORDER BY inefficiency_cost DESC
LIMIT 20;

-- [SQL-2] JOIN + Aggregate Functions (COUNT, SUM, AVG, MIN, MAX) + GROUP BY:
-- Store-level replenishment performance summary
SELECT
    s.store_code,
    s.store_name,
    s.region,
    COUNT(*) AS total_cycles,
    SUM(f.demand_qty) AS total_demand_units,
    SUM(f.sold_qty) AS total_sold_units,
    ROUND(AVG(f.demand_qty), 1) AS avg_weekly_demand,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.holding_waste_cost), 2) AS total_waste_cost,
    ROUND(SUM(f.stockout_penalty_cost), 2) AS total_stockout_penalty,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit,
    ROUND(MIN(f.net_profit), 2) AS worst_cycle_profit,
    ROUND(MAX(f.net_profit), 2) AS best_cycle_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY s.store_id, s.store_code, s.store_name, s.region
ORDER BY total_net_profit DESC;

-- [SQL-3] JOIN + GROUP BY + HAVING:
-- Identify Product-Store pairs with severe combined waste & stockout costs (> 45,000 EGP)
SELECT
    p.sku,
    p.product_name,
    p.category,
    s.store_name,
    COUNT(*) AS cycles_analyzed,
    SUM(f.leftover_qty) AS total_leftover_units,
    SUM(f.unmet_demand_qty) AS total_unmet_units,
    ROUND(SUM(f.holding_waste_cost + f.stockout_penalty_cost), 2) AS total_friction_cost,
    ROUND(AVG(f.net_profit), 2) AS avg_cycle_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
JOIN Dim_Store s ON f.store_id = s.store_id
GROUP BY p.product_id, p.sku, p.product_name, p.category, s.store_id, s.store_name
HAVING SUM(f.holding_waste_cost + f.stockout_penalty_cost) > 45000
ORDER BY total_friction_cost DESC;

-- [SQL-4] JOIN + GROUP BY + HAVING + Fill Rate Analysis:
-- Category performance across Peak vs. Non-Peak seasons
SELECT
    p.category,
    CASE WHEN d.is_peak_season = 1 THEN 'Peak Season' ELSE 'Regular Season' END AS season_type,
    COUNT(*) AS cycle_count,
    ROUND(AVG(f.demand_qty), 1) AS avg_demand,
    ROUND(SUM(f.sold_qty) * 100.0 / SUM(f.demand_qty), 2) AS fill_rate_pct,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY p.category, d.is_peak_season
HAVING COUNT(*) >= 100
ORDER BY p.category, d.is_peak_season DESC;

-- [SQL-5] Empirical State-of-Nature Distribution for Decision Modeling:
-- Compute historical demand regime probabilities & mean demand per category
SELECT
    p.category,
    f.demand_regime,
    COUNT(*) AS observations,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY p.category), 2) AS probability_pct,
    ROUND(AVG(f.demand_qty), 1) AS avg_regime_demand,
    MIN(f.demand_qty) AS min_regime_demand,
    MAX(f.demand_qty) AS max_regime_demand
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category, f.demand_regime
ORDER BY p.category,
         CASE f.demand_regime WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;
