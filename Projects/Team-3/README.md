# Smart Inventory Replenishment DSS

Decision Support System that helps a multi-branch electronics retailer decide **how many units of each product to order** before the real demand is known.

**Team:** Team 3 (Smart Inventory Replenishment DSS)
1. Esraa Khalifa
2. basmalaa Mostafa
3. Rehab Zaki
4. Rahmaa yahya
5. Sarah ALi
6. yasmin Ahmed

## 1. Problem definition
- **Decision:** order quantity per product for the next replenishment cycle.
- **Alternatives:** 100, 150, 200, 250 and 300 units.
- **States of nature:** Low, Medium and High demand (probabilities 26.67%, 43.33%, 30.00%, estimated from the historical frequency of each `demand_regime` in the dataset).
- **Payoff:** `sold x (price - cost) - leftover x holding_cost - shortage x stockout_penalty`.

## 2. Folder structure
```text
Team-3/
├── README.md
├── dataset/smart_inventory_dataset.csv     # 240 sales records, 6 products, 4 stores
├── database/
│   ├── schema.sql                          # tables: stores, products, sales, demand_states + view v_sales
│   ├── build_db.py                         # creates smart_inventory.db from the CSV
│   ├── queries.sql                         # 16 queries: SELECT/WHERE, JOIN, aggregates, GROUP BY/HAVING, OLAP
│   ├── run_queries.py                      # runs queries.sql and writes query_results.md
│   ├── query_results.md                    # output of all queries
│   ├── decision_results.json               # payoff / criteria results for each product
│   └── smart_inventory.db
├── src/
│   ├── index.html, css/, js/               # dashboard (Chart.js + Plotly)
│   └── backend/                            # Flask API (app.py), OLAP and decision services
└── report/
    ├── DSS_Project_Report.docx
    └── screenshots/
```

## 3. How to run
```bash
# 1) Build the database and run the SQL analysis
cd database
python build_db.py
python run_queries.py

# 2) Decision analysis (payoff matrix + Maximin, Maximax, Minimax Regret, EMV)
cd ../src/backend
pip install -r requirements.txt
python decision_analysis.py

# 3) Start the API (http://127.0.0.1:5000)
python app.py

# 4) In another terminal, serve the dashboard (http://localhost:8000)
cd ..
python -m http.server 8000
```
Open `http://localhost:8000/index.html`.

API endpoints: `/api/health`, `/api/bootstrap`, `/api/sql` (all SQL queries on the database), `/api/olap`, `/api/decision/evaluate`.

## 4. What is implemented
| Requirement | Where |
|---|---|
| Dataset and database | `dataset/`, `database/schema.sql`, `database/build_db.py` |
| SQL: SELECT/WHERE, JOIN, aggregates, GROUP BY/HAVING | `database/queries.sql` (Q1-Q11) |
| OLAP: Roll-up, Drill-down, Slice, Dice | `database/queries.sql` (Q12-Q16), dashboard section 2 |
| Decision modeling: payoff matrix, Maximin, Maximax, Minimax Regret, EMV | `src/backend/services/decision_service.py`, `src/js/engine/decisionEngine.js`, dashboard section 3 |
| Interface | `src/index.html` (4 sections) |
| Results and recommendations | dashboard section 4 and `report/DSS_Project_Report.docx` |

## 5. Final recommendation (EMV)
| Product | Order quantity |
|---|---|
| Wireless Mouse | 300 |
| Mechanical Keyboard | 250 |
| USB-C Multiport Hub | 300 |
| Noise-Cancelling Headset | 200 |
| 1080p HD Webcam | 250 |
| Portable SSD 1TB | 200 |

Maximin gives smaller quantities (150-200), Maximax gives larger ones (200-300), and Minimax Regret equals EMV for all six products. See the report for the justification.
