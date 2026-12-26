# Live demonstration script (reproducible)

Prepare: `python run.py all`, then `python run.py api` and `python run.py app`. Seed 42 makes every number repeatable. `python run.py demo` prints the same steps without the UI (output saved in `docs/demo_output.md`).

1. **Executive Overview.** Point out the red banner (simulated data) and the three tags: Historical, Model prediction, Simulation.
2. **Data Explorer.** Pick Bronx, a date range and an incident type. Show the trend, then the **OLAP cube** tab: slice (year), dice (borough + type + dates), roll-up (hour -> day -> month), drill-down (city -> borough -> area -> hour). Open "SQL executed" each time.
3. **Demand Forecasting.** 7-day horizon, actual vs predicted on the test period, model comparison against the seasonal-naive baseline.
4. **Risk Analysis.** Map of next-day risk classes, then SHAP for the area with the highest P(High). Say clearly that SHAP is not causal.
5. **Resource Allocation.** 60 units. Compare A1-A4 (units per area, unserved demand, improvement of A4).
6. **Decision Analysis.** Payoff matrix, regret matrix, the four criteria, recommendation, "why not the others", sensitivity chart, download the PDF.
7. **What-if Simulator.** Defaults are baseline 60 units vs scenario 45 units (-25%) and +30% demand. Run it. Show allocation before/after, the payoff matrices, which criteria changed, and the note "Fixed ML prediction". Then switch the scenario to Heatwave + "reforecast" to show a case where the ML model predicts again.
8. **Try units = 8** on the decision page to show the infeasibility message (minimum 1 unit per area).
9. **Scenarios & Audit.** Save a scenario, compare two saved scenarios, show the audit log.

The brief says 8 -> 6 units; with 12 areas and a 1-unit minimum that is infeasible, so the demo uses 60 -> 45 (same -25%).
