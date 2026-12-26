-- Analytical views. Plain ANSI SQL so the same file runs on SQL Server 2016+ and SQLite.
-- Statements are separated by semicolons; DROP IF EXISTS first so the script is re-runnable.

DROP VIEW IF EXISTS vw_daily_demand;
CREATE VIEW vw_daily_demand AS
SELECT d.DateKey, d.FullDate, d.Year, d.Quarter, d.Month, d.DayOfWeek, d.IsWeekend, d.IsHoliday,
       l.LocationKey, l.AreaCode, l.AreaName, l.Borough, l.Population, l.PopDensity, l.Latitude, l.Longitude,
       SUM(f.IncidentCount) AS IncidentCount,
       SUM(f.HighSeverityCount) AS HighSeverityCount,
       SUM(f.IncidentCount * COALESCE(f.AverageResponseSeconds, 0)) * 1.0 / NULLIF(SUM(f.IncidentCount), 0) AS AvgResponseSeconds,
       w.TmaxC, w.TminC, w.PrcpMm, w.SnowMm, w.WeatherCategory
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
JOIN DimLocation l ON l.LocationKey = f.LocationKey
LEFT JOIN DimWeather w ON w.WeatherKey = f.WeatherKey
GROUP BY d.DateKey, d.FullDate, d.Year, d.Quarter, d.Month, d.DayOfWeek, d.IsWeekend, d.IsHoliday,
         l.LocationKey, l.AreaCode, l.AreaName, l.Borough, l.Population, l.PopDensity, l.Latitude, l.Longitude,
         w.TmaxC, w.TminC, w.PrcpMm, w.SnowMm, w.WeatherCategory;

DROP VIEW IF EXISTS vw_monthly_demand;
CREATE VIEW vw_monthly_demand AS
SELECT d.Year, d.Month, l.Borough, l.AreaCode, l.AreaName,
       SUM(f.IncidentCount) AS IncidentCount, SUM(f.HighSeverityCount) AS HighSeverityCount
FROM FactHourlyDemand f
JOIN DimDate d ON d.DateKey = f.DateKey
JOIN DimLocation l ON l.LocationKey = f.LocationKey
GROUP BY d.Year, d.Month, l.Borough, l.AreaCode, l.AreaName;

DROP VIEW IF EXISTS vw_area_summary;
CREATE VIEW vw_area_summary AS
SELECT l.LocationKey, l.AreaCode, l.AreaName, l.Borough, l.Population, l.PopDensity, l.Latitude, l.Longitude,
       SUM(f.IncidentCount) AS TotalIncidents,
       SUM(f.HighSeverityCount) AS HighSeverityIncidents,
       AVG(f.IncidentCount * 1.0) AS AvgIncidentsPerHour,
       MAX(f.IncidentCount) AS PeakHourlyIncidents,
       SUM(f.IncidentCount * COALESCE(f.AverageResponseSeconds, 0)) * 1.0 / NULLIF(SUM(f.IncidentCount), 0) AS AvgResponseSeconds
FROM FactHourlyDemand f
JOIN DimLocation l ON l.LocationKey = f.LocationKey
GROUP BY l.LocationKey, l.AreaCode, l.AreaName, l.Borough, l.Population, l.PopDensity, l.Latitude, l.Longitude;

DROP VIEW IF EXISTS vw_incident_mix;
CREATE VIEW vw_incident_mix AS
SELECT d.Year, d.Month, l.Borough, t.IncidentTypeName, t.Category, e.SeverityCategory,
       SUM(e.IncidentCount) AS IncidentCount,
       SUM(e.IncidentCount * COALESCE(e.AverageResponseSeconds, 0)) * 1.0 / NULLIF(SUM(e.IncidentCount), 0) AS AvgResponseSeconds
FROM FactEmergencyIncident e
JOIN DimDate d ON d.DateKey = e.DateKey
JOIN DimLocation l ON l.LocationKey = e.LocationKey
JOIN DimIncidentType t ON t.IncidentTypeKey = e.IncidentTypeKey
GROUP BY d.Year, d.Month, l.Borough, t.IncidentTypeName, t.Category, e.SeverityCategory;
