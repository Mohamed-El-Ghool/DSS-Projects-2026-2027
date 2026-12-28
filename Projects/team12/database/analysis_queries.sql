-- =====================================================================
-- analysis_queries.sql  |  SQL analysis for the New Branch Investment DSS
-- Every query is executable. The Streamlit app reads THIS file, so what you
-- see in the dashboard is exactly what is written here.
-- Format of each block:  @query / @concepts / @question / @explain  then the SQL.
-- Run manually:  sqlite3 database/investment.db < database/analysis_queries.sql
-- =====================================================================

-- @query Q1 | SELECT and WHERE
-- @concepts SELECT, WHERE, ORDER BY
-- @question Which of our existing branches pay a high monthly rent (more than EGP 300,000)?
-- @explain WHERE keeps only the rows that satisfy the condition. It shows which branches carry the heaviest fixed cost, which is exactly the kind of cost a new branch will also have to carry.
SELECT branch_name, location_type, monthly_rent, initial_investment
FROM branches
WHERE monthly_rent > 300000
ORDER BY monthly_rent DESC;

-- @query Q2 | JOIN between related tables
-- @concepts JOIN (4 tables), SUM, GROUP BY, WHERE
-- @question What was the revenue and net profit of each branch in 2025, together with its region?
-- @explain The fact table only stores IDs. JOIN connects it to branches, regions and dim_date through the foreign keys so we can show readable names. Net profit = revenue - cost of goods - operating cost - rent.
SELECT b.branch_name, r.region_name, b.location_type,
       ROUND(SUM(f.revenue), 0) AS revenue_2025,
       ROUND(SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent), 0) AS net_profit_2025
FROM fact_sales f
JOIN branches b ON b.branch_id = f.branch_id
JOIN regions  r ON r.region_id = b.region_id
JOIN dim_date d ON d.date_id   = f.date_id
WHERE d.year = 2025
GROUP BY b.branch_name, r.region_name, b.location_type
ORDER BY net_profit_2025 DESC;

-- @query Q3 | COUNT
-- @concepts COUNT, COUNT DISTINCT, JOIN, GROUP BY
-- @question How many existing branches and how many sales records do we have for each location type?
-- @explain COUNT counts rows. COUNT(DISTINCT ...) counts different values only. This shows how much historical evidence we have for each type of location that we are considering for the new branch.
SELECT b.location_type,
       COUNT(DISTINCT b.branch_id) AS number_of_branches,
       COUNT(f.sale_id)            AS number_of_sales_records
FROM branches b
JOIN fact_sales f ON f.branch_id = b.branch_id
GROUP BY b.location_type
ORDER BY b.location_type;

-- @query Q4 | SUM
-- @concepts SUM, JOIN, GROUP BY
-- @question What are the total revenue, total costs and total net profit of the company in each year?
-- @explain SUM adds up a numeric column. Comparing the years shows whether the business is growing and whether profit grows as fast as revenue.
SELECT d.year,
       ROUND(SUM(f.revenue), 0)                                                   AS total_revenue,
       ROUND(SUM(f.cost_of_goods + f.operating_cost + f.rent), 0)                 AS total_costs,
       ROUND(SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent), 0)     AS total_net_profit
FROM fact_sales f
JOIN dim_date d ON d.date_id = f.date_id
GROUP BY d.year
ORDER BY d.year;

-- @query Q5 | AVG
-- @concepts AVG, subquery, JOIN, GROUP BY
-- @question On average, how many customers does a branch of each location type serve per month under Low, Medium and High market demand?
-- @explain First the inner query adds the categories up to one number per branch and month; then AVG takes the average of those monthly numbers. The ratio between High and Low demand shows how sensitive each location type is to the market - this is the main driver of risk in the payoff matrix.
SELECT m.location_type, m.demand_level,
       ROUND(AVG(m.customers), 0) AS avg_monthly_customers,
       ROUND(AVG(m.revenue), 0)   AS avg_monthly_revenue
FROM (
    SELECT b.location_type, md.demand_level, f.branch_id, f.date_id,
           SUM(f.customers) AS customers, SUM(f.revenue) AS revenue
    FROM fact_sales f
    JOIN branches b       ON b.branch_id = f.branch_id
    JOIN market_demand md ON md.region_id = b.region_id AND md.date_id = f.date_id
    GROUP BY b.location_type, md.demand_level, f.branch_id, f.date_id
) AS m
GROUP BY m.location_type, m.demand_level
ORDER BY m.location_type, CASE m.demand_level WHEN 'Low Demand' THEN 1 WHEN 'Medium Demand' THEN 2 ELSE 3 END;

-- @query Q6 | MIN
-- @concepts MIN, JOIN, GROUP BY
-- @question What was the worst single month (lowest monthly net profit) of each location type?
-- @explain MIN returns the smallest value. The monthly net profit of every branch is calculated first, then MIN finds the worst month per location type. It measures the downside risk we observed in the past.
SELECT t.location_type,
       ROUND(MIN(t.monthly_net_profit), 0) AS worst_monthly_net_profit
FROM (
    SELECT b.location_type, f.branch_id, f.date_id,
           SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent) AS monthly_net_profit
    FROM fact_sales f
    JOIN branches b ON b.branch_id = f.branch_id
    GROUP BY b.location_type, f.branch_id, f.date_id
) AS t
GROUP BY t.location_type
ORDER BY worst_monthly_net_profit;

-- @query Q7 | MAX
-- @concepts MAX, JOIN, GROUP BY
-- @question What was the best single month of revenue for each branch, and what was the highest monthly revenue overall?
-- @explain MAX returns the largest value. It shows the upside potential of each branch (compare with Q6, the downside).
SELECT t.branch_name, ROUND(MAX(t.monthly_revenue), 0) AS best_monthly_revenue
FROM (
    SELECT b.branch_name, f.date_id, SUM(f.revenue) AS monthly_revenue
    FROM fact_sales f
    JOIN branches b ON b.branch_id = f.branch_id
    GROUP BY b.branch_name, f.date_id
) AS t
GROUP BY t.branch_name
ORDER BY best_monthly_revenue DESC;

-- @query Q8 | GROUP BY
-- @concepts GROUP BY (2 columns), SUM, JOIN, margin calculation
-- @question Which combination of location type and product category earns the highest net profit margin?
-- @explain GROUP BY creates one group per (location type, category) pair and SUM/ROUND are calculated inside each group. Margin = net profit / revenue. It helps to decide which kind of store fits which product mix.
SELECT b.location_type, p.category_name,
       ROUND(SUM(f.revenue), 0) AS revenue,
       ROUND(SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent), 0) AS net_profit,
       ROUND(100.0 * SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent) / SUM(f.revenue), 2) AS net_margin_pct
FROM fact_sales f
JOIN branches b           ON b.branch_id = f.branch_id
JOIN product_categories p ON p.category_id = f.category_id
GROUP BY b.location_type, p.category_name
ORDER BY net_margin_pct DESC;

-- @query Q9 | HAVING
-- @concepts HAVING, GROUP BY, SUM, JOIN
-- @question Which branches earned more than EGP 25 million of total net profit during 2022-2025?
-- @explain WHERE filters rows BEFORE grouping, HAVING filters groups AFTER the SUM has been calculated. Here we keep only the branches whose total profit is above the threshold - the 'star' branches that a new branch should imitate.
SELECT b.branch_name, b.location_type,
       ROUND(SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent), 0) AS total_net_profit
FROM fact_sales f
JOIN branches b ON b.branch_id = f.branch_id
GROUP BY b.branch_name, b.location_type
HAVING SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent) > 25000000
ORDER BY total_net_profit DESC;

-- @query Q10 | Market demand effect on profit
-- @concepts JOIN (3 tables), GROUP BY, AVG, COUNT
-- @question How much more profit does a branch make in a High-demand month than in a Low-demand month?
-- @explain This links the historical data to the 'states of nature' of the decision model: the monthly profit is averaged separately for Low, Medium and High demand months.
SELECT x.demand_level, COUNT(*) AS branch_months,
       ROUND(AVG(x.monthly_net_profit), 0) AS avg_monthly_net_profit_per_branch
FROM (
    SELECT md.demand_level, f.branch_id, f.date_id,
           SUM(f.revenue - f.cost_of_goods - f.operating_cost - f.rent) AS monthly_net_profit
    FROM fact_sales f
    JOIN branches b       ON b.branch_id = f.branch_id
    JOIN market_demand md ON md.region_id = b.region_id AND md.date_id = f.date_id
    GROUP BY md.demand_level, f.branch_id, f.date_id
) AS x
GROUP BY x.demand_level
ORDER BY CASE x.demand_level WHEN 'Low Demand' THEN 1 WHEN 'Medium Demand' THEN 2 ELSE 3 END;

-- @query Q11 | Investment alternatives (estimated future data)
-- @concepts JOIN (3 tables), ORDER BY
-- @question What annual revenue and profit do we ESTIMATE for each alternative under each market condition?
-- @explain These rows are NOT history: they are estimates stored in scenario_estimates. The query joins them to the alternatives and the states of nature. They are the inputs of the payoff matrix.
SELECT a.alt_name, n.state_name,
       ROUND(s.est_annual_customers, 0) AS est_customers,
       ROUND(s.est_annual_revenue, 0)   AS est_revenue,
       ROUND(s.est_annual_revenue - s.est_annual_cogs - s.est_annual_operating_cost - s.est_annual_rent, 0) AS est_annual_net_profit
FROM scenario_estimates s
JOIN investment_alternatives a ON a.alt_id = s.alt_id
JOIN states_of_nature n        ON n.state_id = s.state_id
ORDER BY a.alt_id, n.state_id;
