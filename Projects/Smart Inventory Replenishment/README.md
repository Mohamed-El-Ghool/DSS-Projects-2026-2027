
# Smart Inventory Replenishment - DSS Project

## Project Description
A Decision Support System for inventory replenishment using historical sales data.

## Project Components

1. Data Exploration
   - Inspect dataset structure and missing values.
2. Sales Analysis
   - Analyze sales by item, store, and year.
3. SQL Analysis
   - Create database tables and execute SQL queries.
4. OLAP Analysis
   - Apply Slice, Dice, Roll-up, and Drill-down.
5. Decision Analysis
   - Define demand states and build a payoff matrix.
   - Apply Maximin, Maximax, Minimax Regret, and EMV.

## Dataset
Kaggle Store Item Demand Forecasting Dataset.

The dataset contains daily sales by date, store, and item.

## Tools
- Python
- Pandas
- DuckDB
- Matplotlib

## How to Run

Install the required libraries:

```bash
python -m pip install -r requirements.txt
```

Run the scripts in this order:

```bash
python 01_data_exploration.py
python 02_sales_analysis.py
python 03_sql_analysis.py
python 04_olap_analysis.py
python 5_decision_analysis.py
```

## Decision Analysis
Focus: Item 15 in Store 2.

Alternatives:
- Order 100 units
- Order 200 units
- Order 300 units

Decision criteria:
- Maximin
- Maximax
- Minimax Regret
- Expected Monetary Value (EMV)
