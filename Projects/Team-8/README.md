# Retail Store Decision Support System

A DSS that turns raw retail sales data into a recommendation: **which product category should the manager focus on next month?**

## Team
- Mariam Mahmoud
- Nouran Mohammed
- Reham Hagag
- Basmala Waleed
- Hagar Saed
- Sara Fadl

**Supervisor:** Dr. Mohammed Shabban

## Problem Definition
- **Decision:** the category to support with promotions and extra stock.
- **Alternatives:** the 8 product categories.
- **States of nature:** monthly market demand (Low, Medium, High).
- **Payoff:** average monthly revenue of the category in each state (the data has no costs).

A month is *Low* if total revenue is below `mean - 0.5 * std`, *High* if above `mean + 0.5 * std`, otherwise *Medium*.

## Dataset and Database
`dataset/retail_store_sales.csv` holds the raw transactions: transaction ID, customer ID, category, item, price per unit, quantity, total spent, payment method, location, date and discount flag.

After cleaning, the data is stored in SQLite (`database/retail_store.db`, 12,298 transactions) with four tables: `customers`, `categories`, `items` and `transactions`.

## Analysis
- **SQL** (`database/queries.sql`): SELECT/WHERE, JOIN, aggregate functions, GROUP BY, HAVING.
- **OLAP:** roll-up, drill-down, slice and dice.
- **Decision criteria:** Maximin, Maximax, Minimax Regret and EMV. State probabilities are the share of months in each state.

## Results
| State | Months | Probability |
|---|---|---|
| Low | 7 | 16.3% |
| Medium | 24 | 55.8% |
| High | 12 | 27.9% |

| Criterion | Best category |
|---|---|
| Maximin | Food |
| Maximax | Beverages |
| Minimax Regret | Electric household essentials |
| EMV | Butchers |

**Recommendation: Butchers.** Each criterion picks a different category because each treats risk differently, so the tie is broken by the highest EMV (about 4,831 per month).

**Limitations:** payoffs use revenue, not profit. The data contains a few out-of-range dates (such as 1900 and 2030) which affect the demand states.

## Project Structure
```
Team-8/
├── README.md
├── src/          # Streamlit app and analysis notebook
├── dataset/      # raw CSV
├── database/     # SQLite database and SQL queries
├── report/       # report and presentation
└── screenshots/
```

## How to Run
```bash
cd src
pip install -r requirements.txt
python -m streamlit run app.py
```
The app opens at http://localhost:8501 with five tabs: Overview, SQL Results, OLAP, Decision Analysis and Recommendation.