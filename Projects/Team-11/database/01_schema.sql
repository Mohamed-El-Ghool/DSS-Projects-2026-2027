-- ============================================================================
-- IS431 Decision Support Systems (DSS) Mini-Project
-- Project: Smart Inventory Replenishment DSS
-- Star Schema Definition (SQLite 3)
-- ============================================================================

PRAGMA foreign_keys = OFF;

DROP VIEW IF EXISTS vw_inventory_olap_cube;
DROP TABLE IF EXISTS Fact_Inventory_Sales;
DROP TABLE IF EXISTS Dim_Product;
DROP TABLE IF EXISTS Dim_Store;
DROP TABLE IF EXISTS Dim_Date;

PRAGMA foreign_keys = ON;

-- 1. Dimension Table: Dim_Product
CREATE TABLE Dim_Product (
    product_id          INTEGER PRIMARY KEY,
    sku                 TEXT NOT NULL UNIQUE,
    product_name        TEXT NOT NULL,
    category            TEXT NOT NULL,
    sub_category        TEXT NOT NULL,
    supplier_name       TEXT NOT NULL,
    unit_cost           REAL NOT NULL CHECK (unit_cost > 0),
    selling_price       REAL NOT NULL CHECK (selling_price > unit_cost),
    holding_cost        REAL NOT NULL CHECK (holding_cost >= 0),
    stockout_penalty    REAL NOT NULL CHECK (stockout_penalty >= 0),
    is_perishable       INTEGER NOT NULL CHECK (is_perishable IN (0, 1)),
    base_weekly_demand  INTEGER NOT NULL CHECK (base_weekly_demand > 0)
);

-- 2. Dimension Table: Dim_Store
CREATE TABLE Dim_Store (
    store_id            INTEGER PRIMARY KEY,
    store_code          TEXT NOT NULL UNIQUE,
    store_name          TEXT NOT NULL,
    city                TEXT NOT NULL,
    region              TEXT NOT NULL,
    store_size          TEXT NOT NULL CHECK (store_size IN ('Small', 'Medium', 'Large')),
    demand_multiplier   REAL NOT NULL CHECK (demand_multiplier > 0)
);

-- 3. Dimension Table: Dim_Date
CREATE TABLE Dim_Date (
    date_id             INTEGER PRIMARY KEY,
    week_start_date     TEXT NOT NULL UNIQUE,
    year                INTEGER NOT NULL,
    quarter             TEXT NOT NULL,
    month               INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name          TEXT NOT NULL,
    week_of_year        INTEGER NOT NULL,
    season              TEXT NOT NULL,
    is_peak_season      INTEGER NOT NULL CHECK (is_peak_season IN (0, 1))
);

-- 4. Fact Table: Fact_Inventory_Sales
CREATE TABLE Fact_Inventory_Sales (
    record_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    date_id                 INTEGER NOT NULL,
    store_id                INTEGER NOT NULL,
    product_id              INTEGER NOT NULL,
    ordered_qty             INTEGER NOT NULL CHECK (ordered_qty >= 0),
    demand_qty              INTEGER NOT NULL CHECK (demand_qty >= 0),
    sold_qty                INTEGER NOT NULL CHECK (sold_qty >= 0),
    leftover_qty            INTEGER NOT NULL CHECK (leftover_qty >= 0),
    unmet_demand_qty        INTEGER NOT NULL CHECK (unmet_demand_qty >= 0),
    demand_regime           TEXT NOT NULL CHECK (demand_regime IN ('Low', 'Medium', 'High')),
    revenue                 REAL NOT NULL,
    purchase_cost           REAL NOT NULL,
    holding_waste_cost      REAL NOT NULL,
    stockout_penalty_cost   REAL NOT NULL,
    net_profit              REAL NOT NULL,
    FOREIGN KEY (date_id) REFERENCES Dim_Date(date_id),
    FOREIGN KEY (store_id) REFERENCES Dim_Store(store_id),
    FOREIGN KEY (product_id) REFERENCES Dim_Product(product_id)
);

-- Performance Indexes for Star Joins & OLAP Slice/Dice
CREATE INDEX idx_fact_date ON Fact_Inventory_Sales(date_id);
CREATE INDEX idx_fact_store ON Fact_Inventory_Sales(store_id);
CREATE INDEX idx_fact_product ON Fact_Inventory_Sales(product_id);
CREATE INDEX idx_fact_regime ON Fact_Inventory_Sales(demand_regime);
CREATE INDEX idx_product_category ON Dim_Product(category, sub_category);
CREATE INDEX idx_store_region ON Dim_Store(region, city);
CREATE INDEX idx_date_hierarchy ON Dim_Date(year, quarter, month);

-- Unified OLAP Star-Join View
CREATE VIEW vw_inventory_olap_cube AS
SELECT
    f.record_id,
    d.date_id,
    d.week_start_date,
    d.year,
    d.quarter,
    d.month,
    d.month_name,
    d.season,
    d.is_peak_season,
    s.store_id,
    s.store_code,
    s.store_name,
    s.city,
    s.region,
    s.store_size,
    p.product_id,
    p.sku,
    p.product_name,
    p.category,
    p.sub_category,
    p.supplier_name,
    p.is_perishable,
    p.unit_cost,
    p.selling_price,
    p.holding_cost,
    p.stockout_penalty,
    f.ordered_qty,
    f.demand_qty,
    f.sold_qty,
    f.leftover_qty,
    f.unmet_demand_qty,
    f.demand_regime,
    f.revenue,
    f.purchase_cost,
    f.holding_waste_cost,
    f.stockout_penalty_cost,
    f.net_profit
FROM Fact_Inventory_Sales f
JOIN Dim_Date d ON f.date_id = d.date_id
JOIN Dim_Store s ON f.store_id = s.store_id
JOIN Dim_Product p ON f.product_id = p.product_id;
