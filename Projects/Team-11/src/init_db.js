'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { DatabaseSync } = require('node:sqlite');

const ROOT_DIR = path.join(__dirname, '..');
const DATASET_DIR = path.join(ROOT_DIR, 'dataset');
const DB_PATH = path.join(ROOT_DIR, 'database', 'dss_inventory.db');
const SCHEMA_PATH = path.join(ROOT_DIR, 'database', '01_schema.sql');

function parseCsvLine(line) {
  const result = [];
  let current = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (inQuotes) {
      if (ch === '"' && line[i + 1] === '"') {
        current += '"';
        i++;
      } else if (ch === '"') {
        inQuotes = false;
      } else {
        current += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ',') {
      result.push(current);
      current = '';
    } else {
      current += ch;
    }
  }
  result.push(current);
  return result;
}

function readCsv(filePath) {
  const raw = fs.readFileSync(filePath, 'utf8').trim();
  const lines = raw.split(/\r?\n/);
  const headers = parseCsvLine(lines[0]);
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (!lines[i].trim()) continue;
    const cols = parseCsvLine(lines[i]);
    const row = {};
    for (let j = 0; j < headers.length; j++) {
      row[headers[j]] = cols[j];
    }
    rows.push(row);
  }
  return rows;
}

function insertRows(db, tableName, columns, rows, numericCols) {
  const placeholders = columns.map(() => '?').join(', ');
  const stmt = db.prepare(`INSERT INTO ${tableName} (${columns.join(', ')}) VALUES (${placeholders})`);
  db.exec('BEGIN TRANSACTION');
  try {
    for (const row of rows) {
      const values = columns.map((col) =>
        numericCols.has(col) ? Number(row[col]) : row[col]
      );
      stmt.run(...values);
    }
    db.exec('COMMIT');
  } catch (err) {
    db.exec('ROLLBACK');
    throw err;
  }
}

function initDatabase() {
  const requiredCsvs = ['products.csv', 'stores.csv', 'dates.csv', 'fact_inventory_sales.csv'];
  for (const name of requiredCsvs) {
    const full = path.join(DATASET_DIR, name);
    if (!fs.existsSync(full)) {
      throw new Error(`Missing dataset CSV: ${full}. Run generate_dataset.js first.`);
    }
  }

  if (fs.existsSync(DB_PATH)) {
    fs.unlinkSync(DB_PATH);
  }

  const db = new DatabaseSync(DB_PATH);
  const schemaSql = fs.readFileSync(SCHEMA_PATH, 'utf8');
  db.exec(schemaSql);

  const products = readCsv(path.join(DATASET_DIR, 'products.csv'));
  insertRows(
    db,
    'Dim_Product',
    [
      'product_id', 'sku', 'product_name', 'category', 'sub_category',
      'supplier_name', 'unit_cost', 'selling_price', 'holding_cost',
      'stockout_penalty', 'is_perishable', 'base_weekly_demand'
    ],
    products,
    new Set([
      'product_id', 'unit_cost', 'selling_price', 'holding_cost',
      'stockout_penalty', 'is_perishable', 'base_weekly_demand'
    ])
  );

  const stores = readCsv(path.join(DATASET_DIR, 'stores.csv'));
  insertRows(
    db,
    'Dim_Store',
    ['store_id', 'store_code', 'store_name', 'city', 'region', 'store_size', 'demand_multiplier'],
    stores,
    new Set(['store_id', 'demand_multiplier'])
  );

  const dates = readCsv(path.join(DATASET_DIR, 'dates.csv'));
  insertRows(
    db,
    'Dim_Date',
    ['date_id', 'week_start_date', 'year', 'quarter', 'month', 'month_name', 'week_of_year', 'season', 'is_peak_season'],
    dates,
    new Set(['date_id', 'year', 'month', 'week_of_year', 'is_peak_season'])
  );

  const facts = readCsv(path.join(DATASET_DIR, 'fact_inventory_sales.csv'));
  insertRows(
    db,
    'Fact_Inventory_Sales',
    [
      'date_id', 'store_id', 'product_id', 'ordered_qty', 'demand_qty',
      'sold_qty', 'leftover_qty', 'unmet_demand_qty', 'demand_regime',
      'revenue', 'purchase_cost', 'holding_waste_cost', 'stockout_penalty_cost', 'net_profit'
    ],
    facts,
    new Set([
      'date_id', 'store_id', 'product_id', 'ordered_qty', 'demand_qty',
      'sold_qty', 'leftover_qty', 'unmet_demand_qty', 'revenue',
      'purchase_cost', 'holding_waste_cost', 'stockout_penalty_cost', 'net_profit'
    ])
  );

  const counts = {
    products: db.prepare('SELECT COUNT(*) AS c FROM Dim_Product').get().c,
    stores: db.prepare('SELECT COUNT(*) AS c FROM Dim_Store').get().c,
    dates: db.prepare('SELECT COUNT(*) AS c FROM Dim_Date').get().c,
    facts: db.prepare('SELECT COUNT(*) AS c FROM Fact_Inventory_Sales').get().c
  };
  db.close();
  return counts;
}

if (require.main === module) {
  const counts = initDatabase();
  console.log('Initialized SQLite Star Schema database at database/dss_inventory.db:', counts);
}

module.exports = { initDatabase, DB_PATH };
