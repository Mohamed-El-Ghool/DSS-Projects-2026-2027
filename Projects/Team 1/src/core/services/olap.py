"""Multi-dimensional analytics. Cube: Position x OpponentStyle x Month(Stage); measures AvgRating, Goals, Appearances."""
from django.db import connection

from core.services.sqlrunner import run

FROM = """
FROM PlayerMatchStats s
JOIN Players p ON p.PlayerID = s.PlayerID
JOIN Matches m ON m.MatchID  = s.MatchID"""
PLAYED = "m.Result <> 'Scheduled'"
POS_ORDER = "CASE p.Position WHEN 'GK' THEN 1 WHEN 'DEF' THEN 2 WHEN 'MID' THEN 3 ELSE 4 END"


def cube_cells():
    return run(f"""SELECT p.Position, m.OpponentStyle, m.MonthName AS [Month], m.TournamentStage AS Stage, m.Venue,
       COUNT(*) AS Appearances, SUM(s.Goals) AS Goals, CAST(SUM(s.PerformanceRating) AS FLOAT) AS SumRating{FROM}
WHERE {PLAYED}
GROUP BY p.Position, m.OpponentStyle, m.MonthName, m.TournamentStage, m.Venue""",
               title="Cube cells (Position x OpponentStyle x Month x Stage x Venue)")


def slice_(style):
    return run(f"""SELECT p.Position, COUNT(*) AS Appearances, SUM(s.Goals) AS Goals,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating{FROM}
WHERE m.OpponentStyle = %s AND {PLAYED}
GROUP BY p.Position
ORDER BY {POS_ORDER}""", [style], title=f"SLICE: OpponentStyle = '{style}'")


def dice():
    return run(f"""SELECT p.Position, m.OpponentStyle, COUNT(*) AS Appearances, SUM(s.Goals) AS Goals,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating{FROM}
WHERE m.TournamentStage = 'Round 2' AND m.Venue = 'Home' AND p.Position IN ('MID', 'FWD') AND {PLAYED}
GROUP BY p.Position, m.OpponentStyle
ORDER BY p.Position, m.OpponentStyle""", title="DICE: Stage = Round 2 AND Venue = Home AND Position IN (MID, FWD)")


def rollup():
    title = "ROLL-UP: Month -> Tournament Stage -> Grand Total"
    if connection.vendor == "microsoft":      # SQL Server: native ROLLUP
        return run(f"""SELECT CASE WHEN GROUPING(m.TournamentStage) = 1 THEN 'Grand Total' ELSE m.TournamentStage END AS Stage,
       CASE WHEN GROUPING(m.MonthName) = 1 THEN CASE WHEN GROUPING(m.TournamentStage) = 1 THEN '' ELSE 'Stage Total' END
            ELSE m.MonthName END AS [Month],
       COUNT(*) AS Appearances, SUM(s.Goals) AS Goals, ROUND(AVG(s.PerformanceRating), 2) AS AvgRating{FROM}
WHERE {PLAYED}
GROUP BY ROLLUP (m.TournamentStage, m.MonthName)
ORDER BY GROUPING(m.TournamentStage), m.TournamentStage, GROUPING(m.MonthName), MIN(m.MatchDate)""", title=title)
    # SQLite demo mode: same result with UNION ALL (SQLite has no ROLLUP)
    return run(f"""SELECT Stage, [Month], Appearances, Goals, AvgRating FROM (
  SELECT m.TournamentStage AS Stage, m.MonthName AS [Month], COUNT(*) AS Appearances, SUM(s.Goals) AS Goals,
         ROUND(AVG(s.PerformanceRating), 2) AS AvgRating, 0 AS g1, 0 AS g2, MIN(m.MatchDate) AS d{FROM}
  WHERE {PLAYED} GROUP BY m.TournamentStage, m.MonthName
  UNION ALL
  SELECT m.TournamentStage, 'Stage Total', COUNT(*), SUM(s.Goals), ROUND(AVG(s.PerformanceRating), 2), 0, 1, MIN(m.MatchDate){FROM}
  WHERE {PLAYED} GROUP BY m.TournamentStage
  UNION ALL
  SELECT 'Grand Total', '', COUNT(*), SUM(s.Goals), ROUND(AVG(s.PerformanceRating), 2), 1, 1, MIN(m.MatchDate){FROM}
  WHERE {PLAYED}
) ORDER BY g1, Stage, g2, d""", title=title)


def drill_positions():
    return run(f"""SELECT p.Position, COUNT(DISTINCT p.PlayerID) AS Players, COUNT(*) AS Appearances,
       SUM(s.Goals) AS Goals, ROUND(AVG(s.PerformanceRating), 2) AS AvgRating, ROUND(AVG(s.DistanceCoveredKm), 2) AS AvgKm{FROM}
WHERE {PLAYED}
GROUP BY p.Position
ORDER BY {POS_ORDER}""", title="DRILL-DOWN level 1: Position summary")


def drill_players(position):
    return run(f"""SELECT p.PlayerID, p.FullName, COUNT(*) AS Appearances, SUM(s.Goals) AS Goals,
       SUM(s.Assists) AS Assists, ROUND(AVG(s.PerformanceRating), 2) AS AvgRating{FROM}
WHERE p.Position = %s AND {PLAYED}
GROUP BY p.PlayerID, p.FullName
ORDER BY p.FullName""", [position], title=f"DRILL-DOWN level 2: Players in {position}")


def drill_matches(player_id):
    return run(f"""SELECT m.MatchDate, m.OpponentName, m.OpponentStyle, m.Venue, s.TacticalPlanUsed,
       s.MinutesPlayed, s.Goals, s.Assists, s.PerformanceRating{FROM}
WHERE p.PlayerID = %s AND {PLAYED}
ORDER BY m.MatchDate""", [player_id], title="DRILL-DOWN level 3: Match-by-match")


# ---------- SQL Explorer presets (SELECT / JOIN / GROUP BY / HAVING / aggregates) ----------
PRESETS = [
    (1, "Eligible players (JOIN)", "Players cleared or limited by the medical gate, best base fitness first."),
    (2, "Recent readiness ranking (JOIN + GROUP BY + AVG)", "Average readiness over the last 7 recorded days for non-unavailable players."),
    (3, "Performance by position (GROUP BY + aggregates)", "Appearances, goals and average rating per position."),
    (4, "Results by opponent style (GROUP BY)", "How the team performed against each opponent style."),
    (5, "Tactical plan x opponent style (evidence for the payoff matrix)", "Average rating and goals per tactical plan against each style."),
    (6, "Pain / high-fatigue alerts (JOIN + WHERE)", "Latest check-ins reporting pain or fatigue >= 7."),
    (7, "Top performers (JOIN + GROUP BY + HAVING)", "Players with at least 5 appearances ranked by average rating."),
]


def preset(pid):
    from core.models import DailyWellness
    from django.db.models import Max
    params = None
    if pid == 1:
        sql = """SELECT p.PlayerID, p.FullName, p.Position, p.BaseFitness, m.AvailabilityStatus
FROM Players p
JOIN MedicalRecords m ON m.PlayerID = p.PlayerID
WHERE m.AvailabilityStatus IN ('Available', 'Limited')
ORDER BY p.BaseFitness DESC"""
    elif pid == 2:
        last = DailyWellness.objects.aggregate(m=Max("entry_date"))["m"]
        from datetime import timedelta
        params = [last - timedelta(days=6)] if last else ["1900-01-01"]
        sql = """SELECT p.FullName, p.Position, m.AvailabilityStatus, ROUND(AVG(w.ReadinessScore), 1) AS AvgReadiness7d
FROM Players p
JOIN DailyWellness w ON w.PlayerID = p.PlayerID
JOIN MedicalRecords m ON m.PlayerID = p.PlayerID
WHERE m.AvailabilityStatus <> 'Unavailable' AND w.EntryDate >= %s
GROUP BY p.FullName, p.Position, m.AvailabilityStatus
ORDER BY AvgReadiness7d DESC"""
    elif pid == 3:
        sql = """SELECT p.Position, COUNT(*) AS Appearances, SUM(s.Goals) AS Goals, SUM(s.Assists) AS Assists,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating, ROUND(AVG(s.DistanceCoveredKm), 2) AS AvgKm
FROM PlayerMatchStats s
JOIN Players p ON p.PlayerID = s.PlayerID
GROUP BY p.Position
ORDER BY AvgRating DESC"""
    elif pid == 4:
        sql = """SELECT OpponentStyle, COUNT(*) AS MatchesPlayed, SUM(GoalsFor) AS GoalsFor, SUM(GoalsAgainst) AS GoalsAgainst,
       SUM(CASE WHEN Result = 'Won' THEN 1 ELSE 0 END) AS Wins
FROM Matches
WHERE Result <> 'Scheduled'
GROUP BY OpponentStyle
ORDER BY MatchesPlayed DESC"""
    elif pid == 5:
        sql = """SELECT s.TacticalPlanUsed, m.OpponentStyle, COUNT(*) AS Appearances,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating, SUM(s.Goals) AS Goals
FROM PlayerMatchStats s
JOIN Matches m ON m.MatchID = s.MatchID
GROUP BY s.TacticalPlanUsed, m.OpponentStyle
ORDER BY s.TacticalPlanUsed, m.OpponentStyle"""
    elif pid == 6:
        sql = """SELECT p.FullName, p.Position, w.EntryDate, w.FatigueLevel, w.MuscleSoreness, w.HasPain, w.ReadinessScore
FROM DailyWellness w
JOIN Players p ON p.PlayerID = w.PlayerID
WHERE w.EntryDate = (SELECT MAX(EntryDate) FROM DailyWellness) AND (w.HasPain = 1 OR w.FatigueLevel >= 7)
ORDER BY w.ReadinessScore"""
    else:
        pid = 7
        sql = """SELECT p.FullName, p.Position, COUNT(*) AS Appearances, SUM(s.Goals) AS Goals,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating
FROM PlayerMatchStats s
JOIN Players p ON p.PlayerID = s.PlayerID
GROUP BY p.FullName, p.Position
HAVING COUNT(*) >= 5
ORDER BY AvgRating DESC"""
    return run(sql, params, title=next(t for i, t, _ in PRESETS if i == pid))
