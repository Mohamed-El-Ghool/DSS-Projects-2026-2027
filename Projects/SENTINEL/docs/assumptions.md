# Assumptions (all configurable in `src/config.py` unless noted)

## Data
- Demo data is simulated. Real-data runs use ZIP as the area and treat ZIP = ZCTA for population.
- High severity = severity level <= 3 (`HIGH_SEVERITY_MAX_LEVEL`). Unverified against the real code book.

## Forecasting
- Target is relative demand (`count / mean of the previous 28 days`), converted back to counts. This makes areas of different size comparable.
- All lag/rolling features use data up to the day before. A unit test checks that changing today's count does not change today's features.
- Future weather = climatology (smoothed mean per day of year) unless a scenario overrides tmax/tmin/prcp.
- Prediction band = 10th to 90th percentile of validation relative errors. It is indicative, not a calibrated interval.
- Reported metrics come from models fitted on the training period only. Deployed models are refit on all history with the same hyperparameters.

## Risk classes
- Relative demand below the training 20th percentile = Low, above the 80th = High (thresholds stored in the model metadata).

## States of nature
- Daily citywide ratio = day total / centred 29-day mean, adjusted so each weekday averages 1.
- S1 Low: ratio < 0.93. S3 High: ratio > 1.07. Otherwise S2 Normal. Thresholds are a judgement call; the demo data gives 17.8% / 65.1% / 17.1% of days.
- Probability of a state = its share of historical days. Multiplier = mean ratio in that state (0.889 / 1.001 / 1.111 on the demo data).
- State demand per area = forecast x (1 + (multiplier - 1) x area volatility), volatility = std of the area's own ratio, normalised to mean 1. So shocks hit volatile areas harder.
- Probabilities can be overridden in the UI/API. The sensitivity analysis shows whether the EMV winner depends on them.

## Resources and capacity
- Resources are simulated response units. `BASE_RESOURCES = 60`.
- Capacity per unit = baseline next-day forecast / (60 x 0.85), calibrated once, then held fixed. With fewer units the capacity falls; with more demand it does not rise.
- The brief's demo uses 8 -> 6 units. With 12 areas and a minimum of 1 unit per area that is infeasible, so the demo uses 60 -> 45 (the same 25% cut). The app reports infeasibility instead of hiding it.
- Unit availability % scales the number of usable units (rounded down).

## Utility
`served_i = min(D_i, capacity x units_i)`
`coverage = sum(served)/sum(D)`, `worst_area = min_i served_i/D_i`, `utilization = sum(served)/(capacity x sum(units))`
`U = 100 x (0.50 coverage + 0.30 worst_area + 0.20 utilization)`
All terms are unit-free ratios in [0, 1]. Cost is left out because every alternative deploys the same number of units (A4 may leave a few unassigned; cost would then favour A4 slightly, so excluding it is conservative).
The weights are a judgement; change them in `UTILITY_WEIGHTS`.

## Alternatives
- A1 Static: demand shares of the first 60 days of history, never updated (a stale plan).
- A2 Equal: same units everywhere.
- A3 Demand-based: proportional to forecast demand (largest remainder rounding).
- A4 ILP: minimise `sum w_i u_i + mu x (sum D_plan) x t + lambda sum x_i` where `u_i >= D_plan_i - cap x_i`, `t >= u_i / D_plan_i`, `w_i = 1 + alpha P(high_i) + beta vol_i`, `D_plan = expected + kappa (high - expected)`. Defaults alpha 1, beta 0.5, kappa 0.5, mu 0.5, lambda 0.01 x capacity. Constraints: integer, `min <= x_i`, `sum x_i <= R`.
- A4 plans with the same state probabilities used for EMV, so it is not independent of the EMV criterion. The payoff, however, is evaluated on each state separately.

## Criteria
- Ties: all tied alternatives are reported; the one with the higher EMV is chosen, then row order.
- Recommendation: the alternative chosen by most of the four required criteria; ties go to EMV, then minimax regret.

## What-if
- `assumption` mode: baseline ML forecast x a fixed weather multiplier (Heatwave 1.08, Cold snap 1.04, Heavy rain 1.03, Snowstorm 0.97). These multipliers are illustrative assumptions, not estimated.
- `reforecast` mode: the ML model predicts again with scenario weather values. Tree models cannot extrapolate beyond training weather, so unusual scenarios may change little.
- Growth % and regional multipliers are always assumptions applied after the forecast.
