# Star schema (ERD)

```mermaid
erDiagram
  DimDate ||--o{ FactHourlyDemand : DateKey
  DimLocation ||--o{ FactHourlyDemand : LocationKey
  DimWeather ||--o{ FactHourlyDemand : WeatherKey
  DimDate ||--o{ FactEmergencyIncident : DateKey
  DimLocation ||--o{ FactEmergencyIncident : LocationKey
  DimIncidentType ||--o{ FactEmergencyIncident : IncidentTypeKey
  DimWeather ||--o{ FactEmergencyIncident : WeatherKey
  DimDate ||--|| DimWeather : DateKey
  DimScenario ||--o{ FactResourceAllocation : ScenarioKey
  DimLocation ||--o{ FactResourceAllocation : LocationKey
  DimAlternative ||--o{ FactResourceAllocation : AlternativeKey
  DimResource ||--o{ FactResourceAllocation : ResourceKey
  DimScenario ||--o{ FactDecisionAnalysis : ScenarioKey
  DimAlternative ||--o{ FactDecisionAnalysis : AlternativeKey
  DimStateOfNature ||--o{ FactDecisionAnalysis : StateKey
  FactHourlyDemand { int DemandKey PK int HourOfDay int IncidentCount int HighSeverityCount float AverageResponseSeconds }
  FactEmergencyIncident { int IncidentKey PK string SeverityCategory int IncidentCount float AverageResponseSeconds }
  FactResourceAllocation { int AllocationKey PK int AssignedResourceCount float PredictedDemand float UnservedDemand float UtilityScore }
  FactDecisionAnalysis { int DecisionKey PK float PayoffValue float RegretValue string DecisionCriterion bool SelectedAlternative }
  DimDate { int DateKey PK date FullDate int Year int Month bool IsHoliday }
  DimLocation { int LocationKey PK string AreaCode string Borough int Population float Latitude float Longitude string Source }
  DimIncidentType { int IncidentTypeKey PK string IncidentTypeName string Category string Source }
  DimWeather { int WeatherKey PK int DateKey float TmaxC float PrcpMm string WeatherCategory }
  DimScenario { int ScenarioKey PK string ScenarioName int TotalResources float DemandGrowthPct }
  DimAlternative { int AlternativeKey PK string AlternativeCode string AlternativeName }
  DimStateOfNature { int StateKey PK string StateCode float DemandMultiplier float Probability }
  DimResource { int ResourceKey PK string ResourceTypeName }
```
Hierarchies for OLAP: Date (Year > Quarter > Month > Day > Hour), Location (City > Borough > Area), Incident type (Category > Type).
