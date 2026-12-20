/* ==========================================================================
   Smart Inventory Replenishment DSS - Constants & Raw Dataset (240 Records)
   Course: IS431 Decision Support Systems
   ========================================================================== */

window.INVENTORY_DSS = {
  // 1. Dataset Metadata
  META: {
    PROJECT_TITLE: "Smart Inventory Replenishment DSS",
    COURSE: "IS431 Decision Support Systems",
    TOTAL_RECORDS: 240,
    TOTAL_UNITS_SOLD: 41255,
    TOTAL_REVENUE: 2214650,
    YEAR: 2026
  },

  // 1B. Backend API Configuration (Python Flask/FastAPI Integration with Local Fallback)
  API_CONFIG: {
    BASE_URL: "http://127.0.0.1:5000",
    ENDPOINTS: {
      OVERVIEW: "/api/overview",
      OLAP: "/api/olap",
      DECISION: "/api/decision/evaluate"
    }
  },

  // 2. Products Catalog, Pricing & Cost Parameters (6 Products)
  PRODUCTS: [
    {
      product_id: "PRD-101",
      product_name: "Wireless Mouse",
      category: "Peripherals",
      unit_price: 25.0,
      unit_cost: 15.0,
      holding_cost_per_unit: 2.0,
      stockout_penalty_per_unit: 5.0,
      total_units: 8030,
      total_revenue: 200750,
      demand_means: { Low: 106.4, Medium: 190.0, High: 280.0 }
    },
    {
      product_id: "PRD-102",
      product_name: "Mechanical Keyboard",
      category: "Peripherals",
      unit_price: 60.0,
      unit_cost: 38.0,
      holding_cost_per_unit: 4.0,
      stockout_penalty_per_unit: 10.0,
      total_units: 6255,
      total_revenue: 375300,
      demand_means: { Low: 93.8, Medium: 156.8, High: 224.1 }
    },
    {
      product_id: "PRD-103",
      product_name: "USB-C Multiport Hub",
      category: "Accessories",
      unit_price: 35.0,
      unit_cost: 20.0,
      holding_cost_per_unit: 2.5,
      stockout_penalty_per_unit: 6.0,
      total_units: 8510,
      total_revenue: 297850,
      demand_means: { Low: 130.6, Medium: 207.1, High: 298.5 }
    },
    {
      product_id: "PRD-104",
      product_name: "Noise-Cancelling Headset",
      category: "Audio",
      unit_price: 85.0,
      unit_cost: 52.0,
      holding_cost_per_unit: 5.5,
      stockout_penalty_per_unit: 14.0,
      total_units: 5595,
      total_revenue: 475575,
      demand_means: { Low: 83.0, Medium: 132.2, High: 198.8 }
    },
    {
      product_id: "PRD-105",
      product_name: "1080p HD Webcam",
      category: "Video",
      unit_price: 45.0,
      unit_cost: 27.0,
      holding_cost_per_unit: 3.0,
      stockout_penalty_per_unit: 8.0,
      total_units: 7140,
      total_revenue: 321300,
      demand_means: { Low: 99.5, Medium: 166.7, High: 243.0 }
    },
    {
      product_id: "PRD-106",
      product_name: "Portable SSD 1TB",
      category: "Storage",
      unit_price: 95.0,
      unit_cost: 65.0,
      holding_cost_per_unit: 6.0,
      stockout_penalty_per_unit: 15.0,
      total_units: 5725,
      total_revenue: 543875,
      demand_means: { Low: 90.0, Medium: 144.2, High: 211.7 }
    }
  ],

  // 3. Stores & Geographic Regions (4 Stores in 3 Regions)
  STORES: [
    { store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", total_units: 12050, total_revenue: 638675 },
    { store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", total_units: 10325, total_revenue: 560950 },
    { store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", total_units: 10015, total_revenue: 538975 },
    { store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", total_units: 8865, total_revenue: 476050 }
  ],

  // 4. Time Periods: Quarters & Months (2026-01 to 2026-11)
  PERIODS: {
    QUARTERS: [
      { quarter: "Q1", total_units: 11530, total_revenue: 600475 },
      { quarter: "Q2", total_units: 11855, total_revenue: 630075 },
      { quarter: "Q3", total_units: 12360, total_revenue: 660675 },
      { quarter: "Q4", total_units: 5510, total_revenue: 323425 }
    ],
    MONTHS: [
      { month: "2026-01", quarter: "Q1", units: 3585, revenue: 183000 },
      { month: "2026-02", quarter: "Q1", units: 4035, revenue: 205950 },
      { month: "2026-03", quarter: "Q1", units: 3910, revenue: 211525 },
      { month: "2026-04", quarter: "Q2", units: 3660, revenue: 202750 },
      { month: "2026-05", quarter: "Q2", units: 4215, revenue: 219600 },
      { month: "2026-06", quarter: "Q2", units: 3980, revenue: 207725 },
      { month: "2026-07", quarter: "Q3", units: 4480, revenue: 243150 },
      { month: "2026-08", quarter: "Q3", units: 3705, revenue: 190150 },
      { month: "2026-09", quarter: "Q3", units: 4175, revenue: 227375 },
      { month: "2026-10", quarter: "Q4", units: 3775, revenue: 202550 },
      { month: "2026-11", quarter: "Q4", units: 1735, revenue: 120875 }
    ]
  },

  // 5. Decision Modeling Defaults
  DECISION_CONFIG: {
    ORDER_ALTERNATIVES: [100, 150, 200, 250, 300],
    STATES_OF_NATURE: ["Low", "Medium", "High"]
  },

  // 6. Empirical Probabilities from 240 Records (64 Low, 104 Medium, 72 High)
  HISTORICAL_PROBABILITIES: {
    Low: 0.2667,
    Medium: 0.4333,
    High: 0.3000
  },

  // 7. Dynamic Chart Builder Dimensions & Metrics
  CHART_AXES: {
    X_DIMENSIONS: [
      { key: "product_name", label: "Product" },
      { key: "category", label: "Category" },
      { key: "store_name", label: "Store Branch" },
      { key: "region", label: "Region" },
      { key: "quarter", label: "Quarter" },
      { key: "month", label: "Month" },
      { key: "demand_regime", label: "Demand Regime" }
    ],
    Y_METRICS: [
      { key: "total_revenue", label: "Total Revenue" },
      { key: "total_units", label: "Total Units" },
      { key: "gross_profit", label: "Gross Profit" },
      { key: "avg_units", label: "Avg Units" }
    ]
  },

  // 7B. Decision Engine Defaults & Field Aliases (mirrors backend/decision_service.py)
  ECONOMICS_DEFAULTS: {
    UNIT_PRICE: 100.0,        // used when product has no price
    UNIT_COST_RATIO: 0.65,    // unit_cost = unit_price * 0.65 when cost is missing
    HOLDING_COST: 2.0,
    STOCKOUT_PENALTY: 5.0,
    SALVAGE_RATIO: 0.5        // salvage_value = unit_cost * 0.5 when salvage is missing
  },
  ECONOMICS_FIELD_ALIASES: {
    unit_price: ["unit_price", "selling_price", "price"],
    unit_cost: ["unit_cost", "cost_price", "cost"],
    holding_cost: ["holding_cost", "carrying_cost", "holding_cost_per_unit"],
    stockout_penalty: ["stockout_penalty", "shortage_cost", "stockout_penalty_per_unit"],
    salvage_value: ["salvage_value", "salvage_price"]
  },

  // 7C. OLAP Engine Configuration (mirrors backend/olap_service.py)
  OLAP_CONFIG: {
    ROLLUP_GROUPS: ["region_quarter", "region", "quarter", "product"],
    DEFAULT_ROLLUP: "region_quarter",
    DEFAULT_DRILLDOWN_QUARTER: "Q3",
    SLICE_DIMENSIONS: ["product_id", "product_name", "store_id", "store_name", "region", "quarter", "category", "month", "demand_regime"],
    DICE_KEYS: ["products", "stores", "quarters", "regions"],
    FIELD_ALIASES: {
      product_id: ["product_id", "prod_id", "sku"],
      product_name: ["product_name", "product", "item_name"],
      store_id: ["store_id", "branch_id"],
      store_name: ["store_name", "store", "branch", "branch_name"],
      region: ["region", "area", "governorate"],
      quarter: ["quarter", "qtr", "period"],
      total_units: ["total_units", "units_sold", "units", "quantity", "qty"],
      total_revenue: ["total_revenue", "revenue", "sales", "amount"]
    }
  },

  // 8. Complete Raw Sales Dataset (240 Records)
  RAW_DATA: [
    { sale_id: 1, date: "2026-01-02", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 290, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 2, date: "2026-01-03", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 235, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 3, date: "2026-01-03", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 95, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 4, date: "2026-01-07", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 105, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 5, date: "2026-01-07", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 185, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 6, date: "2026-01-07", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 110, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 7, date: "2026-01-09", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 210, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 8, date: "2026-01-10", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 70, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 9, date: "2026-01-13", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 235, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 10, date: "2026-01-13", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 205, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 11, date: "2026-01-16", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 185, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 12, date: "2026-01-17", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 170, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 13, date: "2026-01-18", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 85, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 14, date: "2026-01-19", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 165, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 15, date: "2026-01-21", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 120, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 16, date: "2026-01-22", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 105, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 17, date: "2026-01-22", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 130, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 18, date: "2026-01-23", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 270, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 19, date: "2026-01-25", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 150, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 20, date: "2026-01-26", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 135, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 21, date: "2026-01-27", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 100, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 22, date: "2026-01-31", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 105, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 23, date: "2026-01-31", year: 2026, quarter: "Q1", month: "2026-01", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 125, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 24, date: "2026-02-01", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 150, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 25, date: "2026-02-03", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 300, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 26, date: "2026-02-04", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 195, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 27, date: "2026-02-06", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 290, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 28, date: "2026-02-08", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 175, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 29, date: "2026-02-09", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 95, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 30, date: "2026-02-10", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 90, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 31, date: "2026-02-11", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 145, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 32, date: "2026-02-11", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 185, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 33, date: "2026-02-13", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 240, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 34, date: "2026-02-16", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 140, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 35, date: "2026-02-16", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 145, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 36, date: "2026-02-16", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 240, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 37, date: "2026-02-18", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 100, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 38, date: "2026-02-21", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 215, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 39, date: "2026-02-21", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 180, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 40, date: "2026-02-23", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 105, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 41, date: "2026-02-24", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 285, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 42, date: "2026-02-24", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 155, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 43, date: "2026-02-26", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 155, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 44, date: "2026-02-28", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 210, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 45, date: "2026-02-28", year: 2026, quarter: "Q1", month: "2026-02", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 240, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 46, date: "2026-03-02", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 95, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 47, date: "2026-03-04", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 215, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 48, date: "2026-03-04", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 180, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 49, date: "2026-03-07", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 210, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 50, date: "2026-03-08", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 100, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 51, date: "2026-03-10", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 115, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 52, date: "2026-03-11", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 155, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 53, date: "2026-03-11", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 245, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 54, date: "2026-03-14", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 170, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 55, date: "2026-03-15", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 80, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 56, date: "2026-03-16", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 365, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 57, date: "2026-03-17", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 120, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 58, date: "2026-03-19", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 235, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 59, date: "2026-03-19", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 280, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 60, date: "2026-03-22", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 255, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 61, date: "2026-03-23", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 240, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 62, date: "2026-03-25", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 125, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 63, date: "2026-03-26", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 75, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 64, date: "2026-03-27", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 180, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 65, date: "2026-03-28", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 160, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 66, date: "2026-03-29", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 115, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 67, date: "2026-03-31", year: 2026, quarter: "Q1", month: "2026-03", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 195, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 68, date: "2026-04-01", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 90, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 69, date: "2026-04-01", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 175, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 70, date: "2026-04-04", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 200, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 71, date: "2026-04-05", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 170, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 72, date: "2026-04-06", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 115, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 73, date: "2026-04-07", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 190, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 74, date: "2026-04-08", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 195, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 75, date: "2026-04-09", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 100, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 76, date: "2026-04-12", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 220, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 77, date: "2026-04-13", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 105, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 78, date: "2026-04-14", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 225, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 79, date: "2026-04-17", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 165, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 80, date: "2026-04-17", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 85, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 81, date: "2026-04-17", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 245, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 82, date: "2026-04-20", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 215, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 83, date: "2026-04-21", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 135, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 84, date: "2026-04-21", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 160, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 85, date: "2026-04-25", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 95, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 86, date: "2026-04-25", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 125, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 87, date: "2026-04-27", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 125, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 88, date: "2026-04-29", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 105, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 89, date: "2026-04-29", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 235, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 90, date: "2026-04-30", year: 2026, quarter: "Q2", month: "2026-04", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 185, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 91, date: "2026-05-03", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 150, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 92, date: "2026-05-03", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 170, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 93, date: "2026-05-04", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 220, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 94, date: "2026-05-07", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 225, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 95, date: "2026-05-07", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 85, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 96, date: "2026-05-08", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 135, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 97, date: "2026-05-09", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 320, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 98, date: "2026-05-11", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 185, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 99, date: "2026-05-12", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 290, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 100, date: "2026-05-14", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 240, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 101, date: "2026-05-16", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 160, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 102, date: "2026-05-17", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 110, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 103, date: "2026-05-18", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 80, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 104, date: "2026-05-19", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 135, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 105, date: "2026-05-21", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 125, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 106, date: "2026-05-22", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 225, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 107, date: "2026-05-22", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 190, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 108, date: "2026-05-23", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 240, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 109, date: "2026-05-25", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 160, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 110, date: "2026-05-27", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 150, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 111, date: "2026-05-28", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 135, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 112, date: "2026-05-30", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 65, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 113, date: "2026-05-30", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 175, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 114, date: "2026-05-31", year: 2026, quarter: "Q2", month: "2026-05", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 245, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 115, date: "2026-06-04", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 245, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 116, date: "2026-06-05", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 205, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 117, date: "2026-06-05", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 165, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 118, date: "2026-06-06", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 95, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 119, date: "2026-06-09", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 125, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 120, date: "2026-06-09", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 110, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 121, date: "2026-06-11", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 340, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 122, date: "2026-06-13", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 275, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 123, date: "2026-06-13", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 125, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 124, date: "2026-06-14", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 175, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 125, date: "2026-06-16", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 275, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 126, date: "2026-06-16", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 155, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 127, date: "2026-06-18", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 215, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 128, date: "2026-06-21", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 80, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 129, date: "2026-06-22", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 360, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 130, date: "2026-06-24", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 195, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 131, date: "2026-06-24", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 230, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 132, date: "2026-06-26", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 105, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 133, date: "2026-06-28", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 235, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 134, date: "2026-06-28", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 145, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 135, date: "2026-06-30", year: 2026, quarter: "Q2", month: "2026-06", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 125, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 136, date: "2026-07-01", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 175, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 137, date: "2026-07-02", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 300, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 138, date: "2026-07-02", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 170, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 139, date: "2026-07-04", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 245, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 140, date: "2026-07-07", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 215, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 141, date: "2026-07-07", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 235, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 142, date: "2026-07-08", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 135, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 143, date: "2026-07-09", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 125, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 144, date: "2026-07-10", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 125, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 145, date: "2026-07-12", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 215, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 146, date: "2026-07-14", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 260, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 147, date: "2026-07-15", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 95, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 148, date: "2026-07-18", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 95, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 149, date: "2026-07-18", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 245, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 150, date: "2026-07-20", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 145, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 151, date: "2026-07-20", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 95, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 152, date: "2026-07-22", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 135, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 153, date: "2026-07-23", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 380, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 154, date: "2026-07-26", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 205, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 155, date: "2026-07-26", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 285, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 156, date: "2026-07-28", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 155, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 157, date: "2026-07-29", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 105, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 158, date: "2026-07-30", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 125, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 159, date: "2026-07-31", year: 2026, quarter: "Q3", month: "2026-07", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 215, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 160, date: "2026-08-03", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 60, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 161, date: "2026-08-03", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 165, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 162, date: "2026-08-04", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 200, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 163, date: "2026-08-07", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 250, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 164, date: "2026-08-08", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 145, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 165, date: "2026-08-08", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 155, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 166, date: "2026-08-11", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 160, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 167, date: "2026-08-11", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 75, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 168, date: "2026-08-11", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 60, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 169, date: "2026-08-14", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 325, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 170, date: "2026-08-15", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 175, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 171, date: "2026-08-15", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 185, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 172, date: "2026-08-18", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 90, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 173, date: "2026-08-18", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 180, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 174, date: "2026-08-21", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 145, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 175, date: "2026-08-23", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 160, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 176, date: "2026-08-23", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 140, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 177, date: "2026-08-25", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 215, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 178, date: "2026-08-25", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 135, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 179, date: "2026-08-27", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 260, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 180, date: "2026-08-28", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 125, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 181, date: "2026-08-31", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 160, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 182, date: "2026-08-31", year: 2026, quarter: "Q3", month: "2026-08", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 140, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 183, date: "2026-09-02", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 190, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 184, date: "2026-09-04", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 180, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 185, date: "2026-09-04", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 85, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 186, date: "2026-09-05", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 95, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 187, date: "2026-09-06", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 105, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 188, date: "2026-09-08", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 80, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 189, date: "2026-09-08", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 220, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 190, date: "2026-09-12", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 210, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 191, date: "2026-09-12", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 135, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 192, date: "2026-09-13", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 90, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 193, date: "2026-09-16", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 330, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 194, date: "2026-09-16", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 180, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 195, date: "2026-09-17", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 285, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 196, date: "2026-09-18", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 225, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 197, date: "2026-09-19", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 190, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 198, date: "2026-09-21", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 180, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 199, date: "2026-09-23", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 220, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 200, date: "2026-09-23", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 200, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 201, date: "2026-09-24", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 160, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 202, date: "2026-09-26", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 230, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 203, date: "2026-09-28", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 155, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 204, date: "2026-09-29", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 225, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 205, date: "2026-09-30", year: 2026, quarter: "Q3", month: "2026-09", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 205, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 206, date: "2026-10-03", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 155, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 207, date: "2026-10-03", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 200, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 208, date: "2026-10-04", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Medium", units_sold: 110, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 209, date: "2026-10-06", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 185, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 210, date: "2026-10-07", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 180, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 211, date: "2026-10-08", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 255, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 212, date: "2026-10-11", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 85, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 213, date: "2026-10-11", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 100, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 214, date: "2026-10-13", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 130, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 215, date: "2026-10-14", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 165, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 216, date: "2026-10-15", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 80, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 217, date: "2026-10-18", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Medium", units_sold: 190, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 218, date: "2026-10-19", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 125, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 219, date: "2026-10-19", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "Low", units_sold: 125, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 220, date: "2026-10-20", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-101", product_name: "Wireless Mouse", category: "Peripherals", demand_regime: "High", units_sold: 210, unit_price: 25.0, unit_cost: 15.0, holding_cost_per_unit: 2.0, stockout_penalty_per_unit: 5.0 },
    { sale_id: 221, date: "2026-10-23", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Low", units_sold: 125, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 222, date: "2026-10-24", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "Medium", units_sold: 155, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 223, date: "2026-10-25", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 200, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 224, date: "2026-10-26", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-102", product_name: "Mechanical Keyboard", category: "Peripherals", demand_regime: "High", units_sold: 245, unit_price: 60.0, unit_cost: 38.0, holding_cost_per_unit: 4.0, stockout_penalty_per_unit: 10.0 },
    { sale_id: 225, date: "2026-10-28", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 210, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 226, date: "2026-10-29", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "High", units_sold: 320, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 227, date: "2026-10-30", year: 2026, quarter: "Q4", month: "2026-10", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Medium", units_sold: 225, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 228, date: "2026-11-01", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-103", product_name: "USB-C Multiport Hub", category: "Accessories", demand_regime: "Low", units_sold: 105, unit_price: 35.0, unit_cost: 20.0, holding_cost_per_unit: 2.5, stockout_penalty_per_unit: 6.0 },
    { sale_id: 229, date: "2026-11-03", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 90, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 230, date: "2026-11-03", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 70, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 231, date: "2026-11-04", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "Low", units_sold: 85, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 232, date: "2026-11-07", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-104", product_name: "Noise-Cancelling Headset", category: "Audio", demand_regime: "High", units_sold: 170, unit_price: 85.0, unit_cost: 52.0, holding_cost_per_unit: 5.5, stockout_penalty_per_unit: 14.0 },
    { sale_id: 233, date: "2026-11-07", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "High", units_sold: 270, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 234, date: "2026-11-07", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Medium", units_sold: 190, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 235, date: "2026-11-09", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 115, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 236, date: "2026-11-10", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-105", product_name: "1080p HD Webcam", category: "Video", demand_regime: "Low", units_sold: 95, unit_price: 45.0, unit_cost: 27.0, holding_cost_per_unit: 3.0, stockout_penalty_per_unit: 8.0 },
    { sale_id: 237, date: "2026-11-11", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-01", store_name: "Cairo Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 110, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 238, date: "2026-11-14", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-02", store_name: "Giza Branch", region: "Greater Cairo", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Medium", units_sold: 170, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 239, date: "2026-11-14", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-03", store_name: "Alex Branch", region: "North Coast", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "Low", units_sold: 85, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 },
    { sale_id: 240, date: "2026-11-17", year: 2026, quarter: "Q4", month: "2026-11", store_id: "ST-04", store_name: "Mansoura Branch", region: "Delta", product_id: "PRD-106", product_name: "Portable SSD 1TB", category: "Storage", demand_regime: "High", units_sold: 180, unit_price: 95.0, unit_cost: 65.0, holding_cost_per_unit: 6.0, stockout_penalty_per_unit: 15.0 }
  ]
};

/* ==========================================================================
   9. Local Analytics Engine (JS port of decision_service.py + olap_service.py)
      Used as the local fallback when the Python API is unreachable.
   ========================================================================== */
(function (DSS) {
  "use strict";

  const STATES = DSS.DECISION_CONFIG.STATES_OF_NATURE; // ["Low", "Medium", "High"]
  const ECON = DSS.ECONOMICS_DEFAULTS;
  const ECON_ALIASES = DSS.ECONOMICS_FIELD_ALIASES;
  const OLAP = DSS.OLAP_CONFIG;

  /* ---------- Shared helpers ---------- */

  // _to_float
  function toFloat(value, defaultValue = 0.0) {
    if (value === null || value === undefined || value === "") return defaultValue;
    const cleaned = String(value).replace(/,/g, "").trim();
    if (cleaned === "") return defaultValue;
    const n = Number(cleaned);
    return Number.isFinite(n) ? n : defaultValue;
  }

  // round(x, 2)
  function round2(x) {
    return Math.round((x + Number.EPSILON) * 100) / 100;
  }

  // Python "a or b or c": first truthy value among the given keys
  function firstTruthy(obj, keys) {
    for (const k of keys) {
      if (obj && obj[k]) return obj[k];
    }
    return undefined;
  }

  // _pick_field: case-insensitive lookup, skips null / ""
  function pickField(row, candidates, defaultValue = "") {
    const lowerMap = {};
    Object.keys(row || {}).forEach((k) => {
      lowerMap[String(k).trim().toLowerCase()] = row[k];
    });
    for (const name of candidates) {
      const key = name.trim().toLowerCase();
      if (key in lowerMap && lowerMap[key] !== null && lowerMap[key] !== undefined && lowerMap[key] !== "") {
        return lowerMap[key];
      }
    }
    return defaultValue;
  }

  // Python max()/min() with key: returns the FIRST best row on ties
  function pickBest(rows, key, mode) {
    return rows.reduce((best, r) => {
      if (best === null) return r;
      return mode === "max" ? (r[key] > best[key] ? r : best) : (r[key] < best[key] ? r : best);
    }, null);
  }

  /* ---------- DECISION ENGINE (decision_service.py) ---------- */

  function extractProductEconomics(product) {
    const unitPrice = toFloat(firstTruthy(product, ECON_ALIASES.unit_price), ECON.UNIT_PRICE);
    const unitCost = toFloat(firstTruthy(product, ECON_ALIASES.unit_cost), unitPrice * ECON.UNIT_COST_RATIO);
    const holdingCost = toFloat(firstTruthy(product, ECON_ALIASES.holding_cost), ECON.HOLDING_COST);
    const stockoutPenalty = toFloat(firstTruthy(product, ECON_ALIASES.stockout_penalty), ECON.STOCKOUT_PENALTY);
    const salvageValue = toFloat(firstTruthy(product, ECON_ALIASES.salvage_value), unitCost * ECON.SALVAGE_RATIO);
    return {
      unit_price: unitPrice,
      unit_cost: unitCost,
      holding_cost: holdingCost,
      stockout_penalty: stockoutPenalty,
      salvage_value: salvageValue
    };
  }

  function calculateSinglePayoff(orderQty, demand, econ) {
    const q = toFloat(orderQty, 0.0);
    const d = toFloat(demand, 0.0);

    const soldUnits = Math.min(q, d);
    const leftoverUnits = Math.max(0.0, q - d);
    const shortageUnits = Math.max(0.0, d - q);

    const revenue = soldUnits * econ.unit_price;
    const purchaseCost = q * econ.unit_cost;
    const holdingTotal = leftoverUnits * econ.holding_cost;
    const salvageTotal = leftoverUnits * econ.salvage_value;
    const stockoutTotal = shortageUnits * econ.stockout_penalty;

    return round2(revenue + salvageTotal - purchaseCost - holdingTotal - stockoutTotal);
  }

  function buildPayoffMatrix(product, orderAlternatives, demands) {
    const econ = extractProductEconomics(product);
    return (orderAlternatives || []).map((qty) => {
      const qVal = toFloat(qty, 0.0);
      const payoffs = {};
      STATES.forEach((state) => {
        payoffs[state] = calculateSinglePayoff(qVal, toFloat((demands || {})[state], 0.0), econ);
      });
      return { orderQty: qVal, payoffs };
    });
  }

  function evaluateCriteria(matrixRows, probabilities) {
    if (!matrixRows || matrixRows.length === 0) {
      return { rows: [], maximinWinner: null, maximaxWinner: null, minimaxRegretWinner: null, emvWinner: null };
    }

    const probs = probabilities && Object.keys(probabilities).length ? probabilities : DSS.HISTORICAL_PROBABILITIES;
    const p = {};
    STATES.forEach((st) => { p[st] = toFloat(probs[st], 0.0); });

    const bestByState = {};
    STATES.forEach((st) => {
      bestByState[st] = Math.max(...matrixRows.map((row) => toFloat(row.payoffs[st], 0.0)));
    });

    const rows = matrixRows.map((row) => {
      const payoffs = {};
      const regrets = {};
      STATES.forEach((st) => {
        payoffs[st] = toFloat(row.payoffs[st], 0.0);
        regrets[st] = round2(bestByState[st] - payoffs[st]);
      });
      const values = STATES.map((st) => payoffs[st]);
      return {
        orderQty: row.orderQty,
        payoffs,
        regrets,
        minPayoff: round2(Math.min(...values)),
        maxPayoff: round2(Math.max(...values)),
        maxRegret: round2(Math.max(...STATES.map((st) => regrets[st]))),
        emv: round2(STATES.reduce((sum, st) => sum + payoffs[st] * p[st], 0))
      };
    });

    return {
      rows,
      maximinWinner: pickBest(rows, "minPayoff", "max"),
      maximaxWinner: pickBest(rows, "maxPayoff", "max"),
      minimaxRegretWinner: pickBest(rows, "maxRegret", "min"),
      emvWinner: pickBest(rows, "emv", "max")
    };
  }

  // Convenience: full evaluation for one product from PRODUCTS (local fallback for API DECISION endpoint)
  function getProduct(idOrName) {
    const key = String(idOrName || "").trim().toLowerCase();
    return DSS.PRODUCTS.find(
      (p) => p.product_id.toLowerCase() === key || p.product_name.toLowerCase() === key
    ) || null;
  }

  function evaluateProduct(idOrName, options = {}) {
    const product = getProduct(idOrName);
    if (!product) return null;
    const orderAlternatives = options.orderAlternatives || DSS.DECISION_CONFIG.ORDER_ALTERNATIVES;
    const demands = options.demands || product.demand_means;
    const matrix = buildPayoffMatrix(product, orderAlternatives, demands);
    return {
      product_id: product.product_id,
      product_name: product.product_name,
      economics: extractProductEconomics(product),
      demands,
      ...evaluateCriteria(matrix, options.probabilities)
    };
  }

  /* ---------- OLAP ENGINE (olap_service.py) ---------- */

  // load_raw_records equivalent: normalizes RAW_DATA (or any array of row objects, e.g. parsed CSV)
  function normalizeRecords(rawRows) {
    const A = OLAP.FIELD_ALIASES;
    return (rawRows || []).map((raw) => {
      const productId = String(pickField(raw, A.product_id, "")).trim();
      const storeId = String(pickField(raw, A.store_id, "")).trim();
      const units = toFloat(pickField(raw, A.total_units, 0.0));
      let revenue = toFloat(pickField(raw, A.total_revenue, 0.0));
      // RAW_DATA has no revenue column -> derive it from units * unit_price
      if (!revenue) revenue = units * toFloat(pickField(raw, ["unit_price", "price"], 0.0));

      return {
        product_id: productId,
        product_name: String(pickField(raw, A.product_name, productId)).trim(),
        store_id: storeId,
        store_name: String(pickField(raw, A.store_name, storeId)).trim(),
        region: String(pickField(raw, A.region, "Unknown")).trim(),
        quarter: String(pickField(raw, A.quarter, "Unknown")).trim(),
        category: String(pickField(raw, ["category"], "")).trim(),
        month: String(pickField(raw, ["month"], "")).trim(),
        demand_regime: String(pickField(raw, ["demand_regime"], "")).trim(),
        total_units: units,
        total_revenue: revenue,
        raw
      };
    });
  }

  function aggregateRows(records, keyFn, labelFn) {
    const grouped = new Map();
    records.forEach((rec) => {
      const k = JSON.stringify(keyFn(rec));
      if (!grouped.has(k)) grouped.set(k, { label: labelFn(rec), total_units: 0.0, total_revenue: 0.0 });
      const g = grouped.get(k);
      g.total_units += rec.total_units;
      g.total_revenue += rec.total_revenue;
    });
    return Array.from(grouped.values()).map((item) => ({
      label: item.label,
      total_units: round2(item.total_units),
      total_revenue: round2(item.total_revenue)
    }));
  }

  const prodLabel = (r) => r.product_name || r.product_id;
  const storeLabel = (r) => r.store_name || r.store_id;
  const norm = (v) => String(v ?? "").trim().toLowerCase();

  function runRollup(records, groupBy = OLAP.DEFAULT_ROLLUP) {
    if (groupBy === "region") return aggregateRows(records, (r) => r.region, (r) => r.region);
    if (groupBy === "quarter") return aggregateRows(records, (r) => r.quarter, (r) => r.quarter);
    if (groupBy === "product") {
      return aggregateRows(records, (r) => r.product_id || r.product_name, (r) => r.product_name || r.product_id);
    }
    return aggregateRows(records, (r) => [r.region, r.quarter], (r) => `${r.region} - ${r.quarter}`);
  }

  function runDrilldown(records, quarterFilter = OLAP.DEFAULT_DRILLDOWN_QUARTER) {
    let filtered = records;
    if (quarterFilter) {
      const q = norm(quarterFilter);
      filtered = records.filter((r) => norm(r.quarter) === q);
    }
    return aggregateRows(
      filtered,
      (r) => [r.quarter, r.region, storeLabel(r), prodLabel(r)],
      (r) => `${r.quarter} | ${r.region} | ${storeLabel(r)} | ${prodLabel(r)}`
    );
  }

  function runSlice(records, dimension, value) {
    const dim = norm(dimension);
    const val = norm(value);
    const filtered = records.filter((r) => norm(r[dim]) === val);
    return aggregateRows(
      filtered,
      (r) => [prodLabel(r), r.quarter],
      (r) => `${prodLabel(r)} (${r.quarter})`
    );
  }

  function runDice(records, diceParams = {}) {
    const toSet = (arr) => new Set((arr || []).map(norm));
    const products = toSet(diceParams.products);
    const stores = toSet(diceParams.stores);
    const quarters = toSet(diceParams.quarters);
    const regions = toSet(diceParams.regions);

    const matches = (r) => {
      if (products.size && !products.has(norm(r.product_id)) && !products.has(norm(r.product_name))) return false;
      if (stores.size && !stores.has(norm(r.store_id)) && !stores.has(norm(r.store_name))) return false;
      if (quarters.size && !quarters.has(norm(r.quarter))) return false;
      if (regions.size && !regions.has(norm(r.region))) return false;
      return true;
    };

    return aggregateRows(
      records.filter(matches),
      (r) => [prodLabel(r), storeLabel(r), r.quarter],
      (r) => `${prodLabel(r)} | ${storeLabel(r)} | ${r.quarter}`
    );
  }

  // Normalized records built once from RAW_DATA
  let cachedRecords = null;
  function getRecords() {
    if (!cachedRecords) cachedRecords = normalizeRecords(DSS.RAW_DATA);
    return cachedRecords;
  }

  /* ---------- Public API ---------- */
  DSS.UTILS = { toFloat, round2, pickField };

  DSS.DECISION_ENGINE = {
    extractProductEconomics,
    calculateSinglePayoff,
    buildPayoffMatrix,
    evaluateCriteria,
    getProduct,
    evaluateProduct
  };

  DSS.OLAP_ENGINE = {
    normalizeRecords,
    getRecords,
    aggregateRows,
    rollup: (groupBy) => runRollup(getRecords(), groupBy),
    drilldown: (quarter) => runDrilldown(getRecords(), quarter),
    slice: (dimension, value) => runSlice(getRecords(), dimension, value),
    dice: (params) => runDice(getRecords(), params),
    // raw versions that accept any records array
    runRollup,
    runDrilldown,
    runSlice,
    runDice
  };
})(window.INVENTORY_DSS);
