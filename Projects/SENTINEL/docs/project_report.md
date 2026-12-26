# SENTINEL: project report

Course: Decision Support Systems. Team EPSILON (ε): Ammar Abdelkabir AbdelQader, Yahya Ashref Abdelmoniam, Mostafa Shaban, Mohamed Hany, Abdelrahman Rady. Supervisor: [fill in].

## 1. Business problem
An emergency medical service has a fixed number of response units. Demand changes by area, weekday, season and weather, and tomorrow's demand is unknown. The manager must decide how to spread the units and needs a justification that holds when the forecast is wrong. SENTINEL answers: what is likely to happen, what should we do, and why.

## 2. Data
The design targets the NYC EMS Incident Dispatch Data (NYC Open Data), NOAA daily weather for Central Park and ACS/Census population. **These sources were not downloaded in this project build** (no internet access in the build environment), so the schema was not verified. The acquisition scripts and a schema validator are included. All results below come from a **simulated** dataset in the same canonical format (12 zones, 2 years, 3.26 million incidents, seed 42), which is labelled `SIMULATED` in the warehouse, the API and the UI. Nothing in this report describes real NYC demand.

Data-quality gate (13 checks, all passing on the simulated data): timestamps, duplicates, negative counts, area mapping, coordinates, population, weather coverage, hourly vs daily totals, grid completeness.

## 3. Warehouse, SQL and OLAP
Star schema with two core facts (hourly demand, incident by type) and two decision facts (allocation, decision analysis); see `docs/star_schema.md`. Examples on the demo data:

| Borough | Total incidents | Avg per area-hour | Max per area-hour |
|---|---:|---:|---:|
| Brooklyn | 978,347 | 18.61 | 57 |
| Bronx | 822,252 | 15.64 | 52 |
| Queens | 790,226 | 15.03 | 52 |
| Manhattan | 539,095 | 15.39 | 51 |
| Staten Island | 129,607 | 7.40 | 23 |

- Slice: Year = 2023, borough x month. Dice: date range + Bronx + CARDIAC. Roll-up: hour -> day -> month, plus year x borough subtotals (grand total 3,259,527). Drill-down: city -> borough -> area -> hour. The tests check that all levels add up to each other.
- The demo data was built with a heat effect, and the weather query reproduces it (Hot days 4,613 incidents/day vs Mild 4,459). This shows the pipeline works; it is not a finding.

## 4. Machine learning
Chronological split: train 2022-01-15 to 2023-05-30, validation to 2023-09-14, test 2023-09-15 to 2023-12-31. Target: demand relative to the previous 28-day mean.

| Model | MAE | RMSE | WAPE (test) |
|---|---:|---:|---:|
| Seasonal naive (t-7) | 40.96 | 53.01 | 0.108 |
| Random Forest | 33.20 | 42.87 | 0.087 |
| XGBoost (selected on validation) | 32.08 | 41.36 | 0.084 |

XGBoost reduces WAPE by about 22% against the baseline on simulated data. Since the data was generated from patterns the features capture, this proves the pipeline is sound, not that the same gain would appear on real data.

Risk classification (Low/Normal/High by train 20th/80th percentile of relative demand): the classifier is **weak**. XGBoost recall for High = 0.42, macro F1 = 0.38; Random Forest recall 0.30. Relative to a 28-day mean most of the variation is noise, so the model only slightly beats guessing. XGBoost was selected for its higher recall. The risk class should be read as a soft signal.

K-Means on area features: k = 5 chosen by silhouette (0.29). Low separation: with 12 areas the clusters are descriptive only.

SHAP (TreeExplainer on XGBoost) shows per-area drivers of the next-day forecast; the additivity of SHAP values is tested. These explain the model, not causes.

## 5. Decision model
- **Alternatives:** A1 Static, A2 Equal, A3 Demand-based, A4 Risk-based ILP.
- **States:** S1 Low, S2 Normal, S3 High, calibrated from historical citywide demand ratios (17.8% / 65.1% / 17.1% of days; multipliers 0.889 / 1.001 / 1.111).
- **Payoff:** `U = 100 x (0.5 coverage + 0.3 worst-area coverage + 0.2 utilization)`, with all terms unit-free ratios. Full derivation and the other assumptions are in `docs/assumptions.md`.

Baseline run (60 simulated units, planning day 2024-01-01):

| | S1 | S2 | S3 |
|---|---:|---:|---:|
| A1 Static | 95.14 | 96.52 | 93.91 |
| A2 Equal | 91.21 | 89.48 | 85.97 |
| A3 Demand-based | 95.14 | 96.52 | 95.14 |
| A4 Risk-based ILP | 95.14 | 97.02 | 97.34 |

All four criteria select A4 (worst case 95.14, best case 97.34, maximum regret 0, EMV 96.74). Expected unserved incidents per day: A1 20, A2 176, A3 7, A4 5. The criteria agree here because A4 is never worse than another alternative; ties in S1 (all three fully served) are resolved by EMV. The software does not force agreement: the textbook test matrix in `tests/test_decision.py` gives different winners for Maximin, Maximax, Minimax Regret and EMV, and the app explains the difference whenever the criteria split. The EMV winner stays A4 for every P(High).

What-if (60 -> 45 units, demand +30%): payoffs fall to 78.6 / 72.3 / 66.9 for A4 and A4 is still recommended. The model keeps one unit per area at minimum, which is why 8 units cannot be allocated across 12 areas (reported as infeasible).

A caution on A4: it plans using the same state probabilities as EMV, and its weights come from the classifier and volatility, so A4 winning is partly by construction. A4's advantage over A3 is small (5 vs 7 unserved incidents), and A3 and A1 are close on this data because the simulated demand shares move slowly.

## 6. Application
FastAPI backend (16 endpoints), Streamlit UI (10 pages), PDF report, saved scenarios and audit log. 100 automated tests (`docs/test_report.md`).

## 7. Limitations
Simulated data only; real-data scripts untested; SQL Server path untested; weather is climatology for future days; tree models do not extrapolate; weak risk classifier and clusters; capacity per unit is a calibrated assumption; no travel times; utility weights and state thresholds are judgement calls and the results depend on them.

## 8. Future work
Run on real NYC data and review the schema, validate on SQL Server, add a weather forecast feed, model travel time with a road network, estimate capacity from real unit data, probabilistic forecasts (quantile models).
