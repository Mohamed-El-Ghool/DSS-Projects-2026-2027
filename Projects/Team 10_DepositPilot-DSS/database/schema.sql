-- =====================================================================
-- DSS Course Project 2026/2027
-- Project: Bank Telemarketing Campaign Targeting Decision
-- Engine : DuckDB (file-based, no server, no installation)
-- File   : database/bank_dss.duckdb
--
-- Two tables:
--   macro    : one row per month, the economic environment of that month
--   campaign : one row per phone call (41,188 rows), the customer and call facts
-- They are joined on campaign.month = macro.month (real foreign key).
-- =====================================================================

DROP TABLE IF EXISTS campaign;
DROP TABLE IF EXISTS macro;

-- ---------------------------------------------------------------------
-- Dimension / environment table: economic indicators per month
-- Built by database/load_data.py from the same CSV by aggregation,
-- so the numbers are the real averages of the 41,188 calls in that month.
-- ---------------------------------------------------------------------
CREATE TABLE macro (
    month              VARCHAR PRIMARY KEY,   -- 'may', 'jul', ...
    month_num          INTEGER,               -- 1..12
    quarter            VARCHAR,               -- 'Q1'..'Q4'
    avg_euribor3m      DOUBLE,                -- 3-month Euribor rate
    avg_emp_var_rate   DOUBLE,                -- employment variation rate
    avg_cons_price_idx DOUBLE,                -- consumer price index
    avg_cons_conf_idx  DOUBLE,                -- consumer confidence index
    avg_nr_employed    DOUBLE,                -- number of employees (thousands)
    n_calls            BIGINT,                -- calls recorded in this month
    conversion_rate    DOUBLE,                -- share of those calls that subscribed
    economic_state     VARCHAR                -- 'favourable' / 'neutral' / 'unfavourable'
);

-- ---------------------------------------------------------------------
-- Fact table: one row per marketing call
-- Source columns keep the UCI names; three derived columns were added
-- (age_band, job_class, quarter) so the OLAP drill-down and roll-up are
-- possible in plain SQL.
-- ---------------------------------------------------------------------
CREATE TABLE campaign (
    call_id          BIGINT PRIMARY KEY,
    age              INTEGER,
    age_band         VARCHAR,   -- derived: '18-25','26-35','36-45','46-55','56-65','66+'
    job              VARCHAR,
    job_class        VARCHAR,   -- derived: 'white-collar','blue-collar','self-employed','non-working','unknown'
    marital          VARCHAR,
    education        VARCHAR,
    default_flag     VARCHAR,   -- 'default' column of the dataset (renamed: DEFAULT is reserved)
    housing          VARCHAR,
    loan             VARCHAR,
    contact          VARCHAR,   -- 'cellular' / 'telephone'
    month            VARCHAR,   -- FK -> macro.month
    month_num        INTEGER,
    quarter          VARCHAR,   -- derived from month
    day_of_week      VARCHAR,
    duration         INTEGER,   -- last call duration, seconds
    attempts         INTEGER,   -- 'campaign' column: contacts during this campaign
    pdays            INTEGER,   -- days since previous campaign contact (999 = never)
    previous         INTEGER,   -- contacts before this campaign
    poutcome         VARCHAR,   -- outcome of the previous campaign
    emp_var_rate     DOUBLE,
    cons_price_idx   DOUBLE,
    cons_conf_idx    DOUBLE,
    euribor3m        DOUBLE,
    nr_employed      DOUBLE,
    subscribed       VARCHAR,   -- 'y': yes / no
    converted        INTEGER,   -- 1 if subscribed = 'yes', else 0
    FOREIGN KEY (month) REFERENCES macro (month)
);

-- Helpful indexes for the analytical queries
CREATE INDEX idx_campaign_month    ON campaign (month);
CREATE INDEX idx_campaign_job      ON campaign (job);
CREATE INDEX idx_campaign_contact  ON campaign (contact);
CREATE INDEX idx_campaign_poutcome ON campaign (poutcome);
