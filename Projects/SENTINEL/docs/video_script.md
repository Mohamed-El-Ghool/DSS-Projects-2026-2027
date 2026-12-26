# Video script (5 minutes maximum)

Before recording: `python run.py all`, start `python run.py api` and `python run.py app`, close other windows, use full-screen browser. Record at 1080p, save as `SENTINEL_Demo.mp4`. Say once that the data is simulated.

| Time | Screen | Say |
|---|---|---|
| 0:00-0:30 | Executive Overview | Project name, the problem (limited units, unknown demand), the three questions: what will happen, what should we do, why. Data in the demo is simulated. |
| 0:30-1:15 | Data Explorer, OLAP tab | Star-schema warehouse. Show slice, dice, roll-up, drill-down and the SQL text under "SQL executed". |
| 1:15-2:00 | Demand Forecasting, Risk Analysis | Forecast vs the seasonal baseline (WAPE 0.084 vs 0.108), risk map, one SHAP chart. SHAP explains the model, not causes. |
| 2:00-3:30 | Decision Analysis | 4 alternatives, 3 states, payoff and regret matrices, the four criteria, recommendation, sensitivity chart. Explain why criteria can differ. |
| 3:30-4:30 | What-if Simulator | 60 -> 45 units and +30% demand. Show allocation before/after, decision changes, the "Fixed ML prediction" note. Try 8 units to show the infeasible message. |
| 4:30-5:00 | Model Performance | Limits: simulated data, weak risk classifier, no travel times. Close with the API docs at /docs and the 100 tests. |
