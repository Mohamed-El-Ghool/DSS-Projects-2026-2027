# IS431 Decision Support Systems — Project Report
## Smart Inventory Replenishment DSS

**Supervisor:** Dr. Mohamed Shaban Mohamed  
**Technology Stack:** Node.js (v22), SQLite Star Schema, SQL, OLAP, Web Decision Dashboard  

### Team Members
1. **Omar Mohamed Mohamed Rabie** (`عمر محمد محمد ربيع`)
2. **Othman Mohamed Abdeltawab** (`عثمان محمد عبدالتواب`)
3. **Abdelrahman Hassan Farghaly Mohamed** (`عبدالرحمن حسن فرغلي محمد`)
4. **Mahmoud Sayed Abdelhamid Abdelhay** (`محمود سيد عبد الحميد عبد الحي`)
5. **Siha Rizk Nemr Farag** (`سيحه رزق نمر فرج`)

---

## 1. Business Problem & Need for Decision Support

Retail store managers face recurring weekly replenishment decisions under demand uncertainty. Every replenishment cycle exposes the business to an asymmetric risk trade-off:
- **Overstocking** leads to storage expenses, capital lock-up, and spoilage/clearance write-offs—especially severe for perishable goods (`Fresh Grocery`, `Skincare`).
- **Understocking** leads to missed revenue, stockout penalties, and customer churn during peak weeks.

Historical analysis of the 5-branch retail chain across 2025–2026 (`6,240` cycles) reveals substantial **friction costs** (combined holding/waste losses and stockout penalties) caused by static, intuition-based ordering rules. A **Decision Support System (DSS)** transforms historical warehouse records into transparent, data-driven order recommendations.

---

## 2. Dataset & Star Schema Design

The dataset (`dataset/*.csv`, generated deterministically via `src/generate_dataset.js`) models a realistic Egyptian multi-branch retail operation and is loaded into `database/dss_inventory.db` using a **Star Schema** (`database/01_schema.sql`):

- **`Dim_Product` (12 SKUs):** Categorized into *Electronics*, *Fresh Grocery*, *Home Appliances*, and *Personal Care*, with `unit_cost`, `selling_price`, `holding_cost`, `stockout_penalty`, and `is_perishable`.
- **`Dim_Store` (5 Branches):** *Cairo Flagship Store*, *Giza Mall Branch*, *Alexandria Corniche*, *Mansoura Delta Plaza*, and *Minia Central Branch* across *Greater Cairo*, *Delta & Coast*, and *Upper Egypt*.
- **`Dim_Date` (104 Weeks):** Covers 24 months (2025–2026) with `year`, `quarter`, `month`, `season`, and `is_peak_season`.
- **`Fact_Inventory_Sales` (6,240 Rows):** Records `ordered_qty`, `demand_qty`, `sold_qty`, `leftover_qty`, `unmet_demand_qty`, `demand_regime` (`Low`, `Medium`, `High`), and full financial breakdown (`revenue`, `purchase_cost`, `holding_waste_cost`, `stockout_penalty_cost`, `net_profit`).

---

## 3. SQL Analysis (`database/02_sql_analysis.sql`)

Five SQL queries extract operational diagnostics using `SELECT`, `WHERE`, `JOIN`, `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY`, `HAVING`, and window functions:
1. **SQL-1 (`SELECT + WHERE + JOIN`):** Flags 2026 perishable cycles where leftover or unmet units exceeded 80 units.
2. **SQL-2 (`JOIN + Aggregates + GROUP BY`):** Summarizes total demand, revenue, waste cost, stockout penalty, min/max/total profit per branch.
3. **SQL-3 (`GROUP BY + HAVING`):** Isolates product-store pairs with > 45,000 EGP in combined waste and stockout friction costs.
4. **SQL-4 (`CASE + GROUP BY + HAVING`):** Compares service fill rate (`SUM(sold_qty) / SUM(demand_qty)`) across Peak vs. Regular seasons.
5. **SQL-5 (Empirical Probabilities):** Computes empirical `Low / Medium / High` regime frequencies and average regime demands for the EMV engine.

---

## 4. OLAP Analysis (`database/03_olap_analysis.sql`)

The DSS demonstrates all four OLAP operations interactively in the **OLAP Cube** tab:
1. **Roll-up:** Aggregates metrics from detailed `Region × Year` up to `Region Subtotal` and `Grand Total` (also supports Time and Product hierarchies).
2. **Drill-down:** Navigates from Category summary down to Sub-Category and individual SKU performance (and Geography/Time hierarchies).
3. **Slice:** Fixes a single dimension value (e.g., `Quarter = 'Q4'`) to analyze performance across regions and categories.
4. **Dice:** Extracts a multi-dimensional sub-cube across `Year`, `Season`, `Region`, and `Category`.

---

## 5. Decision Modeling & Why Criteria Diverge

Using empirical demand levels and probabilities derived directly from SQLite, the engine evaluates order alternatives `100`, `200`, `300`, `400` units under `Low`, `Medium`, and `High` demand states.

### Example Showcase: **SKU `PRC-401` — Herbal Skincare Bundle (All 4 Criteria Diverge)**
- **Empirical Demand States:** `Low = 115` (`21%`), `Medium = 235` (`41%`), `High = 360` (`38%`)
- **Criterion Winners:**
  - **Maximin (Conservative):** `Order 100 units` — protects the worst-case Low Demand scenario against perishable holding/waste losses (`28 EGP/unit`).
  - **Minimax Regret (Balanced):** `Order 200 units` — minimizes maximum opportunity loss across all demand outcomes.
  - **EMV (Risk-Neutral):** `Order 300 units` — maximizes probability-weighted profit because High Demand occurs `38%` of the time with strong unit margin (`85 EGP/unit`).
  - **Maximax (Aggressive):** `Order 400 units` — targets maximum theoretical profit during peak demand spikes.

**Management Recommendation:** For perishable or high-holding-cost SKUs (`is_perishable = 1`), adopt a disciplined balance between **Minimax Regret** and **EMV** (`200` units for *Herbal Skincare Bundle* if minimizing spoilage risk, or `300` units during peak seasons), while using **EVPI** as the ceiling budget for demand-forecasting tools.

---

## 6. Application Screenshots & Live Demonstration

Screenshots of the live RTL Arabic web application are saved in `report/screenshots/`:
1. `01_executive_overview.png` — Executive KPIs, Fill Rate Ring Gauge, Category Pill-Bar Chart, and Monthly Profit Trend.
2. `02_sql_analysis.png` — Live SQL Analytics Explorer (`SELECT`, `WHERE`, `JOIN`, `GROUP BY`, `HAVING`).
3. `03_olap_cube_dice.png` — Interactive OLAP Cube (`Roll-up`, `Drill-down`, `Slice`, `Dice`).
4. `04_decision_model_payoff.png` — 4-Way Decision Criteria Divergence & Clickable Payoff Formula Inspector (`PRC-401`).
5. `04b_regret_recommendation.png` — Opportunity Loss (Regret) Matrix, EMV Chart, EVPI, and Management Recommendation.
6. `05_whatif_simulator.png` — Real-Time What-If Sensitivity & Peak Surge Simulation.

To run the live system locally:
```bash
npm test   # Verifies database, SQL, OLAP, Payoff/Regret math, and HTTP APIs
npm start  # Launches the interactive DSS at http://127.0.0.1:3000
```
