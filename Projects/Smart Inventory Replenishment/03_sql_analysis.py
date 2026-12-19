
import duckdb

# Connect to database
con = duckdb.connect("inventory.db")

# =====================================
# 1. Create Sales Table
# =====================================

con.execute("""
CREATE OR REPLACE TABLE sales AS
SELECT *
FROM read_csv_auto('train.csv')
""")

print("Table Created Successfully!")

# Show Table Structure
print("\nTable Structure:")
print(con.execute("DESCRIBE sales").fetchdf())

# =====================================
# 2. Display First 5 Records
# =====================================

result = con.execute("""
SELECT *
FROM sales
LIMIT 5
""").fetchdf()

print("\nFirst 5 Records:")
print(result)

# =====================================
# 3. Top 10 Best-Selling Items
# =====================================

result = con.execute("""
SELECT
    item,
    SUM(sales) AS total_sales
FROM sales
GROUP BY item
ORDER BY total_sales DESC
LIMIT 10
""").fetchdf()

print("\nTop 10 Products:")
print(result)

# =====================================
# 4. Store Performance
# =====================================

result = con.execute("""
SELECT
    store,
    SUM(sales) AS total_sales,
    AVG(sales) AS average_sales,
    COUNT(*) AS number_of_records
FROM sales
GROUP BY store
ORDER BY total_sales DESC
""").fetchdf()

print("\nStore Performance:")
print(result)

# =====================================
# 5. Yearly Sales
# =====================================

result = con.execute("""
SELECT
    EXTRACT(YEAR FROM date) AS sales_year,
    SUM(sales) AS total_sales
FROM sales
GROUP BY sales_year
ORDER BY sales_year
""").fetchdf()

print("\nYearly Sales:")
print(result)

# =====================================
# 6. Create Dimension Tables
# =====================================

con.execute("""
CREATE OR REPLACE TABLE dim_store AS
SELECT DISTINCT
    store AS store_id
FROM sales
""")

con.execute("""
CREATE OR REPLACE TABLE dim_item AS
SELECT DISTINCT
    item
FROM sales
""")

print("\nDimension Tables Created Successfully!")

# =====================================
# 7. JOIN Tables
# =====================================

result = con.execute("""
SELECT
    s.date,
    st.store_id,
    i.item,
    s.sales
FROM sales s
INNER JOIN dim_store st
    ON s.store = st.store_id
INNER JOIN dim_item i
    ON s.item = i.item
LIMIT 10
""").fetchdf()

print("\nJOIN Results:")
print(result)

# =====================================
# 8. Sales by Store and Item
# =====================================

result = con.execute("""
SELECT
    s.store,
    s.item,
    SUM(s.sales) AS total_sales
FROM sales s
INNER JOIN dim_store st
    ON s.store = st.store_id
INNER JOIN dim_item i
    ON s.item = i.item
GROUP BY s.store, s.item
ORDER BY total_sales DESC
LIMIT 10
""").fetchdf()

print("\nSales by Store and Item:")
print(result)

# =====================================
# 9. Sales by Month
# =====================================

result = con.execute("""
SELECT
    EXTRACT(YEAR FROM date) AS sales_year,
    EXTRACT(MONTH FROM date) AS sales_month,
    SUM(sales) AS total_sales
FROM sales
GROUP BY sales_year, sales_month
ORDER BY sales_year, sales_month
LIMIT 20
""").fetchdf()

print("\nMonthly Sales:")
print(result)

# Close Database Connection
con.close()

print("\nSQL Analysis Completed Successfully!")
