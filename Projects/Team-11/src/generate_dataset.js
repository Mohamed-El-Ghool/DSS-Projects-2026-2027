'use strict';

const fs = require('node:fs');
const path = require('node:path');

const DATASET_DIR = path.join(__dirname, '..', 'dataset');

/**
 * Deterministic seeded PRNG (Mulberry32) so dataset generation is 100% reproducible.
 */
function createRng(seed) {
  let state = seed >>> 0;
  return function nextRandom() {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function csvEscape(value) {
  const str = String(value);
  if (str.includes(',') || str.includes('"') || str.includes('\n')) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

function writeCsv(filename, headers, rows) {
  fs.mkdirSync(DATASET_DIR, { recursive: true });
  const lines = [headers.join(',')];
  for (const row of rows) {
    lines.push(headers.map((h) => csvEscape(row[h])).join(','));
  }
  const filePath = path.join(DATASET_DIR, filename);
  fs.writeFileSync(filePath, lines.join('\n') + '\n', 'utf8');
  return filePath;
}

const PRODUCTS = [
  {
    product_id: 1,
    sku: 'ELC-101',
    product_name: 'Smart Fitness Watch S3',
    category: 'Electronics',
    sub_category: 'Wearables',
    supplier_name: 'NileTech Distribution',
    unit_cost: 120,
    selling_price: 200,
    holding_cost: 35,
    stockout_penalty: 25,
    is_perishable: 0,
    base_weekly_demand: 215
  },
  {
    product_id: 2,
    sku: 'ELC-102',
    product_name: 'Wireless Earbuds Pro',
    category: 'Electronics',
    sub_category: 'Audio',
    supplier_name: 'NileTech Distribution',
    unit_cost: 95,
    selling_price: 185,
    holding_cost: 18,
    stockout_penalty: 35,
    is_perishable: 0,
    base_weekly_demand: 250
  },
  {
    product_id: 3,
    sku: 'ELC-103',
    product_name: 'Portable Power Bank 20K',
    category: 'Electronics',
    sub_category: 'Accessories',
    supplier_name: 'Cairo Gadgets Co.',
    unit_cost: 70,
    selling_price: 135,
    holding_cost: 12,
    stockout_penalty: 20,
    is_perishable: 0,
    base_weekly_demand: 235
  },
  {
    product_id: 4,
    sku: 'GRC-201',
    product_name: 'Organic Dairy & Cheese Box',
    category: 'Fresh Grocery',
    sub_category: 'Dairy',
    supplier_name: 'Delta Fresh Farms',
    unit_cost: 55,
    selling_price: 110,
    holding_cost: 42,
    stockout_penalty: 20,
    is_perishable: 1,
    base_weekly_demand: 210
  },
  {
    product_id: 5,
    sku: 'GRC-202',
    product_name: 'Artisan Bakery Assortment',
    category: 'Fresh Grocery',
    sub_category: 'Bakery',
    supplier_name: 'Golden Wheat Bakery',
    unit_cost: 40,
    selling_price: 85,
    holding_cost: 34,
    stockout_penalty: 18,
    is_perishable: 1,
    base_weekly_demand: 245
  },
  {
    product_id: 6,
    sku: 'GRC-203',
    product_name: 'Cold-Pressed Juice Pack',
    category: 'Fresh Grocery',
    sub_category: 'Beverages',
    supplier_name: 'Delta Fresh Farms',
    unit_cost: 48,
    selling_price: 98,
    holding_cost: 36,
    stockout_penalty: 22,
    is_perishable: 1,
    base_weekly_demand: 190
  },
  {
    product_id: 7,
    sku: 'HOM-301',
    product_name: 'Digital Air Fryer 5L',
    category: 'Home Appliances',
    sub_category: 'Kitchen',
    supplier_name: 'ModernHome Imports',
    unit_cost: 260,
    selling_price: 420,
    holding_cost: 55,
    stockout_penalty: 50,
    is_perishable: 0,
    base_weekly_demand: 180
  },
  {
    product_id: 8,
    sku: 'HOM-302',
    product_name: 'Smart Espresso Maker',
    category: 'Home Appliances',
    sub_category: 'Coffee Systems',
    supplier_name: 'ModernHome Imports',
    unit_cost: 310,
    selling_price: 490,
    holding_cost: 75,
    stockout_penalty: 45,
    is_perishable: 0,
    base_weekly_demand: 165
  },
  {
    product_id: 9,
    sku: 'HOM-303',
    product_name: 'Robot Vacuum Lite',
    category: 'Home Appliances',
    sub_category: 'Cleaning',
    supplier_name: 'Alexandria Smart Living',
    unit_cost: 380,
    selling_price: 610,
    holding_cost: 95,
    stockout_penalty: 60,
    is_perishable: 0,
    base_weekly_demand: 150
  },
  {
    product_id: 10,
    sku: 'PRC-401',
    product_name: 'Herbal Skincare Bundle',
    category: 'Personal Care',
    sub_category: 'Skincare',
    supplier_name: 'Oasis Botanics',
    unit_cost: 80,
    selling_price: 165,
    holding_cost: 28,
    stockout_penalty: 30,
    is_perishable: 1,
    base_weekly_demand: 225
  },
  {
    product_id: 11,
    sku: 'PRC-402',
    product_name: 'Electric Grooming Kit',
    category: 'Personal Care',
    sub_category: 'Grooming',
    supplier_name: 'Cairo Gadgets Co.',
    unit_cost: 110,
    selling_price: 210,
    holding_cost: 20,
    stockout_penalty: 35,
    is_perishable: 0,
    base_weekly_demand: 205
  },
  {
    product_id: 12,
    sku: 'PRC-403',
    product_name: 'Aroma Diffuser Set',
    category: 'Personal Care',
    sub_category: 'Wellness',
    supplier_name: 'Oasis Botanics',
    unit_cost: 65,
    selling_price: 140,
    holding_cost: 15,
    stockout_penalty: 25,
    is_perishable: 0,
    base_weekly_demand: 185
  }
];

const STORES = [
  {
    store_id: 1,
    store_code: 'STR-CAI',
    store_name: 'Cairo Flagship Store',
    city: 'Cairo',
    region: 'Greater Cairo',
    store_size: 'Large',
    demand_multiplier: 1.15
  },
  {
    store_id: 2,
    store_code: 'STR-GIZ',
    store_name: 'Giza Mall Branch',
    city: 'Giza',
    region: 'Greater Cairo',
    store_size: 'Large',
    demand_multiplier: 1.05
  },
  {
    store_id: 3,
    store_code: 'STR-ALX',
    store_name: 'Alexandria Corniche',
    city: 'Alexandria',
    region: 'Delta & Coast',
    store_size: 'Medium',
    demand_multiplier: 1.0
  },
  {
    store_id: 4,
    store_code: 'STR-MNS',
    store_name: 'Mansoura Delta Plaza',
    city: 'Mansoura',
    region: 'Delta & Coast',
    store_size: 'Medium',
    demand_multiplier: 0.92
  },
  {
    store_id: 5,
    store_code: 'STR-MIN',
    store_name: 'Minia Central Branch',
    city: 'Minia',
    region: 'Upper Egypt',
    store_size: 'Small',
    demand_multiplier: 0.88
  }
];

const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
];

function getSeason(month) {
  if (month === 12 || month <= 2) return 'Winter';
  if (month <= 5) return 'Spring';
  if (month <= 8) return 'Summer';
  return 'Autumn';
}

function generateDates() {
  const dates = [];
  // 104 weekly replenishment cycles across 2025 and 2026
  const start = new Date(Date.UTC(2025, 0, 6));
  for (let i = 0; i < 104; i++) {
    const dt = new Date(start.getTime() + i * 7 * 86400000);
    const year = dt.getUTCFullYear();
    const month = dt.getUTCMonth() + 1;
    const day = dt.getUTCDate();
    const iso = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    const quarterNum = Math.ceil(month / 3);
    const weekOfYear = (i % 52) + 1;
    const isPeak = month === 3 || month === 4 || month === 11 || month === 12 ? 1 : 0;
    dates.push({
      date_id: i + 1,
      week_start_date: iso,
      year,
      quarter: `Q${quarterNum}`,
      month,
      month_name: MONTH_NAMES[month - 1],
      week_of_year: weekOfYear,
      season: getSeason(month),
      is_peak_season: isPeak
    });
  }
  return dates;
}

function pickDemandRegime(rng, dateRow, product, store) {
  // Base regime probabilities shift upward during peak seasons or larger stores
  let pLow = 0.27;
  let pMed = 0.45;
  if (dateRow.is_peak_season === 1) {
    pLow = 0.14;
    pMed = 0.42;
  } else if (dateRow.season === 'Summer' && product.category === 'Fresh Grocery') {
    pLow = 0.18;
    pMed = 0.46;
  }
  if (store.store_size === 'Large') {
    pLow = Math.max(0.12, pLow - 0.04);
  } else if (store.store_size === 'Small') {
    pLow = Math.min(0.38, pLow + 0.05);
  }

  const r = rng();
  if (r < pLow) return 'Low';
  if (r < pLow + pMed) return 'Medium';
  return 'High';
}

function generateDataset() {
  const rng = createRng(20262027);
  const dates = generateDates();
  const factRows = [];
  const orderBuckets = [100, 200, 300, 400];

  for (const d of dates) {
    for (const s of STORES) {
      for (const p of PRODUCTS) {
        const regime = pickDemandRegime(rng, d, p, s);
        const regimeFactor = regime === 'Low' ? 0.52 : regime === 'Medium' ? 1.02 : 1.56;
        const seasonalBump = d.is_peak_season === 1 ? 1.08 : 0.97;
        const noise = 0.90 + rng() * 0.22;

        const rawDemand = p.base_weekly_demand * s.demand_multiplier * regimeFactor * seasonalBump * noise;
        const demandQty = Math.max(40, Math.round(rawDemand / 5) * 5);

        // Historical store managers ordered imperfectly around standard replenishment tiers
        const heuristicIndex = Math.min(
          orderBuckets.length - 1,
          Math.max(
            0,
            Math.round((p.base_weekly_demand * s.demand_multiplier - 100) / 100) +
              (d.is_peak_season === 1 ? 1 : 0) +
              (rng() < 0.28 ? -1 : rng() > 0.72 ? 1 : 0)
          )
        );
        const orderedQty = orderBuckets[heuristicIndex];

        const soldQty = Math.min(orderedQty, demandQty);
        const leftoverQty = Math.max(orderedQty - demandQty, 0);
        const unmetDemandQty = Math.max(demandQty - orderedQty, 0);

        const revenue = Number((soldQty * p.selling_price).toFixed(2));
        const purchaseCost = Number((orderedQty * p.unit_cost).toFixed(2));
        const holdingWasteCost = Number((leftoverQty * p.holding_cost).toFixed(2));
        const stockoutPenaltyCost = Number((unmetDemandQty * p.stockout_penalty).toFixed(2));
        const netProfit = Number(
          (revenue - purchaseCost - holdingWasteCost - stockoutPenaltyCost).toFixed(2)
        );

        factRows.push({
          date_id: d.date_id,
          store_id: s.store_id,
          product_id: p.product_id,
          ordered_qty: orderedQty,
          demand_qty: demandQty,
          sold_qty: soldQty,
          leftover_qty: leftoverQty,
          unmet_demand_qty: unmetDemandQty,
          demand_regime: regime,
          revenue,
          purchase_cost: purchaseCost,
          holding_waste_cost: holdingWasteCost,
          stockout_penalty_cost: stockoutPenaltyCost,
          net_profit: netProfit
        });
      }
    }
  }

  writeCsv('products.csv', Object.keys(PRODUCTS[0]), PRODUCTS);
  writeCsv('stores.csv', Object.keys(STORES[0]), STORES);
  writeCsv('dates.csv', Object.keys(dates[0]), dates);
  writeCsv('fact_inventory_sales.csv', Object.keys(factRows[0]), factRows);

  return {
    productsCount: PRODUCTS.length,
    storesCount: STORES.length,
    datesCount: dates.length,
    factCount: factRows.length
  };
}

if (require.main === module) {
  const summary = generateDataset();
  console.log('Generated deterministic retail inventory dataset:', summary);
}

module.exports = { generateDataset };
