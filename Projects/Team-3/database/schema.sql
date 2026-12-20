-- Smart Inventory Replenishment DSS - database schema (SQLite)
PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS v_sales;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS demand_states;

CREATE TABLE stores (
    store_id    TEXT PRIMARY KEY,
    store_name  TEXT NOT NULL,
    region      TEXT NOT NULL
);

CREATE TABLE products (
    product_id               TEXT PRIMARY KEY,
    product_name             TEXT NOT NULL,
    category                 TEXT NOT NULL,
    unit_price               REAL NOT NULL,
    unit_cost                REAL NOT NULL,
    holding_cost_per_unit    REAL NOT NULL,
    stockout_penalty_per_unit REAL NOT NULL
);

CREATE TABLE sales (
    sale_id        INTEGER PRIMARY KEY,
    sale_date      TEXT NOT NULL,
    year           INTEGER NOT NULL,
    quarter        TEXT NOT NULL,
    month          TEXT NOT NULL,
    store_id       TEXT NOT NULL REFERENCES stores(store_id),
    product_id     TEXT NOT NULL REFERENCES products(product_id),
    demand_regime  TEXT NOT NULL CHECK (demand_regime IN ('Low','Medium','High')),
    units_sold     INTEGER NOT NULL CHECK (units_sold >= 0)
);

-- States of nature and their historical probabilities (filled by build_db.py)
CREATE TABLE demand_states (
    state        TEXT PRIMARY KEY,
    occurrences  INTEGER NOT NULL,
    probability  REAL NOT NULL
);

CREATE INDEX idx_sales_product ON sales(product_id);
CREATE INDEX idx_sales_store   ON sales(store_id);
CREATE INDEX idx_sales_quarter ON sales(quarter);

-- Denormalised view used by OLAP queries (the "cube")
CREATE VIEW v_sales AS
SELECT s.sale_id, s.sale_date, s.year, s.quarter, s.month,
       st.store_id, st.store_name, st.region,
       p.product_id, p.product_name, p.category,
       s.demand_regime, s.units_sold,
       p.unit_price, p.unit_cost,
       s.units_sold * p.unit_price                    AS revenue,
       s.units_sold * (p.unit_price - p.unit_cost)    AS profit
FROM sales s
JOIN stores   st ON st.store_id   = s.store_id
JOIN products p  ON p.product_id  = s.product_id;
