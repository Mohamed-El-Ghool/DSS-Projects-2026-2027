/* SENTINEL data warehouse: SQL Server (T-SQL) star schema.
   Mirrors src/etl/tables.py (which `python run.py etl` uses via SQLAlchemy).
   NOTE: these T-SQL scripts were written for SQL Server 2019+/2022 but NOT executed in the build sandbox
   (no SQL Server available there). The SQLAlchemy path was tested on SQLite. Run and report any error.
   Usage:  sqlcmd -S localhost -U sa -P <pwd> -i database/schema.sql  (then staging.sql, then load via ETL, then views.sql) */
IF DB_ID('SentinelDW') IS NULL CREATE DATABASE SentinelDW;
GO
USE SentinelDW;
GO

CREATE TABLE dbo.DimDate (
    DateKey INT NOT NULL PRIMARY KEY,                 -- yyyymmdd
    FullDate DATE NOT NULL UNIQUE,
    [Year] INT NOT NULL, [Quarter] INT NOT NULL, [Month] INT NOT NULL, MonthName NVARCHAR(12) NOT NULL,
    WeekOfYear INT NOT NULL, [DayOfWeek] INT NOT NULL, DayName NVARCHAR(12) NOT NULL,
    IsWeekend BIT NOT NULL, IsHoliday BIT NOT NULL
);
CREATE TABLE dbo.DimLocation (
    LocationKey INT NOT NULL PRIMARY KEY,
    AreaCode NVARCHAR(20) NOT NULL UNIQUE, AreaName NVARCHAR(80) NOT NULL, Borough NVARCHAR(30) NOT NULL,
    Population INT NULL CONSTRAINT ck_loc_pop CHECK (Population IS NULL OR Population >= 0),
    AreaSqKm FLOAT NULL, PopDensity FLOAT NULL, Latitude FLOAT NULL, Longitude FLOAT NULL,
    [Source] NVARCHAR(20) NOT NULL                      -- REAL | SIMULATED
);
CREATE TABLE dbo.DimIncidentType (
    IncidentTypeKey INT NOT NULL PRIMARY KEY,
    IncidentTypeName NVARCHAR(80) NOT NULL, Category NVARCHAR(40) NOT NULL,
    [Source] NVARCHAR(10) NOT NULL,                     -- EMS | FIRE (kept distinguishable)
    CONSTRAINT uq_inctype UNIQUE (IncidentTypeName, [Source])
);
CREATE TABLE dbo.DimWeather (
    WeatherKey INT NOT NULL PRIMARY KEY,
    DateKey INT NOT NULL UNIQUE REFERENCES dbo.DimDate(DateKey),
    TmaxC FLOAT NULL, TminC FLOAT NULL, PrcpMm FLOAT NULL, SnowMm FLOAT NULL, WeatherCategory NVARCHAR(20) NOT NULL
);
CREATE TABLE dbo.DimResource (
    ResourceKey INT NOT NULL PRIMARY KEY, ResourceTypeName NVARCHAR(60) NOT NULL,
    CapacityPerUnit FLOAT NULL, UnitCost FLOAT NULL, [Source] NVARCHAR(20) NOT NULL
);
CREATE TABLE dbo.DimScenario (
    ScenarioKey INT IDENTITY(1,1) PRIMARY KEY, ScenarioName NVARCHAR(120) NOT NULL, CreatedAt DATETIME2 NOT NULL,
    TotalResources INT NULL, DemandGrowthPct FLOAT NULL, WeatherScenario NVARCHAR(30) NULL, Mode NVARCHAR(20) NULL, Notes NVARCHAR(MAX) NULL
);
CREATE TABLE dbo.DimAlternative (
    AlternativeKey INT NOT NULL PRIMARY KEY, AlternativeCode NVARCHAR(4) NOT NULL UNIQUE,
    AlternativeName NVARCHAR(60) NOT NULL, Description NVARCHAR(MAX) NULL
);
CREATE TABLE dbo.DimStateOfNature (
    StateKey INT NOT NULL PRIMARY KEY, StateCode NVARCHAR(4) NOT NULL UNIQUE, StateName NVARCHAR(40) NOT NULL,
    DemandMultiplier FLOAT NULL, Probability FLOAT NULL, Description NVARCHAR(MAX) NULL
);

CREATE TABLE dbo.FactHourlyDemand (
    DemandKey INT NOT NULL PRIMARY KEY,
    DateKey INT NOT NULL REFERENCES dbo.DimDate(DateKey),
    HourOfDay INT NOT NULL CONSTRAINT ck_fhd_hr CHECK (HourOfDay BETWEEN 0 AND 23),
    LocationKey INT NOT NULL REFERENCES dbo.DimLocation(LocationKey),
    WeatherKey INT NULL REFERENCES dbo.DimWeather(WeatherKey),
    IncidentCount INT NOT NULL CONSTRAINT ck_fhd_cnt CHECK (IncidentCount >= 0),
    HighSeverityCount INT NOT NULL, AverageResponseSeconds FLOAT NULL, DataSource NVARCHAR(12) NOT NULL,
    CONSTRAINT uq_fhd_grain UNIQUE (DateKey, HourOfDay, LocationKey)
);
CREATE INDEX IX_FHD_Location_Date ON dbo.FactHourlyDemand (LocationKey, DateKey) INCLUDE (IncidentCount, HighSeverityCount);
CREATE INDEX IX_FHD_Date ON dbo.FactHourlyDemand (DateKey);

CREATE TABLE dbo.FactEmergencyIncident (
    IncidentKey INT NOT NULL PRIMARY KEY,
    DateKey INT NOT NULL REFERENCES dbo.DimDate(DateKey),
    LocationKey INT NOT NULL REFERENCES dbo.DimLocation(LocationKey),
    IncidentTypeKey INT NOT NULL REFERENCES dbo.DimIncidentType(IncidentTypeKey),
    WeatherKey INT NULL REFERENCES dbo.DimWeather(WeatherKey),
    SeverityCategory NVARCHAR(10) NOT NULL,
    IncidentCount INT NOT NULL CONSTRAINT ck_fei_cnt CHECK (IncidentCount >= 0), AverageResponseSeconds FLOAT NULL
);
CREATE INDEX IX_FEI_Date_Loc ON dbo.FactEmergencyIncident (DateKey, LocationKey);
CREATE INDEX IX_FEI_Type ON dbo.FactEmergencyIncident (IncidentTypeKey);

CREATE TABLE dbo.FactResourceAllocation (
    AllocationKey INT IDENTITY(1,1) PRIMARY KEY,
    ScenarioKey INT NOT NULL REFERENCES dbo.DimScenario(ScenarioKey),
    LocationKey INT NOT NULL REFERENCES dbo.DimLocation(LocationKey),
    AlternativeKey INT NOT NULL REFERENCES dbo.DimAlternative(AlternativeKey),
    ResourceKey INT NOT NULL REFERENCES dbo.DimResource(ResourceKey),
    AssignedResourceCount INT NOT NULL CONSTRAINT ck_fra_cnt CHECK (AssignedResourceCount >= 0),
    PredictedDemand FLOAT NULL, UnservedDemand FLOAT NULL, AllocationCost FLOAT NULL, UtilityScore FLOAT NULL
);
CREATE TABLE dbo.FactDecisionAnalysis (
    DecisionKey INT IDENTITY(1,1) PRIMARY KEY,
    ScenarioKey INT NOT NULL REFERENCES dbo.DimScenario(ScenarioKey),
    AlternativeKey INT NOT NULL REFERENCES dbo.DimAlternative(AlternativeKey),
    StateKey INT NOT NULL REFERENCES dbo.DimStateOfNature(StateKey),
    PayoffValue FLOAT NOT NULL, RegretValue FLOAT NULL, DecisionCriterion NVARCHAR(20) NULL, SelectedAlternative BIT NULL
);
CREATE TABLE dbo.AuditLog (
    AuditKey INT IDENTITY(1,1) PRIMARY KEY, CreatedAt DATETIME2 NOT NULL, Endpoint NVARCHAR(80) NOT NULL,
    ParamsJson NVARCHAR(MAX) NULL, SummaryJson NVARCHAR(MAX) NULL
);
GO
