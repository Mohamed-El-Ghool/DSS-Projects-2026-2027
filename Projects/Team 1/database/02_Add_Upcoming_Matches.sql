-- FTIDSS: additional UPCOMING matches (Result = 'Scheduled'). Safe to run more than once.
-- After a match is played: Analyst -> Matches -> Edit (set Result + score), then Match Stats -> enter player statistics.
USE FTIDSS_DB;
GO

DECLARE @m TABLE (MatchID INT, OpponentName NVARCHAR(100), MatchDate DATE, MonthName NVARCHAR(20),
                  TournamentStage NVARCHAR(30), OpponentStyle NVARCHAR(30), Venue NVARCHAR(20));
INSERT INTO @m VALUES
 (14, N'Ismaily SC',          '2027-01-09', N'January',  N'League Matchday 1', N'Balanced',   N'Home'),
 (15, N'Smouha SC',           '2027-01-16', N'January',  N'League Matchday 2', N'Low Block',  N'Away'),
 (16, N'ENPPI',               '2027-01-23', N'January',  N'League Matchday 3', N'Unknown',    N'Home'),
 (17, N'Ceramica Cleopatra',  '2027-02-06', N'February', N'League Matchday 4', N'High Press', N'Away'),
 (18, N'Future FC',           '2027-02-13', N'February', N'League Matchday 5', N'Balanced',   N'Home'),
 (19, N'Al Masry',            '2027-02-20', N'February', N'League Matchday 6', N'Unknown',    N'Away');

INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst)
SELECT x.MatchID, x.OpponentName, x.MatchDate, x.MonthName, x.TournamentStage, x.OpponentStyle, x.Venue, N'Scheduled', 0, 0
FROM @m x
WHERE NOT EXISTS (SELECT 1 FROM Matches t WHERE t.MatchID = x.MatchID);
GO

SELECT MatchID, OpponentName, MatchDate, TournamentStage, OpponentStyle, Venue, Result FROM Matches WHERE Result = 'Scheduled' ORDER BY MatchDate;
