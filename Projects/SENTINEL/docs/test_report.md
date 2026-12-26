# Test report

`pytest -q` result on a clean copy (data, warehouse and models rebuilt from scratch with `python run.py all`): **100 passed** in about 60 s. `ruff check .` passes.

| File | Tests | What it covers |
|---|---|---|
| test_data.py | 7 | quality gate on good data; detects duplicates, invalid timestamps, unmapped areas, coordinates outside NYC; no missing keys; hourly = daily-view = by-type totals = raw CSV total; weather categories; simulator determinism; SIMULATED label |
| test_etl_olap.py | 7 | ETL into a fresh database, no orphan keys, state probabilities sum to 1; slice/dice/roll-up/drill-down results add up to each other; required SQL queries run |
| test_decision.py | 20 | hand-solved 3x3 matrix for Maximin, Maximax, regret matrix, Minimax Regret, EMV; criteria that disagree; ties; invalid probabilities and matrices; Hurwicz/Laplace; utility function by hand; end-to-end analysis recomputed independently |
| test_optimization.py | 11 | integer, non-negative, within-budget allocations; max units; infeasible minimum coverage; ILP no worse than equal/demand-based; risk weighting; unused units; invalid input; comparison on the real context |
| test_ml.py | 12 | WAPE/MAE/RMSE by hand; no target leakage in features; lags use only the past; chronological split; saved-model metadata; forecast beats the seasonal-naive baseline; forecast output shape and ordering; horizon validation; weather override; SHAP additivity; full training pipeline into a temp folder |
| test_api.py | 22 | every endpoint: valid and invalid requests, 404/422/503 handling, response schemas, saved scenarios, PDF, OLAP parameters |
| test_frontend.py | 21 | API client errors, i18n parity, all 10 pages render against a live API, API-down message, decision page run and input change, infeasible input shows an error, what-if flow and clear, empty filter result |

## Not tested
- SQL Server (T-SQL scripts and the pyodbc path): no SQL Server was available.
- The real-data acquisition scripts against live NYC/NOAA/Census services: no internet access.
- Browser rendering (maps, CSS, Arabic RTL layout): the Streamlit tests run the scripts headless and check for exceptions and content, not pixels. No screenshots were taken.
