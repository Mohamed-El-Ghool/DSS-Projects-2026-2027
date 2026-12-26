# Data dictionary

## A. Source dataset (real data): NYC EMS Incident Dispatch Data
Official page: https://data.cityofnewyork.us/d/76xm-jjuj (Socrata id `76xm-jjuj`, published by FDNY/NYC OTI).

**Verification status: NOT verified.** The build environment could not reach data.cityofnewyork.us, so the schema was not inspected. The columns below are the ones `src/data/acquire_ems.py` expects. The script downloads the live schema (`python run.py schema`, written to `docs/ems_schema_dump.json`) and stops if any is missing.

| Expected column | Used for |
|---|---|
| `incident_datetime` | hour/day of the incident |
| `initial_call_type` | incident type dimension |
| `initial_severity_level_code` | high-severity flag (level <= 3, an assumption, configurable) |
| `incident_response_seconds_qy` + `valid_incident_rspns_time_indc` | response time (only records flagged valid) |
| `borough`, `zipcode` | geography (area = ZIP) |

Fire incident data (optional) is not wired in. `DimIncidentType.Source` (EMS/FIRE) is there to keep them apart.

## B. Canonical raw files (`data/raw/`)
Written by the acquisition scripts or the simulator. Everything downstream reads only these.

| File | Columns |
|---|---|
| `hourly_demand.csv` | hour_ts, area_code, borough, incident_count, high_severity_count, avg_response_seconds |
| `daily_incident_type.csv` | date, area_code, borough, incident_type, severity_group (HIGH/STANDARD), incident_count, avg_response_seconds |
| `weather_daily.csv` | date, tmax_c, tmin_c, prcp_mm, snow_mm (NOAA GHCND, Central Park station USW00094728) |
| `areas.csv` | area_code, area_name, borough, population, area_sqkm, lat, lon (ACS 5-year B01003 + Census Gazetteer for real data) |
| `source_info.json` | source, download date, period, `kind` = REAL or SIMULATED |

## C. Warehouse (star schema)
| Table | Grain / purpose | Key columns |
|---|---|---|
| DimDate | one row per day | DateKey (yyyymmdd), Year, Quarter, Month, WeekOfYear, DayOfWeek, IsWeekend, IsHoliday |
| DimLocation | one row per area | LocationKey, AreaCode, Borough, Population, AreaSqKm, PopDensity, Latitude, Longitude, Source |
| DimIncidentType | call type | IncidentTypeKey, IncidentTypeName, Category, Source (EMS/FIRE) |
| DimWeather | one row per day | WeatherKey, DateKey, TmaxC, TminC, PrcpMm, SnowMm, WeatherCategory |
| DimResource, DimScenario, DimAlternative, DimStateOfNature | decision-model dimensions | |
| FactHourlyDemand | date x hour x area | IncidentCount, HighSeverityCount, AverageResponseSeconds, DataSource |
| FactEmergencyIncident | date x area x type x severity | IncidentCount, AverageResponseSeconds |
| FactResourceAllocation | scenario x alternative x area | AssignedResourceCount, PredictedDemand, UnservedDemand, AllocationCost, UtilityScore |
| FactDecisionAnalysis | scenario x alternative x state | PayoffValue, RegretValue, DecisionCriterion, SelectedAlternative |
| AuditLog | every API analysis run | Endpoint, ParamsJson, SummaryJson |
| Stg* | staging copies of the raw CSVs | |

`FactEmergencyIncident` holds counts at the day/type/severity grain, not individual incidents: the acquisition aggregates on the server so no multi-million-row download is needed.

Views: `vw_daily_demand` (ML input), `vw_monthly_demand`, `vw_area_summary`, `vw_incident_mix`.

## D. Simulated data (demo)
`src/data/simulate.py`, seed 42, 2022-01-01 to 2023-12-31, 12 zones (`SIM-01..12`) with invented populations and demand rates, real borough centroids, weekday/hourly/seasonal patterns, a heat effect, per-area growth trends. About 3.26 million incidents. **Not real.**
