/* Staging tables (raw copies of the canonical CSVs, no constraints). Loaded by src/etl/pipeline.py. SQL Server syntax. */
USE SentinelDW;
GO
CREATE TABLE dbo.StgHourlyDemand (hour_ts NVARCHAR(25), area_code NVARCHAR(20), borough NVARCHAR(30),
    incident_count FLOAT, high_severity_count FLOAT, avg_response_seconds FLOAT);
CREATE TABLE dbo.StgDailyIncidentType ([date] NVARCHAR(12), area_code NVARCHAR(20), borough NVARCHAR(30),
    incident_type NVARCHAR(80), severity_group NVARCHAR(10), incident_count FLOAT, avg_response_seconds FLOAT);
CREATE TABLE dbo.StgWeather ([date] NVARCHAR(12), tmax_c FLOAT, tmin_c FLOAT, prcp_mm FLOAT, snow_mm FLOAT);
CREATE TABLE dbo.StgAreas (area_code NVARCHAR(20), area_name NVARCHAR(80), borough NVARCHAR(30),
    population FLOAT, area_sqkm FLOAT, lat FLOAT, lon FLOAT);
GO
/* Bulk-load alternative to the Python ETL (adjust the path):
   BULK INSERT dbo.StgHourlyDemand FROM 'C:\sentinel\data\raw\hourly_demand.csv'
   WITH (FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a', TABLOCK); */
