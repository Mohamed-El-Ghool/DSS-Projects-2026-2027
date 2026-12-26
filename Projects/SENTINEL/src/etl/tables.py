"""Star-schema definition (SQLAlchemy Core). Mirrors database/schema.sql, which adds SQL Server specifics
(filegroup-free, but explicit indexes/constraints). create_all() works on SQL Server and SQLite."""
from __future__ import annotations

from sqlalchemy import (Boolean, Column, Date, DateTime, Float, ForeignKey, Index, Integer, MetaData, String,
                        Table, Text, CheckConstraint, UniqueConstraint)

metadata = MetaData()
NS = String  # NVARCHAR on SQL Server via dialect

DimDate = Table("DimDate", metadata,
    Column("DateKey", Integer, primary_key=True, autoincrement=False),
    Column("FullDate", Date, nullable=False, unique=True),
    Column("Year", Integer, nullable=False), Column("Quarter", Integer, nullable=False),
    Column("Month", Integer, nullable=False), Column("MonthName", NS(12), nullable=False),
    Column("WeekOfYear", Integer, nullable=False), Column("DayOfWeek", Integer, nullable=False),
    Column("DayName", NS(12), nullable=False), Column("IsWeekend", Boolean, nullable=False),
    Column("IsHoliday", Boolean, nullable=False))

DimLocation = Table("DimLocation", metadata,
    Column("LocationKey", Integer, primary_key=True, autoincrement=False),
    Column("AreaCode", NS(20), nullable=False, unique=True), Column("AreaName", NS(80), nullable=False),
    Column("Borough", NS(30), nullable=False), Column("Population", Integer), Column("AreaSqKm", Float),
    Column("PopDensity", Float), Column("Latitude", Float), Column("Longitude", Float),
    Column("Source", NS(20), nullable=False),
    CheckConstraint("Population IS NULL OR Population >= 0", name="ck_loc_pop"))

DimIncidentType = Table("DimIncidentType", metadata,
    Column("IncidentTypeKey", Integer, primary_key=True, autoincrement=False),
    Column("IncidentTypeName", NS(80), nullable=False), Column("Category", NS(40), nullable=False),
    Column("Source", NS(10), nullable=False),  # EMS | FIRE
    UniqueConstraint("IncidentTypeName", "Source", name="uq_inctype"))

DimWeather = Table("DimWeather", metadata,
    Column("WeatherKey", Integer, primary_key=True, autoincrement=False),
    Column("DateKey", Integer, ForeignKey("DimDate.DateKey"), nullable=False, unique=True),
    Column("TmaxC", Float), Column("TminC", Float), Column("PrcpMm", Float), Column("SnowMm", Float),
    Column("WeatherCategory", NS(20), nullable=False))

DimResource = Table("DimResource", metadata,
    Column("ResourceKey", Integer, primary_key=True, autoincrement=False),
    Column("ResourceTypeName", NS(60), nullable=False), Column("CapacityPerUnit", Float),
    Column("UnitCost", Float), Column("Source", NS(20), nullable=False))

DimScenario = Table("DimScenario", metadata,
    Column("ScenarioKey", Integer, primary_key=True, autoincrement=True),
    Column("ScenarioName", NS(120), nullable=False), Column("CreatedAt", DateTime, nullable=False),
    Column("TotalResources", Integer), Column("DemandGrowthPct", Float), Column("WeatherScenario", NS(30)),
    Column("Mode", NS(20)), Column("Notes", Text))

DimAlternative = Table("DimAlternative", metadata,
    Column("AlternativeKey", Integer, primary_key=True, autoincrement=False),
    Column("AlternativeCode", NS(4), nullable=False, unique=True), Column("AlternativeName", NS(60), nullable=False),
    Column("Description", Text))

DimStateOfNature = Table("DimStateOfNature", metadata,
    Column("StateKey", Integer, primary_key=True, autoincrement=False),
    Column("StateCode", NS(4), nullable=False, unique=True), Column("StateName", NS(40), nullable=False),
    Column("DemandMultiplier", Float), Column("Probability", Float), Column("Description", Text))

FactHourlyDemand = Table("FactHourlyDemand", metadata,
    Column("DemandKey", Integer, primary_key=True, autoincrement=False),
    Column("DateKey", Integer, ForeignKey("DimDate.DateKey"), nullable=False),
    Column("HourOfDay", Integer, nullable=False),
    Column("LocationKey", Integer, ForeignKey("DimLocation.LocationKey"), nullable=False),
    Column("WeatherKey", Integer, ForeignKey("DimWeather.WeatherKey")),
    Column("IncidentCount", Integer, nullable=False), Column("HighSeverityCount", Integer, nullable=False),
    Column("AverageResponseSeconds", Float), Column("DataSource", NS(12), nullable=False),
    CheckConstraint("IncidentCount >= 0", name="ck_fhd_cnt"),
    CheckConstraint("HourOfDay BETWEEN 0 AND 23", name="ck_fhd_hr"),
    UniqueConstraint("DateKey", "HourOfDay", "LocationKey", name="uq_fhd_grain"))
Index("IX_FHD_Location_Date", FactHourlyDemand.c.LocationKey, FactHourlyDemand.c.DateKey)
Index("IX_FHD_Date", FactHourlyDemand.c.DateKey)

FactEmergencyIncident = Table("FactEmergencyIncident", metadata,
    Column("IncidentKey", Integer, primary_key=True, autoincrement=False),
    Column("DateKey", Integer, ForeignKey("DimDate.DateKey"), nullable=False),
    Column("LocationKey", Integer, ForeignKey("DimLocation.LocationKey"), nullable=False),
    Column("IncidentTypeKey", Integer, ForeignKey("DimIncidentType.IncidentTypeKey"), nullable=False),
    Column("WeatherKey", Integer, ForeignKey("DimWeather.WeatherKey")),
    Column("SeverityCategory", NS(10), nullable=False),
    Column("IncidentCount", Integer, nullable=False), Column("AverageResponseSeconds", Float),
    CheckConstraint("IncidentCount >= 0", name="ck_fei_cnt"))
Index("IX_FEI_Date_Loc", FactEmergencyIncident.c.DateKey, FactEmergencyIncident.c.LocationKey)
Index("IX_FEI_Type", FactEmergencyIncident.c.IncidentTypeKey)

FactResourceAllocation = Table("FactResourceAllocation", metadata,
    Column("AllocationKey", Integer, primary_key=True, autoincrement=True),
    Column("ScenarioKey", Integer, ForeignKey("DimScenario.ScenarioKey"), nullable=False),
    Column("LocationKey", Integer, ForeignKey("DimLocation.LocationKey"), nullable=False),
    Column("AlternativeKey", Integer, ForeignKey("DimAlternative.AlternativeKey"), nullable=False),
    Column("ResourceKey", Integer, ForeignKey("DimResource.ResourceKey"), nullable=False),
    Column("AssignedResourceCount", Integer, nullable=False), Column("PredictedDemand", Float),
    Column("UnservedDemand", Float), Column("AllocationCost", Float), Column("UtilityScore", Float),
    CheckConstraint("AssignedResourceCount >= 0", name="ck_fra_cnt"))

FactDecisionAnalysis = Table("FactDecisionAnalysis", metadata,
    Column("DecisionKey", Integer, primary_key=True, autoincrement=True),
    Column("ScenarioKey", Integer, ForeignKey("DimScenario.ScenarioKey"), nullable=False),
    Column("AlternativeKey", Integer, ForeignKey("DimAlternative.AlternativeKey"), nullable=False),
    Column("StateKey", Integer, ForeignKey("DimStateOfNature.StateKey"), nullable=False),
    Column("PayoffValue", Float, nullable=False), Column("RegretValue", Float),
    Column("DecisionCriterion", NS(20)), Column("SelectedAlternative", Boolean))

AuditLog = Table("AuditLog", metadata,
    Column("AuditKey", Integer, primary_key=True, autoincrement=True),
    Column("CreatedAt", DateTime, nullable=False), Column("Endpoint", NS(80), nullable=False),
    Column("ParamsJson", Text), Column("SummaryJson", Text))

# staging (raw text-ish copies of the CSVs)
StgHourly = Table("StgHourlyDemand", metadata, Column("hour_ts", NS(25)), Column("area_code", NS(20)),
    Column("borough", NS(30)), Column("incident_count", Float), Column("high_severity_count", Float),
    Column("avg_response_seconds", Float))
StgDaily = Table("StgDailyIncidentType", metadata, Column("date", NS(12)), Column("area_code", NS(20)),
    Column("borough", NS(30)), Column("incident_type", NS(80)), Column("severity_group", NS(10)),
    Column("incident_count", Float), Column("avg_response_seconds", Float))
StgWeather = Table("StgWeather", metadata, Column("date", NS(12)), Column("tmax_c", Float), Column("tmin_c", Float),
    Column("prcp_mm", Float), Column("snow_mm", Float))
StgAreas = Table("StgAreas", metadata, Column("area_code", NS(20)), Column("area_name", NS(80)),
    Column("borough", NS(30)), Column("population", Float), Column("area_sqkm", Float), Column("lat", Float),
    Column("lon", Float))
