
import duckdb

# Connect to existing database
con = duckdb.connect("inventory.db")

# =====================================
# OLAP Operation 1: SLICE
# Analyze Item 15 only
# =====================================

result = con.execute("""
SELECT
    store,
    SUM(sales) AS total_sales,
    AVG(sales) AS average_sales
FROM sales
WHERE item = 15
GROUP BY store
ORDER BY total_sales DESC
""").fetchdf()

print("========== SLICE OPERATION ==========")
print("Sales Analysis for Item 15:")
print(result)

# Calculate total sales for Item 15
result = con.execute("""
SELECT
    SUM(sales) AS item_15_total_sales
FROM sales
WHERE item = 15
""").fetchdf()

print("\nTotal Sales for Item 15:")
print(result)

# =====================================
# OLAP Operation 2: DICE
# Item 15 in Store 2 and Store 8
# During 2016 and 2017
# =====================================

result = con.execute("""
SELECT
    store,
    EXTRACT(YEAR FROM date) AS sales_year,
    SUM(sales) AS total_sales
FROM sales
WHERE item = 15
  AND store IN (2, 8)
  AND date BETWEEN '2016-01-01' AND '2017-12-31'
GROUP BY store, sales_year
ORDER BY sales_year, store
""").fetchdf()

print("\n========== DICE OPERATION ==========")
print("Item 15 Sales in Store 2 and Store 8:")
print("During 2016 and 2017")
print(result)


# =====================================
# OLAP Operation 3: ROLL-UP
# Aggregate Sales from Monthly to Yearly
# =====================================

result = con.execute("""
WITH monthly_data AS (
    SELECT
        EXTRACT(YEAR FROM date) AS sales_year,
        EXTRACT(MONTH FROM date) AS sales_month,
        sales
    FROM sales
)

SELECT
    sales_year,
    sales_month,
    SUM(sales) AS total_sales
FROM monthly_data
GROUP BY ROLLUP(sales_year, sales_month)
ORDER BY sales_year NULLS LAST, sales_month NULLS LAST
""").fetchdf()

print("\n========== ROLL-UP OPERATION ==========")
print("Monthly and Yearly Sales:")
print(result)


# =====================================
# OLAP Operation 4: DRILL-DOWN
# Explore Year 2017 in More Detail
# =====================================

# Step 1: Monthly Sales in 2017

monthly_result = con.execute("""
SELECT
    EXTRACT(MONTH FROM date) AS sales_month,
    SUM(sales) AS total_sales
FROM sales
WHERE date >= '2017-01-01'
  AND date < '2018-01-01'
GROUP BY sales_month
ORDER BY sales_month
""").fetchdf()

print("\n========== DRILL-DOWN OPERATION ==========")
print("\nMonthly Sales in 2017:")
print(monthly_result)


# Step 2: Daily Sales in January 2017

daily_result = con.execute("""
SELECT
    date,
    SUM(sales) AS total_daily_sales
FROM sales
WHERE date >= '2017-01-01'
  AND date < '2017-02-01'
GROUP BY date
ORDER BY date
LIMIT 10
""").fetchdf()

print("\nDaily Sales in January 2017 (First 10 Days):")
print(daily_result)

con.close()
