
import pandas as pd

# Read dataset
df = pd.read_csv("train.csv")

# Total sales for each item
item_sales = df.groupby("item")["sales"].sum()

# Sort from highest to lowest
item_sales = item_sales.sort_values(ascending=False)

print("Top 10 Best-Selling Items:")
print(item_sales.head(10))


# Total sales for each store
store_sales = df.groupby("store")["sales"].sum()

# Sort stores
store_sales = store_sales.sort_values(ascending=False)

print("\nSales by Store:")
print(store_sales)


# Convert date column to datetime
df["date"] = pd.to_datetime(df["date"])

# Extract month
df["month"] = df["date"].dt.month

# Extract year
df["year"] = df["date"].dt.year

# Group sales by year and month
monthly_sales = df.groupby(
    ["year", "month"]
)["sales"].sum()

print("\nMonthly Sales:")
print(monthly_sales.head(20))

import matplotlib.pyplot as plt

top_items = item_sales.head(10)

top_items.plot(kind="bar", figsize=(10, 5))

plt.title("Top 10 Best-Selling Items")
plt.xlabel("Item ID")
plt.ylabel("Total Sales")

plt.tight_layout()
plt.show()

