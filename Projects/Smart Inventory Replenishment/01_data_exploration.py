
import pandas as pd

# 1. Read the dataset
df = pd.read_csv("train.csv")

# 2. Display first 5 rows
print("First 5 Rows:")
print(df.head())

# 3. Display dataset information
print("\nDataset Information:")
print(df.info())

# 4. Display statistical summary
print("\nStatistical Summary:")
print(df.describe())

# 5. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 6. Count stores and products
print("\nNumber of Stores:")
print(df["store"].nunique())

print("\nNumber of Items:")
print(df["item"].nunique())
