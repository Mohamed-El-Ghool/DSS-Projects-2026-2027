# Phase 1: data feasibility report

## What was verified
| Item | Status |
|---|---|
| Acquisition scripts exist for NYC EMS, NOAA, Census | Written. **Not executed**: the build sandbox blocks data.cityofnewyork.us and the other hosts. |
| Real EMS schema (field names, date range, geography coverage, missing values) | **Not verified.** Needs a run on a machine with internet: `python run.py schema`. |
| Pipeline logic on a stand-in dataset | Verified using simulated data in the same canonical format. |

Because the real schema is unverified, the project does not claim any property of the real EMS data beyond "this is what the script will check for".

## Decisions made despite that
- **Grain:** daily per area for forecasting; hourly per area stored for OLAP and the hourly profile. Hourly forecasting is possible only if the real data has enough counts per area-hour (about 200 ZIPs x 24 h is sparse for small ZIPs); daily is the safe choice.
- **Area:** ZIP for real data (ZCTA is the nearest Census match; not identical). Borough as a fallback if too many ZIP-days are empty.
- **Aggregation on the server** (SoQL GROUP BY) to avoid downloading millions of rows.
- **Weather:** one NOAA station (Central Park), so weather varies by day, not by area.
- **Response time:** only records flagged valid are averaged.

## Risks to check on first real run
1. Column renames or a different severity coding (the `<= 3` high-severity rule is an assumption).
2. Empty ZIP-days, which break the 28-day rolling features (check the "Hourly grid completeness" check).
3. ZIPs with no ACS population (density feature becomes NaN).
4. API rate limits (set `SOCRATA_APP_TOKEN`), and NOAA token limits (1000 rows per request, handled by paging).
5. Seasonal coverage: at least 2 years is recommended so the test period has a matching season in training.

## Gate
The ETL refuses to run if any data-quality check fails (duplicates, invalid timestamps, unmapped areas, coordinates outside NYC, missing weather, hourly vs daily totals disagreeing, incomplete hourly grid).
