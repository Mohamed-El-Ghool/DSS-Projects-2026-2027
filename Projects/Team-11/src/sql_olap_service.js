'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { DatabaseSync } = require('node:sqlite');

const DB_PATH = path.join(__dirname, '..', 'database', 'dss_inventory.db');

function openDb() {
  if (!fs.existsSync(DB_PATH)) {
    throw new Error(`Database not found at ${DB_PATH}. Run "npm run setup" first.`);
  }
  return new DatabaseSync(DB_PATH, { readOnly: true });
}

const SQL_PRESETS = [
  {
    id: 'sql-1',
    title: 'High-Inefficiency Perishable Cycles (2026)',
    concepts: ['SELECT', 'WHERE', 'JOIN', 'ORDER BY'],
    description:
      'Filters 2026 replenishment cycles for perishable products where leftover waste or unmet demand reached 80+ units.',
    sql: `SELECT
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
LIMIT 20;`
  },
  {
    id: 'sql-2',
    title: 'Store-Level Replenishment KPIs',
    concepts: ['JOIN', 'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'GROUP BY'],
    description:
      'Aggregates demand, revenue, waste cost, stockout penalties, and min/max/total profit across all 5 retail stores.',
    sql: `SELECT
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
ORDER BY total_net_profit DESC;`
  },
  {
    id: 'sql-3',
    title: 'High-Friction Product-Store Pairs (HAVING)',
    concepts: ['JOIN', 'SUM', 'AVG', 'GROUP BY', 'HAVING'],
    description:
      'Uses GROUP BY and HAVING to isolate product-store pairs whose combined holding/waste and stockout costs exceed 45,000 EGP.',
    sql: `SELECT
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
ORDER BY total_friction_cost DESC;`
  },
  {
    id: 'sql-4',
    title: 'Category Fill-Rate: Peak vs. Regular Season',
    concepts: ['JOIN', 'CASE', 'SUM', 'AVG', 'GROUP BY', 'HAVING'],
    description:
      'Compares average demand, service fill-rate percentage, and net profit between peak and regular seasons per category.',
    sql: `SELECT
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
ORDER BY p.category, d.is_peak_season DESC;`
  },
  {
    id: 'sql-5',
    title: 'Empirical Demand Regime Probabilities (EMV Source)',
    concepts: ['JOIN', 'COUNT', 'AVG', 'MIN', 'MAX', 'WINDOW'],
    description:
      'Computes observed Low / Medium / High demand probabilities and average demand per category to feed the EMV decision model.',
    sql: `SELECT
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
         CASE f.demand_regime WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;`
  }
];

function getCatalog(db) {
  const products = db
    .prepare(
      `SELECT product_id, sku, product_name, category, sub_category, supplier_name,
              unit_cost, selling_price, holding_cost, stockout_penalty, is_perishable, base_weekly_demand
       FROM Dim_Product ORDER BY product_id`
    )
    .all();
  const stores = db
    .prepare(
      `SELECT store_id, store_code, store_name, city, region, store_size, demand_multiplier
       FROM Dim_Store ORDER BY store_id`
    )
    .all();
  const years = db.prepare('SELECT DISTINCT year FROM Dim_Date ORDER BY year').all().map((r) => r.year);
  const quarters = db.prepare('SELECT DISTINCT quarter FROM Dim_Date ORDER BY quarter').all().map((r) => r.quarter);
  const seasons = ['Winter', 'Spring', 'Summer', 'Autumn'];
  const categories = [...new Set(products.map((p) => p.category))];
  const regions = [...new Set(stores.map((s) => s.region))];

  return { products, stores, categories, regions, years, quarters, seasons };
}

function getOverview(db) {
  const kpis = db
    .prepare(
      `SELECT
          COUNT(*) AS total_cycles,
          SUM(demand_qty) AS total_demand_units,
          SUM(sold_qty) AS total_sold_units,
          SUM(leftover_qty) AS total_leftover_units,
          SUM(unmet_demand_qty) AS total_unmet_units,
          ROUND(SUM(sold_qty) * 100.0 / SUM(demand_qty), 2) AS fill_rate_pct,
          ROUND(SUM(revenue), 2) AS total_revenue,
          ROUND(SUM(holding_waste_cost), 2) AS total_waste_cost,
          ROUND(SUM(stockout_penalty_cost), 2) AS total_stockout_cost,
          ROUND(SUM(net_profit), 2) AS total_net_profit
       FROM Fact_Inventory_Sales`
    )
    .get();

  const monthlyTrend = db
    .prepare(
      `SELECT
          d.year || '-' || printf('%02d', d.month) AS period,
          d.year,
          d.month,
          d.month_name,
          SUM(f.demand_qty) AS total_demand,
          SUM(f.sold_qty) AS total_sold,
          ROUND(SUM(f.net_profit), 2) AS net_profit,
          ROUND(SUM(f.holding_waste_cost + f.stockout_penalty_cost), 2) AS friction_cost
       FROM Fact_Inventory_Sales f
       JOIN Dim_Date d ON f.date_id = d.date_id
       GROUP BY d.year, d.month, d.month_name
       ORDER BY d.year, d.month`
    )
    .all();

  const byCategory = db
    .prepare(
      `SELECT
          p.category,
          SUM(f.demand_qty) AS total_demand,
          SUM(f.sold_qty) AS total_sold,
          ROUND(SUM(f.holding_waste_cost), 2) AS waste_cost,
          ROUND(SUM(f.stockout_penalty_cost), 2) AS stockout_cost,
          ROUND(SUM(f.net_profit), 2) AS net_profit
       FROM Fact_Inventory_Sales f
       JOIN Dim_Product p ON f.product_id = p.product_id
       GROUP BY p.category
       ORDER BY net_profit DESC`
    )
    .all();

  const byStore = db
    .prepare(
      `SELECT
          s.store_name,
          s.region,
          s.store_size,
          ROUND(SUM(f.sold_qty) * 100.0 / SUM(f.demand_qty), 2) AS fill_rate_pct,
          ROUND(SUM(f.net_profit), 2) AS net_profit,
          ROUND(SUM(f.holding_waste_cost + f.stockout_penalty_cost), 2) AS friction_cost
       FROM Fact_Inventory_Sales f
       JOIN Dim_Store s ON f.store_id = s.store_id
       GROUP BY s.store_id, s.store_name, s.region, s.store_size
       ORDER BY net_profit DESC`
    )
    .all();

  const byRegime = db
    .prepare(
      `SELECT
          demand_regime,
          COUNT(*) AS cycles,
          ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Fact_Inventory_Sales), 2) AS share_pct,
          ROUND(AVG(demand_qty), 1) AS avg_demand,
          ROUND(AVG(net_profit), 2) AS avg_profit
       FROM Fact_Inventory_Sales
       GROUP BY demand_regime
       ORDER BY CASE demand_regime WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END`
    )
    .all();

  return { kpis, monthlyTrend, byCategory, byStore, byRegime };
}

function getSqlPresets() {
  return SQL_PRESETS;
}

function runSqlPreset(db, presetId) {
  const preset = SQL_PRESETS.find((q) => q.id === presetId);
  if (!preset) {
    throw new Error(`Unknown SQL preset id: ${presetId}`);
  }
  const rows = db.prepare(preset.sql).all();
  return { preset, rows };
}

function runOlapOperation(db, params = {}) {
  const operation = (params.operation || 'rollup').toLowerCase();

  if (operation === 'rollup') {
    const hierarchy = params.hierarchy || 'geography';
    if (hierarchy === 'time') {
      const sql = `SELECT
    CAST(d.year AS TEXT) AS year_level,
    d.quarter AS quarter_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY d.year, d.quarter
UNION ALL
SELECT
    CAST(d.year AS TEXT) AS year_level,
    'ALL QUARTERS (Year Subtotal)' AS quarter_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
GROUP BY d.year
UNION ALL
SELECT
    'ALL YEARS (Grand Total)' AS year_level,
    'ALL' AS quarter_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
ORDER BY year_level, quarter_level;`;
      return { operation: 'rollup', hierarchy, sql, rows: db.prepare(sql).all() };
    }

    if (hierarchy === 'product') {
      const sql = `SELECT
    p.category AS category_level,
    p.sub_category AS sub_category_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category, p.sub_category
UNION ALL
SELECT
    p.category AS category_level,
    'ALL SUB-CATEGORIES (Category Subtotal)' AS sub_category_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.category
UNION ALL
SELECT
    'ALL CATEGORIES (Grand Total)' AS category_level,
    'ALL' AS sub_category_level,
    COUNT(*) AS cycles,
    SUM(f.demand_qty) AS total_demand,
    SUM(f.sold_qty) AS total_sold,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
ORDER BY category_level, sub_category_level;`;
      return { operation: 'rollup', hierarchy, sql, rows: db.prepare(sql).all() };
    }

    const sql = `SELECT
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
ORDER BY region, time_level;`;
    return { operation: 'rollup', hierarchy: 'geography', sql, rows: db.prepare(sql).all() };
  }

  if (operation === 'drilldown') {
    const dimension = params.dimension || 'product';
    const level = Number(params.level || 3);
    const filterValue = params.filterValue ? String(params.filterValue).trim() : '';

    if (dimension === 'geography') {
      const cols =
        level === 1
          ? 's.region'
          : level === 2
          ? 's.region, s.city'
          : 's.region, s.city, s.store_name, s.store_size';
      const whereClause = filterValue ? 'WHERE s.region = ?' : '';
      const sql = `SELECT
    ${cols},
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_weekly_demand,
    SUM(f.leftover_qty) AS total_leftover,
    SUM(f.unmet_demand_qty) AS total_unmet,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Store s ON f.store_id = s.store_id
${whereClause}
GROUP BY ${cols}
ORDER BY total_net_profit DESC;`;
      const rows = filterValue ? db.prepare(sql).all(filterValue) : db.prepare(sql).all();
      return { operation: 'drilldown', dimension, level, filterValue, sql, rows };
    }

    if (dimension === 'time') {
      const cols =
        level === 1
          ? 'd.year'
          : level === 2
          ? 'd.year, d.quarter'
          : 'd.year, d.quarter, d.month, d.month_name';
      const whereClause = filterValue ? 'WHERE d.year = ?' : '';
      const sql = `SELECT
    ${cols},
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_weekly_demand,
    SUM(f.leftover_qty) AS total_leftover,
    SUM(f.unmet_demand_qty) AS total_unmet,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
${whereClause}
GROUP BY ${cols}
ORDER BY ${cols};`;
      const rows = filterValue ? db.prepare(sql).all(Number(filterValue)) : db.prepare(sql).all();
      return { operation: 'drilldown', dimension, level, filterValue, sql, rows };
    }

    // Default: product hierarchy (Category -> Sub-Category -> Product)
    const cols =
      level === 1
        ? 'p.category'
        : level === 2
        ? 'p.category, p.sub_category'
        : 'p.category, p.sub_category, p.product_name';
    const whereClause = filterValue ? 'WHERE p.category = ?' : '';
    const sql = `SELECT
    ${cols},
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_weekly_demand,
    SUM(f.leftover_qty) AS total_leftover,
    SUM(f.unmet_demand_qty) AS total_unmet,
    ROUND(SUM(f.net_profit), 2) AS total_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Product p ON f.product_id = p.product_id
${whereClause}
GROUP BY ${cols}
ORDER BY p.category, total_net_profit DESC;`;
    const rows = filterValue ? db.prepare(sql).all(filterValue) : db.prepare(sql).all();
    return { operation: 'drilldown', dimension: 'product', level, filterValue, sql, rows };
  }

  if (operation === 'slice') {
    const sliceMap = {
      quarter: { col: 'd.quarter', defaultVal: 'Q4', groupCols: 's.region, p.category' },
      season: { col: 'd.season', defaultVal: 'Winter', groupCols: 's.region, p.category' },
      year: { col: 'd.year', defaultVal: 2026, groupCols: 's.region, p.category' },
      category: { col: 'p.category', defaultVal: 'Fresh Grocery', groupCols: 's.region, d.quarter' },
      region: { col: 's.region', defaultVal: 'Greater Cairo', groupCols: 'p.category, d.quarter' }
    };
    const dim = sliceMap[params.sliceDim] ? params.sliceDim : 'quarter';
    const spec = sliceMap[dim];
    const value =
      params.sliceValue !== undefined && params.sliceValue !== ''
        ? dim === 'year'
          ? Number(params.sliceValue)
          : String(params.sliceValue)
        : spec.defaultVal;

    const sql = `SELECT
    ${spec.groupCols},
    COUNT(*) AS cycles,
    ROUND(AVG(f.demand_qty), 1) AS avg_demand,
    ROUND(SUM(f.sold_qty) * 100.0 / SUM(f.demand_qty), 2) AS fill_rate_pct,
    ROUND(SUM(f.revenue), 2) AS slice_revenue,
    ROUND(SUM(f.net_profit), 2) AS slice_net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Product p ON f.product_id = p.product_id
WHERE ${spec.col} = ?
GROUP BY ${spec.groupCols}
ORDER BY slice_net_profit DESC;`;

    const rows = db.prepare(sql).all(value);
    return {
      operation: 'slice',
      sliceDim: dim,
      sliceValue: value,
      sql: sql.replace('?', typeof value === 'number' ? String(value) : `'${value}'`),
      rows
    };
  }

  if (operation === 'dice') {
    const years = Array.isArray(params.years) && params.years.length ? params.years.map(Number) : [2026];
    const seasons =
      Array.isArray(params.seasons) && params.seasons.length ? params.seasons : ['Autumn', 'Winter'];
    const regions =
      Array.isArray(params.regions) && params.regions.length
        ? params.regions
        : ['Greater Cairo', 'Delta & Coast'];
    const categories =
      Array.isArray(params.categories) && params.categories.length
        ? params.categories
        : ['Electronics', 'Home Appliances'];

    const qMarks = (arr) => arr.map(() => '?').join(', ');
    const sqlTemplate = `SELECT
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
WHERE d.year IN (${qMarks(years)})
  AND d.season IN (${qMarks(seasons)})
  AND s.region IN (${qMarks(regions)})
  AND p.category IN (${qMarks(categories)})
GROUP BY d.year, d.season, s.region, p.category
ORDER BY d.season, net_profit DESC;`;

    const bindParams = [...years, ...seasons, ...regions, ...categories];
    const rows = db.prepare(sqlTemplate).all(...bindParams);

    const readableSql = `SELECT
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
WHERE d.year IN (${years.join(', ')})
  AND d.season IN (${seasons.map((v) => `'${v}'`).join(', ')})
  AND s.region IN (${regions.map((v) => `'${v}'`).join(', ')})
  AND p.category IN (${categories.map((v) => `'${v}'`).join(', ')})
GROUP BY d.year, d.season, s.region, p.category
ORDER BY d.season, net_profit DESC;`;

    return {
      operation: 'dice',
      filters: { years, seasons, regions, categories },
      sql: readableSql,
      rows
    };
  }

  throw new Error(`Unsupported OLAP operation: ${operation}`);
}

module.exports = {
  openDb,
  getCatalog,
  getOverview,
  getSqlPresets,
  runSqlPreset,
  runOlapOperation
};
