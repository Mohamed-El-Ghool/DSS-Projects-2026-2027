-- =====================================================================
-- schema.sql  |  New Branch Investment DSS  |  SQLite
-- Creates every table, primary key, foreign key and view of the project.
-- The design is a STAR SCHEMA (data warehouse) for historical sales plus
-- three small tables that hold the investment decision model inputs.
-- =====================================================================
PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS v_sales_flat;
DROP TABLE IF EXISTS scenario_estimates;
DROP TABLE IF EXISTS investment_alternatives;
DROP TABLE IF EXISTS states_of_nature;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS market_demand;
DROP TABLE IF EXISTS branches;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS product_categories;
DROP TABLE IF EXISTS regions;

-- ---------------------------------------------------------------------
-- DIMENSION TABLES (describe "who / where / when / what")
-- ---------------------------------------------------------------------
CREATE TABLE regions (
    region_id    INTEGER PRIMARY KEY,
    region_name  TEXT NOT NULL UNIQUE
);

CREATE TABLE product_categories (
    category_id   INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_date (                       -- one row per month (time dimension)
    date_id     INTEGER PRIMARY KEY,          -- e.g. 202203 = March 2022
    year        INTEGER NOT NULL,
    quarter     INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  TEXT    NOT NULL,
    year_month  TEXT    NOT NULL UNIQUE       -- e.g. '2022-03'
);

CREATE TABLE branches (                       -- the EXISTING branches of the company
    branch_id          INTEGER PRIMARY KEY,
    branch_name        TEXT NOT NULL UNIQUE,
    region_id          INTEGER NOT NULL,
    location_type      TEXT NOT NULL
        CHECK (location_type IN ('Shopping Mall','Downtown','Residential Area')),
    opened_year        INTEGER NOT NULL,
    monthly_rent       REAL NOT NULL CHECK (monthly_rent >= 0),
    initial_investment REAL NOT NULL CHECK (initial_investment >= 0),
    FOREIGN KEY (region_id) REFERENCES regions(region_id)
);

-- Market demand of each region in each month (the "state of nature" that
-- actually happened in the past).
CREATE TABLE market_demand (
    region_id     INTEGER NOT NULL,
    date_id       INTEGER NOT NULL,
    demand_index  REAL NOT NULL,
    demand_level  TEXT NOT NULL CHECK (demand_level IN ('Low Demand','Medium Demand','High Demand')),
    PRIMARY KEY (region_id, date_id),
    FOREIGN KEY (region_id) REFERENCES regions(region_id),
    FOREIGN KEY (date_id)   REFERENCES dim_date(date_id)
);

-- ---------------------------------------------------------------------
-- FACT TABLE (HISTORICAL business data: one row = branch x category x month)
-- ---------------------------------------------------------------------
CREATE TABLE fact_sales (
    sale_id        INTEGER PRIMARY KEY,
    branch_id      INTEGER NOT NULL,
    category_id    INTEGER NOT NULL,
    date_id        INTEGER NOT NULL,
    units_sold     INTEGER NOT NULL CHECK (units_sold >= 0),
    customers      INTEGER NOT NULL CHECK (customers >= 0),
    revenue        REAL NOT NULL CHECK (revenue >= 0),
    cost_of_goods  REAL NOT NULL CHECK (cost_of_goods >= 0),
    operating_cost REAL NOT NULL CHECK (operating_cost >= 0),
    rent           REAL NOT NULL CHECK (rent >= 0),
    UNIQUE (branch_id, category_id, date_id),
    FOREIGN KEY (branch_id)   REFERENCES branches(branch_id),
    FOREIGN KEY (category_id) REFERENCES product_categories(category_id),
    FOREIGN KEY (date_id)     REFERENCES dim_date(date_id)
);

-- ---------------------------------------------------------------------
-- DECISION MODEL TABLES (ESTIMATED FUTURE scenarios, NOT historical facts)
-- ---------------------------------------------------------------------
CREATE TABLE states_of_nature (
    state_id    INTEGER PRIMARY KEY,
    state_name  TEXT NOT NULL UNIQUE,
    probability REAL NOT NULL CHECK (probability BETWEEN 0 AND 1),
    description TEXT
);

CREATE TABLE investment_alternatives (
    alt_id             INTEGER PRIMARY KEY,
    alt_code           TEXT NOT NULL UNIQUE,
    alt_name           TEXT NOT NULL UNIQUE,
    location_type      TEXT,                  -- NULL for "Do Nothing"
    initial_investment REAL NOT NULL CHECK (initial_investment >= 0),
    monthly_rent       REAL NOT NULL CHECK (monthly_rent >= 0),
    horizon_years      INTEGER NOT NULL CHECK (horizon_years > 0),
    description        TEXT
);

CREATE TABLE scenario_estimates (             -- one row per alternative x state of nature
    alt_id                    INTEGER NOT NULL,
    state_id                  INTEGER NOT NULL,
    est_annual_customers      REAL NOT NULL,
    est_annual_revenue        REAL NOT NULL,
    est_annual_cogs           REAL NOT NULL,
    est_annual_operating_cost REAL NOT NULL,
    est_annual_rent           REAL NOT NULL,
    PRIMARY KEY (alt_id, state_id),
    FOREIGN KEY (alt_id)   REFERENCES investment_alternatives(alt_id),
    FOREIGN KEY (state_id) REFERENCES states_of_nature(state_id)
);

-- ---------------------------------------------------------------------
-- VIEW: the fact table joined with all dimensions (used by OLAP + charts)
-- ---------------------------------------------------------------------
CREATE VIEW v_sales_flat AS
SELECT f.sale_id,
       d.year, d.quarter, d.month, d.month_name, d.year_month,
       r.region_name   AS region,
       b.branch_name   AS branch,
       b.location_type AS location_type,
       p.category_name AS product_category,
       m.demand_level, m.demand_index,
       f.units_sold, f.customers, f.revenue, f.cost_of_goods,
       f.operating_cost, f.rent,
       f.revenue - f.cost_of_goods                                  AS gross_profit,
       f.revenue - f.cost_of_goods - f.operating_cost - f.rent      AS net_profit
FROM fact_sales f
JOIN dim_date d           ON d.date_id = f.date_id
JOIN branches b           ON b.branch_id = f.branch_id
JOIN regions r            ON r.region_id = b.region_id
JOIN product_categories p ON p.category_id = f.category_id
JOIN market_demand m      ON m.region_id = b.region_id AND m.date_id = f.date_id;
