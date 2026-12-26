-- OLAP and SQL demonstration queries. Portable ANSI SQL (SQL Server + SQLite).
-- Each block starts with "-- name: <id>"; src/etl/olap.py loads them by name. Parameters use :name.
-- DateKey is yyyymmdd (integer) so range filters are portable.

-- name: sql_select_join
-- SELECT + JOIN: latest 20 hourly rows with area and date attributes
SELECT d.FullDate, f.HourOfDay, l.AreaName, l.Borough, f.IncidentCount, f.HighSeverityCount
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
JOIN DimLocation l ON l.LocationKey = f.LocationKey
ORDER BY d.FullDate DESC, f.HourOfDay DESC, l.AreaName
LIMIT 20;

-- name: sql_group_aggregates
-- GROUP BY + COUNT/SUM/AVG/MIN/MAX per borough
SELECT l.Borough,
       COUNT(*) AS HourlyRows,
       SUM(f.IncidentCount) AS TotalIncidents,
       AVG(f.IncidentCount * 1.0) AS AvgPerAreaHour,
       MIN(f.IncidentCount) AS MinPerAreaHour,
       MAX(f.IncidentCount) AS MaxPerAreaHour
FROM FactHourlyDemand f
JOIN DimLocation l ON l.LocationKey = f.LocationKey
GROUP BY l.Borough
ORDER BY TotalIncidents DESC;

-- name: sql_having_top_areas
-- HAVING: areas whose average daily incidents exceed a threshold
SELECT l.AreaName, l.Borough, SUM(f.IncidentCount) * 1.0 / COUNT(DISTINCT f.DateKey) AS AvgDaily
FROM FactHourlyDemand f
JOIN DimLocation l ON l.LocationKey = f.LocationKey
GROUP BY l.AreaName, l.Borough
HAVING SUM(f.IncidentCount) * 1.0 / COUNT(DISTINCT f.DateKey) > :min_avg_daily
ORDER BY AvgDaily DESC;

-- name: olap_slice_year
-- SLICE: fix the Year dimension, view Borough x Month
SELECT d.Month, l.Borough, SUM(f.IncidentCount) AS Incidents
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
JOIN DimLocation l ON l.LocationKey = f.LocationKey
WHERE d.Year = :year
GROUP BY d.Month, l.Borough
ORDER BY d.Month, l.Borough;

-- name: olap_dice
-- DICE: restrict three dimensions at once (date range, borough, incident type)
SELECT d.FullDate, l.AreaName, t.IncidentTypeName, SUM(e.IncidentCount) AS Incidents
FROM FactEmergencyIncident e
JOIN DimDate d ON d.DateKey = e.DateKey
JOIN DimLocation l ON l.LocationKey = e.LocationKey
JOIN DimIncidentType t ON t.IncidentTypeKey = e.IncidentTypeKey
WHERE e.DateKey BETWEEN :start_key AND :end_key
  AND l.Borough = :borough
  AND t.IncidentTypeName = :incident_type
GROUP BY d.FullDate, l.AreaName, t.IncidentTypeName
ORDER BY d.FullDate, l.AreaName;

-- name: olap_rollup_daily
-- ROLL-UP level 1: hour -> day
SELECT d.FullDate, SUM(f.IncidentCount) AS Incidents, SUM(f.HighSeverityCount) AS HighSeverity
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
WHERE f.DateKey BETWEEN :start_key AND :end_key
GROUP BY d.FullDate
ORDER BY d.FullDate;

-- name: olap_rollup_monthly
-- ROLL-UP level 2: day -> month
SELECT d.Year, d.Month, SUM(f.IncidentCount) AS Incidents, SUM(f.HighSeverityCount) AS HighSeverity
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year, d.Month
ORDER BY d.Year, d.Month;

-- name: olap_rollup_subtotals
-- ROLL-UP with subtotals (UNION ALL form, portable; SQL Server also supports GROUP BY ROLLUP)
SELECT d.Year AS Year, l.Borough AS Borough, SUM(f.IncidentCount) AS Incidents
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey JOIN DimLocation l ON l.LocationKey = f.LocationKey
GROUP BY d.Year, l.Borough
UNION ALL
SELECT d.Year, 'ALL BOROUGHS', SUM(f.IncidentCount)
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year
UNION ALL
SELECT NULL, 'GRAND TOTAL', SUM(f.IncidentCount) FROM FactHourlyDemand f
ORDER BY 1, 2;

-- name: olap_drill_city
-- DRILL-DOWN level 0: city by year
SELECT d.Year, SUM(f.IncidentCount) AS Incidents
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey
GROUP BY d.Year ORDER BY d.Year;

-- name: olap_drill_borough
-- DRILL-DOWN level 1: borough within a year
SELECT l.Borough, SUM(f.IncidentCount) AS Incidents
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey JOIN DimLocation l ON l.LocationKey = f.LocationKey
WHERE d.Year = :year
GROUP BY l.Borough ORDER BY Incidents DESC;

-- name: olap_drill_area
-- DRILL-DOWN level 2: area within a borough and year
SELECT l.AreaName, SUM(f.IncidentCount) AS Incidents, SUM(f.HighSeverityCount) AS HighSeverity
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey JOIN DimLocation l ON l.LocationKey = f.LocationKey
WHERE d.Year = :year AND l.Borough = :borough
GROUP BY l.AreaName ORDER BY Incidents DESC;

-- name: olap_drill_hour
-- DRILL-DOWN level 3: hour of day within one area and year
SELECT f.HourOfDay, SUM(f.IncidentCount) AS Incidents
FROM FactHourlyDemand f JOIN DimDate d ON d.DateKey = f.DateKey JOIN DimLocation l ON l.LocationKey = f.LocationKey
WHERE d.Year = :year AND l.AreaName = :area
GROUP BY f.HourOfDay ORDER BY f.HourOfDay;

-- name: sql_weather_effect
-- Join with weather dimension: average citywide daily incidents by weather category
SELECT w.WeatherCategory, COUNT(*) AS Days, AVG(x.Total * 1.0) AS AvgDailyIncidents
FROM (SELECT f.DateKey, SUM(f.IncidentCount) AS Total FROM FactHourlyDemand f GROUP BY f.DateKey) x
JOIN DimWeather w ON w.DateKey = x.DateKey
GROUP BY w.WeatherCategory
ORDER BY AvgDailyIncidents DESC;

-- name: sql_incident_type_mix
SELECT t.Category, t.IncidentTypeName, SUM(e.IncidentCount) AS Incidents,
       SUM(e.IncidentCount * COALESCE(e.AverageResponseSeconds, 0)) * 1.0 / NULLIF(SUM(e.IncidentCount), 0) AS AvgResponseSeconds
FROM FactEmergencyIncident e JOIN DimIncidentType t ON t.IncidentTypeKey = e.IncidentTypeKey
GROUP BY t.Category, t.IncidentTypeName
ORDER BY Incidents DESC;
