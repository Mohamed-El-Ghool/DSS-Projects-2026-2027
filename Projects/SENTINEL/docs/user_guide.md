# User guide

## 1. First run
```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py all
```
`run.py all` simulates data, runs the quality gate, builds the warehouse and trains the models (about 30 s). It finishes by itself. Then use **one** terminal:
```bat
python run.py start    :: API + dashboard together; Ctrl+C stops both
```
Or two terminals: `python run.py api` in the first, `python run.py app` in the second (both keep running). If the dashboard says "API not reachable", the API is not running. See the command table in README.md for what every command does.

## 2. Using the pages
1. **Executive Overview.** KPIs, history + 7-day forecast, next-day risk, default recommendation. Red banner = simulated data.
2. **Data Explorer.** Set filters in the sidebar. Tabs: trends, hour of day, geography, incident types, **OLAP cube** (pick Slice / Dice / Roll-up / Drill-down, open "SQL executed"), **SQL queries**.
3. **Demand Forecasting.** Choose horizon, area, weather. Tabs: forecast with band, actual vs predicted on the test period, model comparison, area table.
4. **Risk Analysis.** Map and table of next-day classes. Pick an area for its history heatmap and SHAP explanation. Clusters at the bottom.
5. **Resource Allocation.** Set units and parameters, press **Run optimization**. Compare A1-A4 by area, unserved demand and improvement of A4. 
6. **Decision Analysis.** Set the scenario, press **Run decision analysis**. Read: payoff matrix, regret matrix, four criteria, recommendation, why the criteria differ, sensitivity. Download the PDF. Type a name in "Save this run" first to keep it.
7. **What-if Simulator.** Left = baseline, right = scenario (default 60 -> 45 units and +30% demand). Press **Run what-if**. Check "Prediction basis": it says whether the ML model re-predicted. 
8. **Model Performance.** Splits, metrics, confusion matrix, importance, limitations.
9. **Data Quality.** The 13 checks and the data source.
10. **Scenarios & Audit.** Compare up to three saved scenarios; see every analysis run.

## 3. Things that look like errors but are not
- "Optimization not possible ... minimum": fewer units than areas (12 areas need at least 12 units with minimum 1). Raise units or set the minimum to 0 in the API.
- Several criteria pick the same alternative: normal when one alternative is never worse. Ties are broken by EMV and shown on the cards.
- A heatwave in "reforecast" mode changes little in winter: tree models cannot go beyond the weather seen in training. Use "assumption" mode for a what-if on a fixed prediction.

## 4. Changing the model of the decision
Edit `src/config.py`: utility weights, state thresholds, base units, target utilization, minimum units per area. Rebuild with `python run.py etl` (thresholds feed the stored state probabilities), then restart the API.

## 5. Regenerating the Arabic PDF
```bat
python scripts/build_arabic_pdf.py
```
Output: `docs/SENTINEL_Arabic_Guide.pdf` (fonts are bundled in `docs/fonts`).

## 6. Document index
| File | Content |
|---|---|
| README.md | overview, install, run, limits |
| docs/SENTINEL_Arabic_Guide.pdf | full project guide in Arabic with Q&A |
| docs/project_report.md | academic report |
| docs/assumptions.md | every assumption and formula |
| docs/data_dictionary.md, feasibility_report.md | data and Phase 1 |
| docs/architecture.md, star_schema.md | diagrams (Mermaid) |
| docs/demo_script.md, demo_output.md | live demo steps and reproducible output |
| docs/test_report.md | tests and what is not tested |
| docs/presentation_outline.md | slides outline |
| docs/SENTINEL_Presentation.pptx | 17-slide presentation (dark theme, speaker notes) |
