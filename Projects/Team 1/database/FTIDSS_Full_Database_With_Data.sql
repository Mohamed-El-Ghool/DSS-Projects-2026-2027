CREATE DATABASE FTIDSS_DB;
GO
USE FTIDSS_DB;
GO

CREATE TABLE Players (
    PlayerID INT PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Position NVARCHAR(10) NOT NULL,
    Age INT NOT NULL,
    BaseFitness DECIMAL(5,2),
    BasePerformance DECIMAL(5,2),
    TacticalFit DECIMAL(5,2)
);

CREATE TABLE Matches (
    MatchID INT PRIMARY KEY,
    OpponentName NVARCHAR(100) NOT NULL,
    MatchDate DATE NOT NULL,
    MonthName NVARCHAR(20),
    TournamentStage NVARCHAR(30),
    OpponentStyle NVARCHAR(30),
    Venue NVARCHAR(20),
    Result NVARCHAR(20),
    GoalsFor INT,
    GoalsAgainst INT
);

CREATE TABLE DailyWellness (
    WellnessID INT PRIMARY KEY,
    PlayerID INT FOREIGN KEY REFERENCES Players(PlayerID),
    EntryDate DATE NOT NULL,
    SleepHours INT,
    FatigueLevel INT,
    MuscleSoreness INT,
    HasPain BIT,
    ReadinessScore DECIMAL(5,2)
);

CREATE TABLE MedicalRecords (
    RecordID INT PRIMARY KEY,
    PlayerID INT FOREIGN KEY REFERENCES Players(PlayerID),
    ReportDate DATE NOT NULL,
    AvailabilityStatus NVARCHAR(20),
    Diagnosis NVARCHAR(100),
    DoctorNotes NVARCHAR(255)
);

CREATE TABLE PlayerMatchStats (
    StatID INT PRIMARY KEY,
    MatchID INT FOREIGN KEY REFERENCES Matches(MatchID),
    PlayerID INT FOREIGN KEY REFERENCES Players(PlayerID),
    TacticalPlanUsed NVARCHAR(50),
    MinutesPlayed INT,
    Goals INT,
    Assists INT,
    PassAccuracyPct DECIMAL(5,2),
    DistanceCoveredKm DECIMAL(5,2),
    PerformanceRating DECIMAL(4,2)
);

CREATE TABLE TacticalPayoffMatrix (
    PayoffID INT PRIMARY KEY,
    DecisionAlternative NVARCHAR(50),
    StateOfNature NVARCHAR(50),
    StateProbability DECIMAL(4,2),
    PayoffValue DECIMAL(6,2),
    AnalyticalRationale NVARCHAR(255)
);
GO

-- Insert data into Players (22 rows)
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (1, N'Mohamed El-Shenawy', N'GK', 35, 92, 85, 88);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (2, N'Mostafa Shobeir', N'GK', 26, 86, 84, 82);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (3, N'Mohamed Abdelmonem', N'DEF', 27, 90, 89, 87);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (4, N'Ramy Rabia', N'DEF', 33, 83, 81, 84);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (5, N'Yasser Ibrahim', N'DEF', 33, 84, 82, 83);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (6, N'Mohamed Hany', N'DEF', 30, 85, 84, 85);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (7, N'Ali Maaloul', N'DEF', 36, 87, 88, 90);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (8, N'Karim Fouad', N'DEF', 26, 84, 82, 83);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (9, N'Omar Kamal', N'DEF', 32, 85, 83, 84);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (10, N'Marwan Attia', N'MID', 28, 89, 88, 90);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (11, N'Emam Ashour', N'MID', 28, 91, 92, 91);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (12, N'Amr El-Solia', N'MID', 36, 82, 80, 86);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (13, N'Aliou Dieng', N'MID', 28, 88, 86, 87);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (14, N'Ahmed Nabil Koka', N'MID', 25, 83, 82, 84);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (15, N'Mohamed Magdy Afsha', N'MID', 30, 85, 86, 89);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (16, N'Hussein El-Shahat', N'FWD', 34, 87, 88, 88);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (17, N'Percy Tau', N'FWD', 32, 86, 87, 88);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (18, N'Wessam Abou Ali', N'FWD', 27, 91, 93, 90);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (19, N'Reda Slim', N'FWD', 26, 84, 85, 84);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (20, N'Taher Mohamed', N'FWD', 29, 82, 81, 82);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (21, N'Kahraba', N'FWD', 32, 84, 85, 85);
INSERT INTO Players (PlayerID, FullName, Position, Age, BaseFitness, BasePerformance, TacticalFit) VALUES (22, N'Ahmed Abdelkader', N'FWD', 27, 83, 84, 83);

-- Insert data into Matches (13 rows)
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (1, N'Zamalek SC', N'2026-09-12', N'September', N'Round 1', N'High Press', N'Home', N'Won', 2, 1);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (2, N'Pyramids FC', N'2026-09-19', N'September', N'Round 1', N'Balanced', N'Away', N'Draw', 1, 1);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (3, N'Al Masry', N'2026-09-26', N'September', N'Round 1', N'Low Block', N'Home', N'Won', 3, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (4, N'Smouha SC', N'2026-10-03', N'October', N'Round 1', N'Low Block', N'Away', N'Won', 2, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (5, N'ENPPI', N'2026-10-14', N'October', N'Round 1', N'Balanced', N'Home', N'Won', 1, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (6, N'Future FC', N'2026-10-24', N'October', N'Round 1', N'High Press', N'Away', N'Lost', 1, 2);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (7, N'ZED FC', N'2026-11-02', N'November', N'Round 2', N'Balanced', N'Home', N'Won', 2, 1);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (8, N'Ismaily SC', N'2026-11-11', N'November', N'Round 2', N'Low Block', N'Away', N'Won', 3, 1);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (9, N'Al Ittihad', N'2026-11-20', N'November', N'Round 2', N'Balanced', N'Home', N'Draw', 0, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (10, N'Ceramica Cleopatra', N'2026-11-28', N'November', N'Round 2', N'High Press', N'Away', N'Won', 2, 1);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (11, N'Bank Al Ahly', N'2026-12-03', N'December', N'Round 2', N'Low Block', N'Home', N'Won', 1, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (12, N'El Gouna', N'2026-12-06', N'December', N'Round 2', N'Balanced', N'Away', N'Won', 2, 0);
INSERT INTO Matches (MatchID, OpponentName, MatchDate, MonthName, TournamentStage, OpponentStyle, Venue, Result, GoalsFor, GoalsAgainst) VALUES (13, N'Pyramids FC (Final)', N'2026-12-12', N'December', N'Final', N'Unknown', N'Home', N'Scheduled', 0, 0);

-- Insert data into DailyWellness (154 rows)
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (1, 1, N'2026-12-02', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (2, 2, N'2026-12-02', 9, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (3, 3, N'2026-12-02', 9, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (4, 4, N'2026-12-02', 6, 7, 7, 0, 56);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (5, 5, N'2026-12-02', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (6, 6, N'2026-12-02', 7, 3, 3, 0, 94);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (7, 7, N'2026-12-02', 6, 8, 7, 1, 52);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (8, 8, N'2026-12-02', 7, 3, 3, 0, 94);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (9, 9, N'2026-12-02', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (10, 10, N'2026-12-02', 9, 4, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (11, 11, N'2026-12-02', 8, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (12, 12, N'2026-12-02', 6, 9, 8, 1, 45);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (13, 13, N'2026-12-02', 9, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (14, 14, N'2026-12-02', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (15, 15, N'2026-12-02', 6, 5, 5, 0, 70);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (16, 16, N'2026-12-02', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (17, 17, N'2026-12-02', 7, 6, 6, 0, 73);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (18, 18, N'2026-12-02', 8, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (19, 19, N'2026-12-02', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (20, 20, N'2026-12-02', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (21, 21, N'2026-12-02', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (22, 22, N'2026-12-02', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (23, 1, N'2026-12-03', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (24, 2, N'2026-12-03', 8, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (25, 3, N'2026-12-03', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (26, 4, N'2026-12-03', 7, 6, 6, 0, 73);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (27, 5, N'2026-12-03', 9, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (28, 6, N'2026-12-03', 9, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (29, 7, N'2026-12-03', 6, 7, 7, 1, 56);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (30, 8, N'2026-12-03', 8, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (31, 9, N'2026-12-03', 8, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (32, 10, N'2026-12-03', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (33, 11, N'2026-12-03', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (34, 12, N'2026-12-03', 5, 7, 7, 1, 46);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (35, 13, N'2026-12-03', 9, 4, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (36, 14, N'2026-12-03', 7, 4, 4, 0, 87);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (37, 15, N'2026-12-03', 6, 7, 5, 0, 62);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (38, 16, N'2026-12-03', 8, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (39, 17, N'2026-12-03', 6, 7, 5, 0, 62);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (40, 18, N'2026-12-03', 8, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (41, 19, N'2026-12-03', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (42, 20, N'2026-12-03', 9, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (43, 21, N'2026-12-03', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (44, 22, N'2026-12-03', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (45, 1, N'2026-12-04', 9, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (46, 2, N'2026-12-04', 8, 4, 4, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (47, 3, N'2026-12-04', 8, 4, 4, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (48, 4, N'2026-12-04', 6, 7, 7, 0, 56);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (49, 5, N'2026-12-04', 8, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (50, 6, N'2026-12-04', 9, 4, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (51, 7, N'2026-12-04', 5, 7, 8, 1, 43);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (52, 8, N'2026-12-04', 7, 4, 4, 0, 87);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (53, 9, N'2026-12-04', 7, 4, 4, 0, 87);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (54, 10, N'2026-12-04', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (55, 11, N'2026-12-04', 9, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (56, 12, N'2026-12-04', 6, 8, 8, 1, 49);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (57, 13, N'2026-12-04', 7, 3, 2, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (58, 14, N'2026-12-04', 7, 3, 3, 0, 94);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (59, 15, N'2026-12-04', 7, 7, 6, 0, 69);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (60, 16, N'2026-12-04', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (61, 17, N'2026-12-04', 7, 5, 5, 0, 80);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (62, 18, N'2026-12-04', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (63, 19, N'2026-12-04', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (64, 20, N'2026-12-04', 9, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (65, 21, N'2026-12-04', 9, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (66, 22, N'2026-12-04', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (67, 1, N'2026-12-05', 8, 4, 4, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (68, 2, N'2026-12-05', 8, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (69, 3, N'2026-12-05', 8, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (70, 4, N'2026-12-05', 7, 6, 7, 0, 70);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (71, 5, N'2026-12-05', 8, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (72, 6, N'2026-12-05', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (73, 7, N'2026-12-05', 5, 7, 8, 1, 43);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (74, 8, N'2026-12-05', 8, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (75, 9, N'2026-12-05', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (76, 10, N'2026-12-05', 9, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (77, 11, N'2026-12-05', 7, 3, 3, 0, 94);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (78, 12, N'2026-12-05', 6, 9, 9, 1, 42);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (79, 13, N'2026-12-05', 9, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (80, 14, N'2026-12-05', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (81, 15, N'2026-12-05', 7, 6, 6, 0, 73);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (82, 16, N'2026-12-05', 8, 4, 4, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (83, 17, N'2026-12-05', 7, 5, 5, 0, 80);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (84, 18, N'2026-12-05', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (85, 19, N'2026-12-05', 9, 4, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (86, 20, N'2026-12-05', 8, 4, 4, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (87, 21, N'2026-12-05', 9, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (88, 22, N'2026-12-05', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (89, 1, N'2026-12-06', 7, 4, 2, 0, 93);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (90, 2, N'2026-12-06', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (91, 3, N'2026-12-06', 9, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (92, 4, N'2026-12-06', 6, 7, 6, 0, 59);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (93, 5, N'2026-12-06', 7, 2, 3, 0, 98);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (94, 6, N'2026-12-06', 7, 3, 2, 0, 97);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (95, 7, N'2026-12-06', 5, 9, 9, 1, 32);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (96, 8, N'2026-12-06', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (97, 9, N'2026-12-06', 9, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (98, 10, N'2026-12-06', 7, 4, 2, 0, 93);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (99, 11, N'2026-12-06', 8, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (100, 12, N'2026-12-06', 6, 8, 7, 1, 52);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (101, 13, N'2026-12-06', 9, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (102, 14, N'2026-12-06', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (103, 15, N'2026-12-06', 7, 6, 7, 0, 70);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (104, 16, N'2026-12-06', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (105, 17, N'2026-12-06', 7, 5, 6, 0, 77);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (106, 18, N'2026-12-06', 7, 4, 4, 0, 87);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (107, 19, N'2026-12-06', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (108, 20, N'2026-12-06', 9, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (109, 21, N'2026-12-06', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (110, 22, N'2026-12-06', 8, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (111, 1, N'2026-12-07', 9, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (112, 2, N'2026-12-07', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (113, 3, N'2026-12-07', 8, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (114, 4, N'2026-12-07', 7, 5, 5, 1, 80);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (115, 5, N'2026-12-07', 7, 4, 4, 0, 87);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (116, 6, N'2026-12-07', 7, 2, 3, 0, 98);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (117, 7, N'2026-12-07', 5, 8, 7, 1, 42);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (118, 8, N'2026-12-07', 8, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (119, 9, N'2026-12-07', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (120, 10, N'2026-12-07', 8, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (121, 11, N'2026-12-07', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (122, 12, N'2026-12-07', 5, 7, 9, 1, 40);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (123, 13, N'2026-12-07', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (124, 14, N'2026-12-07', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (125, 15, N'2026-12-07', 7, 6, 7, 1, 70);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (126, 16, N'2026-12-07', 8, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (127, 17, N'2026-12-07', 7, 7, 6, 1, 69);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (128, 18, N'2026-12-07', 9, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (129, 19, N'2026-12-07', 8, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (130, 20, N'2026-12-07', 7, 2, 4, 0, 95);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (131, 21, N'2026-12-07', 8, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (132, 22, N'2026-12-07', 8, 4, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (133, 1, N'2026-12-08', 9, 3, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (134, 2, N'2026-12-08', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (135, 3, N'2026-12-08', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (136, 4, N'2026-12-08', 7, 6, 6, 1, 73);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (137, 5, N'2026-12-08', 9, 4, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (138, 6, N'2026-12-08', 8, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (139, 7, N'2026-12-08', 5, 8, 9, 1, 36);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (140, 8, N'2026-12-08', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (141, 9, N'2026-12-08', 8, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (142, 10, N'2026-12-08', 8, 3, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (143, 11, N'2026-12-08', 7, 3, 3, 0, 94);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (144, 12, N'2026-12-08', 5, 8, 9, 1, 36);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (145, 13, N'2026-12-08', 7, 2, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (146, 14, N'2026-12-08', 7, 4, 3, 0, 90);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (147, 15, N'2026-12-08', 6, 6, 7, 1, 60);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (148, 16, N'2026-12-08', 9, 4, 2, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (149, 17, N'2026-12-08', 7, 6, 6, 1, 73);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (150, 18, N'2026-12-08', 9, 2, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (151, 19, N'2026-12-08', 9, 3, 4, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (152, 20, N'2026-12-08', 8, 2, 3, 0, 100);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (153, 21, N'2026-12-08', 7, 3, 4, 0, 91);
INSERT INTO DailyWellness (WellnessID, PlayerID, EntryDate, SleepHours, FatigueLevel, MuscleSoreness, HasPain, ReadinessScore) VALUES (154, 22, N'2026-12-08', 9, 2, 2, 0, 100);

-- Insert data into MedicalRecords (22 rows)
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (1, 1, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (2, 2, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (3, 3, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (4, 4, N'2026-12-08', N'Limited', N'Minor Thigh Tightness', N'Max 45-60 mins allowed; avoid high-press intensity.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (5, 5, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (6, 6, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (7, 7, N'2026-12-08', N'Unavailable', N'Hamstring Strain Grade 2', N'Out for 2 weeks; strictly excluded.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (8, 8, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (9, 9, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (10, 10, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (11, 11, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (12, 12, N'2026-12-08', N'Unavailable', N'Calf Muscle Tear', N'Rehab phase; do not select.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (13, 13, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (14, 14, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (15, 15, N'2026-12-08', N'Limited', N'Minor Thigh Tightness', N'Max 45-60 mins allowed; avoid high-press intensity.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (16, 16, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (17, 17, N'2026-12-08', N'Limited', N'Minor Thigh Tightness', N'Max 45-60 mins allowed; avoid high-press intensity.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (18, 18, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (19, 19, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (20, 20, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (21, 21, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');
INSERT INTO MedicalRecords (RecordID, PlayerID, ReportDate, AvailabilityStatus, Diagnosis, DoctorNotes) VALUES (22, 22, N'2026-12-08', N'Available', N'Fit', N'Cleared for full 90 minutes.');

-- Insert data into PlayerMatchStats (192 rows)
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (1, 1, 20, N'Defensive (5-3-2)', 90, 0, 0, 82.0, 10.98, 6.69);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (2, 1, 17, N'Defensive (5-3-2)', 60, 0, 1, 86.9, 7.43, 7.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (3, 1, 4, N'Defensive (5-3-2)', 75, 0, 0, 79.9, 8.69, 6.07);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (4, 1, 14, N'Defensive (5-3-2)', 90, 0, 1, 78.3, 11.56, 7.27);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (5, 1, 19, N'Defensive (5-3-2)', 75, 0, 0, 84.4, 9.3, 6.94);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (6, 1, 16, N'Defensive (5-3-2)', 90, 0, 0, 92.9, 10.85, 7.08);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (7, 1, 11, N'Defensive (5-3-2)', 60, 0, 0, 88.3, 6.38, 7.45);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (8, 1, 5, N'Defensive (5-3-2)', 90, 0, 0, 87.2, 9.85, 6.87);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (9, 1, 3, N'Defensive (5-3-2)', 90, 0, 0, 93.4, 11.94, 6.82);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (10, 1, 18, N'Defensive (5-3-2)', 60, 0, 0, 78.6, 7.45, 7.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (11, 1, 7, N'Defensive (5-3-2)', 90, 0, 0, 78.4, 11.7, 6.82);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (12, 1, 8, N'Defensive (5-3-2)', 75, 0, 0, 93.0, 8.0, 6.48);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (13, 1, 2, N'Defensive (5-3-2)', 60, 0, 0, 90.0, 7.79, 7.21);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (14, 1, 15, N'Defensive (5-3-2)', 75, 0, 1, 92.9, 9.85, 7.21);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (15, 1, 1, N'Defensive (5-3-2)', 60, 0, 0, 84.0, 7.3, 6.8);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (16, 1, 22, N'Defensive (5-3-2)', 90, 0, 1, 78.2, 11.94, 6.71);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (17, 2, 13, N'Balanced (4-2-3-1)', 75, 2, 0, 85.2, 8.58, 7.91);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (18, 2, 1, N'Balanced (4-2-3-1)', 90, 0, 1, 79.8, 12.01, 7.67);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (19, 2, 15, N'Balanced (4-2-3-1)', 30, 0, 0, 92.2, 3.48, 6.5);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (20, 2, 7, N'Balanced (4-2-3-1)', 75, 0, 0, 91.9, 9.8, 6.97);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (21, 2, 20, N'Balanced (4-2-3-1)', 90, 0, 1, 86.2, 10.13, 6.96);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (22, 2, 21, N'Balanced (4-2-3-1)', 60, 0, 3, 84.0, 6.48, 8.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (23, 2, 4, N'Balanced (4-2-3-1)', 30, 0, 0, 83.3, 3.56, 6.23);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (24, 2, 11, N'Balanced (4-2-3-1)', 90, 0, 0, 79.9, 9.82, 7.51);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (25, 2, 10, N'Balanced (4-2-3-1)', 90, 0, 0, 84.4, 10.79, 6.62);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (26, 2, 5, N'Balanced (4-2-3-1)', 90, 0, 1, 93.5, 9.62, 7.35);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (27, 2, 6, N'Balanced (4-2-3-1)', 30, 0, 0, 82.0, 3.79, 6.3);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (28, 2, 17, N'Balanced (4-2-3-1)', 90, 0, 0, 93.9, 11.38, 6.84);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (29, 2, 2, N'Balanced (4-2-3-1)', 90, 0, 1, 84.3, 9.79, 6.96);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (30, 2, 3, N'Balanced (4-2-3-1)', 90, 0, 0, 83.7, 11.08, 6.7);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (31, 2, 8, N'Balanced (4-2-3-1)', 90, 0, 0, 78.5, 10.26, 6.47);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (32, 2, 19, N'Balanced (4-2-3-1)', 60, 1, 3, 87.8, 7.09, 9.03);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (33, 3, 21, N'Offensive (4-3-3)', 90, 0, 0, 84.6, 11.6, 6.78);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (34, 3, 14, N'Offensive (4-3-3)', 90, 0, 1, 91.3, 11.04, 6.52);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (35, 3, 17, N'Offensive (4-3-3)', 90, 0, 0, 78.9, 11.83, 7.27);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (36, 3, 2, N'Offensive (4-3-3)', 60, 1, 0, 93.1, 7.86, 7.07);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (37, 3, 3, N'Offensive (4-3-3)', 30, 0, 0, 82.4, 3.35, 7.5);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (38, 3, 15, N'Offensive (4-3-3)', 90, 0, 0, 88.7, 10.9, 7.15);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (39, 3, 13, N'Offensive (4-3-3)', 90, 0, 2, 90.7, 11.09, 7.66);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (40, 3, 20, N'Offensive (4-3-3)', 60, 0, 0, 81.4, 6.58, 5.99);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (41, 3, 5, N'Offensive (4-3-3)', 30, 0, 0, 86.9, 3.25, 6.79);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (42, 3, 19, N'Offensive (4-3-3)', 90, 0, 1, 88.0, 11.83, 7.65);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (43, 3, 7, N'Offensive (4-3-3)', 75, 0, 0, 90.3, 8.07, 6.59);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (44, 3, 8, N'Offensive (4-3-3)', 30, 0, 0, 88.1, 3.38, 6.14);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (45, 3, 6, N'Offensive (4-3-3)', 90, 0, 0, 84.4, 11.38, 6.4);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (46, 3, 18, N'Offensive (4-3-3)', 75, 0, 1, 88.7, 8.3, 7.53);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (47, 3, 16, N'Offensive (4-3-3)', 90, 1, 0, 78.5, 10.98, 7.67);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (48, 3, 10, N'Offensive (4-3-3)', 75, 0, 0, 86.1, 9.47, 6.58);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (49, 4, 21, N'Offensive (4-3-3)', 90, 0, 0, 86.2, 9.92, 6.68);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (50, 4, 20, N'Offensive (4-3-3)', 90, 0, 1, 81.0, 10.07, 6.75);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (51, 4, 1, N'Offensive (4-3-3)', 30, 0, 0, 86.5, 3.82, 6.36);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (52, 4, 4, N'Offensive (4-3-3)', 90, 0, 0, 92.3, 10.88, 6.51);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (53, 4, 7, N'Offensive (4-3-3)', 60, 0, 0, 84.4, 6.52, 7.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (54, 4, 12, N'Offensive (4-3-3)', 75, 0, 0, 81.4, 8.65, 6.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (55, 4, 16, N'Offensive (4-3-3)', 90, 0, 0, 83.7, 11.25, 7.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (56, 4, 3, N'Offensive (4-3-3)', 75, 0, 0, 89.9, 8.89, 6.75);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (57, 4, 5, N'Offensive (4-3-3)', 90, 0, 0, 87.7, 10.16, 6.56);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (58, 4, 18, N'Offensive (4-3-3)', 30, 0, 0, 79.6, 3.3, 7.19);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (59, 4, 17, N'Offensive (4-3-3)', 75, 1, 1, 91.5, 8.03, 7.48);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (60, 4, 22, N'Offensive (4-3-3)', 60, 1, 0, 93.5, 7.89, 7.64);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (61, 4, 14, N'Offensive (4-3-3)', 90, 0, 1, 89.5, 10.94, 6.94);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (62, 4, 8, N'Offensive (4-3-3)', 60, 0, 0, 83.2, 7.1, 6.57);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (63, 4, 13, N'Offensive (4-3-3)', 90, 0, 1, 79.4, 10.87, 7.71);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (64, 4, 11, N'Offensive (4-3-3)', 60, 0, 0, 83.4, 6.58, 6.92);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (65, 5, 19, N'Balanced (4-2-3-1)', 75, 0, 0, 79.4, 8.23, 6.3);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (66, 5, 3, N'Balanced (4-2-3-1)', 90, 0, 0, 84.6, 10.44, 7.55);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (67, 5, 18, N'Balanced (4-2-3-1)', 30, 1, 2, 84.1, 4.0, 9.06);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (68, 5, 20, N'Balanced (4-2-3-1)', 75, 1, 1, 80.6, 8.29, 7.79);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (69, 5, 21, N'Balanced (4-2-3-1)', 90, 0, 1, 87.4, 11.34, 7.15);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (70, 5, 22, N'Balanced (4-2-3-1)', 30, 1, 0, 85.0, 3.69, 7.18);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (71, 5, 11, N'Balanced (4-2-3-1)', 90, 0, 1, 79.9, 12.04, 7.89);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (72, 5, 6, N'Balanced (4-2-3-1)', 90, 0, 0, 87.9, 10.94, 7.11);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (73, 5, 2, N'Balanced (4-2-3-1)', 75, 1, 0, 90.5, 8.24, 7.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (74, 5, 14, N'Balanced (4-2-3-1)', 90, 0, 1, 91.1, 9.8, 7.31);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (75, 5, 13, N'Balanced (4-2-3-1)', 75, 0, 1, 81.7, 9.54, 7.5);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (76, 5, 1, N'Balanced (4-2-3-1)', 90, 0, 0, 82.0, 10.43, 6.48);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (77, 5, 12, N'Balanced (4-2-3-1)', 90, 0, 0, 84.8, 10.28, 6.51);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (78, 5, 8, N'Balanced (4-2-3-1)', 90, 0, 0, 87.8, 9.55, 6.93);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (79, 5, 5, N'Balanced (4-2-3-1)', 75, 0, 0, 90.6, 7.97, 6.71);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (80, 5, 9, N'Balanced (4-2-3-1)', 90, 0, 0, 84.8, 11.49, 7.07);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (81, 6, 20, N'Offensive (4-3-3)', 30, 1, 0, 80.6, 3.33, 7.42);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (82, 6, 8, N'Offensive (4-3-3)', 90, 0, 0, 87.5, 10.58, 6.11);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (83, 6, 6, N'Offensive (4-3-3)', 90, 0, 0, 87.7, 9.81, 6.63);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (84, 6, 7, N'Offensive (4-3-3)', 90, 0, 0, 83.6, 11.49, 6.99);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (85, 6, 9, N'Offensive (4-3-3)', 90, 0, 0, 82.0, 11.06, 6.31);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (86, 6, 3, N'Offensive (4-3-3)', 60, 0, 0, 87.3, 7.47, 6.63);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (87, 6, 15, N'Offensive (4-3-3)', 60, 0, 1, 86.9, 7.88, 7.32);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (88, 6, 17, N'Offensive (4-3-3)', 90, 0, 0, 84.4, 10.65, 7.26);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (89, 6, 5, N'Offensive (4-3-3)', 30, 0, 0, 78.6, 3.59, 6.62);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (90, 6, 13, N'Offensive (4-3-3)', 90, 0, 1, 86.6, 10.8, 7.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (91, 6, 18, N'Offensive (4-3-3)', 90, 0, 0, 91.8, 12.05, 7.31);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (92, 6, 12, N'Offensive (4-3-3)', 90, 1, 2, 91.9, 10.6, 7.85);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (93, 6, 2, N'Offensive (4-3-3)', 90, 0, 0, 78.3, 9.78, 7.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (94, 6, 21, N'Offensive (4-3-3)', 90, 1, 1, 93.8, 11.13, 8.11);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (95, 6, 1, N'Offensive (4-3-3)', 75, 0, 0, 84.5, 8.65, 6.39);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (96, 6, 19, N'Offensive (4-3-3)', 90, 0, 0, 78.4, 9.99, 6.88);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (97, 7, 2, N'Balanced (4-2-3-1)', 75, 0, 0, 88.0, 8.67, 7.05);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (98, 7, 6, N'Balanced (4-2-3-1)', 90, 0, 0, 88.0, 10.61, 6.77);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (99, 7, 3, N'Balanced (4-2-3-1)', 90, 0, 0, 93.6, 11.61, 6.73);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (100, 7, 22, N'Balanced (4-2-3-1)', 30, 0, 2, 78.4, 3.41, 7.56);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (101, 7, 20, N'Balanced (4-2-3-1)', 60, 0, 0, 88.3, 7.09, 6.11);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (102, 7, 13, N'Balanced (4-2-3-1)', 60, 0, 0, 78.3, 7.98, 6.5);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (103, 7, 12, N'Balanced (4-2-3-1)', 75, 0, 0, 84.5, 9.04, 6.62);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (104, 7, 1, N'Balanced (4-2-3-1)', 60, 0, 0, 92.4, 7.91, 6.9);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (105, 7, 21, N'Balanced (4-2-3-1)', 75, 0, 0, 87.2, 9.8, 6.7);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (106, 7, 7, N'Balanced (4-2-3-1)', 30, 0, 0, 80.7, 3.83, 6.62);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (107, 7, 19, N'Balanced (4-2-3-1)', 75, 1, 1, 92.6, 9.54, 7.91);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (108, 7, 17, N'Balanced (4-2-3-1)', 30, 0, 0, 93.0, 3.83, 6.67);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (109, 7, 14, N'Balanced (4-2-3-1)', 75, 0, 0, 91.5, 9.82, 7.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (110, 7, 11, N'Balanced (4-2-3-1)', 90, 0, 1, 79.2, 11.47, 7.76);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (111, 7, 18, N'Balanced (4-2-3-1)', 90, 0, 0, 79.2, 9.71, 6.94);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (112, 7, 10, N'Balanced (4-2-3-1)', 90, 0, 0, 83.8, 9.75, 7.46);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (113, 8, 7, N'Offensive (4-3-3)', 60, 0, 0, 86.3, 6.49, 7.5);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (114, 8, 8, N'Offensive (4-3-3)', 90, 0, 0, 88.5, 11.37, 6.91);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (115, 8, 5, N'Offensive (4-3-3)', 90, 0, 0, 89.1, 9.64, 6.73);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (116, 8, 12, N'Offensive (4-3-3)', 90, 0, 1, 85.6, 10.34, 6.42);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (117, 8, 14, N'Offensive (4-3-3)', 90, 0, 0, 84.7, 11.65, 6.81);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (118, 8, 13, N'Offensive (4-3-3)', 75, 0, 0, 91.3, 8.0, 6.98);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (119, 8, 15, N'Offensive (4-3-3)', 90, 0, 0, 92.2, 10.93, 6.82);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (120, 8, 11, N'Offensive (4-3-3)', 75, 0, 1, 88.6, 9.58, 7.78);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (121, 8, 3, N'Offensive (4-3-3)', 60, 0, 0, 78.4, 7.9, 6.64);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (122, 8, 19, N'Offensive (4-3-3)', 60, 0, 3, 90.3, 7.06, 7.98);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (123, 8, 16, N'Offensive (4-3-3)', 90, 0, 0, 84.4, 9.75, 6.88);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (124, 8, 2, N'Offensive (4-3-3)', 75, 0, 0, 79.8, 8.71, 6.51);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (125, 8, 20, N'Offensive (4-3-3)', 75, 1, 0, 92.6, 8.02, 6.69);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (126, 8, 1, N'Offensive (4-3-3)', 90, 0, 0, 93.2, 11.62, 6.39);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (127, 8, 17, N'Offensive (4-3-3)', 30, 2, 2, 79.0, 3.53, 9.3);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (128, 8, 22, N'Offensive (4-3-3)', 30, 0, 0, 81.7, 3.33, 6.44);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (129, 9, 5, N'Balanced (4-2-3-1)', 90, 0, 0, 90.8, 11.2, 6.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (130, 9, 10, N'Balanced (4-2-3-1)', 90, 2, 0, 90.1, 11.38, 7.89);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (131, 9, 6, N'Balanced (4-2-3-1)', 90, 0, 0, 86.6, 11.1, 6.8);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (132, 9, 4, N'Balanced (4-2-3-1)', 90, 0, 0, 82.4, 10.79, 6.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (133, 9, 8, N'Balanced (4-2-3-1)', 90, 0, 0, 88.5, 10.99, 6.15);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (134, 9, 19, N'Balanced (4-2-3-1)', 75, 0, 0, 89.6, 9.03, 6.38);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (135, 9, 17, N'Balanced (4-2-3-1)', 75, 0, 2, 92.1, 9.08, 8.17);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (136, 9, 7, N'Balanced (4-2-3-1)', 90, 0, 0, 87.1, 10.22, 7.42);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (137, 9, 3, N'Balanced (4-2-3-1)', 90, 0, 0, 80.5, 9.93, 6.95);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (138, 9, 14, N'Balanced (4-2-3-1)', 60, 0, 0, 87.9, 7.69, 6.22);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (139, 9, 16, N'Balanced (4-2-3-1)', 90, 1, 1, 91.1, 10.12, 8.45);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (140, 9, 11, N'Balanced (4-2-3-1)', 90, 0, 1, 78.1, 10.28, 7.88);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (141, 9, 20, N'Balanced (4-2-3-1)', 90, 0, 0, 84.0, 9.52, 6.8);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (142, 9, 12, N'Balanced (4-2-3-1)', 30, 0, 0, 84.9, 3.92, 6.29);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (143, 9, 15, N'Balanced (4-2-3-1)', 30, 0, 1, 90.3, 4.02, 6.95);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (144, 9, 13, N'Balanced (4-2-3-1)', 75, 0, 0, 83.5, 9.31, 6.43);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (145, 10, 15, N'Defensive (5-3-2)', 90, 1, 0, 88.4, 11.1, 7.36);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (146, 10, 6, N'Defensive (5-3-2)', 60, 0, 0, 85.8, 7.72, 6.9);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (147, 10, 3, N'Defensive (5-3-2)', 90, 0, 0, 93.1, 9.78, 7.47);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (148, 10, 12, N'Defensive (5-3-2)', 60, 0, 0, 79.3, 7.56, 6.55);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (149, 10, 8, N'Defensive (5-3-2)', 90, 0, 1, 89.7, 11.96, 7.32);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (150, 10, 20, N'Defensive (5-3-2)', 75, 0, 0, 93.7, 8.84, 6.87);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (151, 10, 4, N'Defensive (5-3-2)', 90, 0, 0, 88.4, 10.5, 6.84);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (152, 10, 21, N'Defensive (5-3-2)', 90, 1, 1, 90.3, 11.78, 8.06);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (153, 10, 7, N'Defensive (5-3-2)', 90, 0, 0, 92.6, 12.11, 6.73);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (154, 10, 13, N'Defensive (5-3-2)', 90, 0, 0, 87.7, 10.17, 6.94);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (155, 10, 19, N'Defensive (5-3-2)', 90, 0, 0, 83.2, 11.09, 6.73);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (156, 10, 22, N'Defensive (5-3-2)', 60, 0, 0, 88.9, 7.05, 7.19);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (157, 10, 9, N'Defensive (5-3-2)', 30, 0, 0, 91.8, 3.87, 6.18);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (158, 10, 11, N'Defensive (5-3-2)', 30, 0, 0, 79.6, 3.68, 6.88);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (159, 10, 2, N'Defensive (5-3-2)', 30, 0, 0, 87.0, 3.18, 6.55);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (160, 10, 14, N'Defensive (5-3-2)', 90, 0, 1, 91.2, 10.47, 6.78);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (161, 11, 4, N'Offensive (4-3-3)', 30, 0, 0, 90.8, 3.35, 6.15);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (162, 11, 6, N'Offensive (4-3-3)', 90, 0, 0, 92.3, 11.11, 6.84);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (163, 11, 11, N'Offensive (4-3-3)', 90, 0, 1, 90.8, 10.42, 8.07);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (164, 11, 7, N'Offensive (4-3-3)', 90, 0, 0, 91.1, 10.72, 7.18);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (165, 11, 22, N'Offensive (4-3-3)', 90, 0, 0, 89.6, 11.1, 6.87);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (166, 11, 15, N'Offensive (4-3-3)', 90, 1, 1, 80.9, 11.63, 8.04);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (167, 11, 21, N'Offensive (4-3-3)', 90, 0, 0, 88.5, 10.4, 6.84);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (168, 11, 10, N'Offensive (4-3-3)', 90, 0, 0, 88.9, 9.69, 6.57);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (169, 11, 16, N'Offensive (4-3-3)', 90, 1, 1, 91.5, 11.2, 8.28);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (170, 11, 5, N'Offensive (4-3-3)', 30, 1, 0, 87.3, 3.56, 7.39);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (171, 11, 12, N'Offensive (4-3-3)', 75, 1, 0, 82.4, 9.25, 7.41);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (172, 11, 1, N'Offensive (4-3-3)', 75, 0, 0, 91.4, 8.45, 7.08);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (173, 11, 19, N'Offensive (4-3-3)', 75, 1, 0, 93.5, 8.32, 7.75);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (174, 11, 20, N'Offensive (4-3-3)', 60, 0, 0, 84.5, 7.4, 6.56);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (175, 11, 9, N'Offensive (4-3-3)', 75, 0, 0, 84.3, 10.1, 6.4);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (176, 11, 3, N'Offensive (4-3-3)', 60, 0, 0, 87.6, 7.05, 6.86);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (177, 12, 8, N'Balanced (4-2-3-1)', 90, 0, 0, 83.3, 10.71, 6.73);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (178, 12, 11, N'Balanced (4-2-3-1)', 90, 0, 0, 87.9, 11.41, 7.03);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (179, 12, 22, N'Balanced (4-2-3-1)', 75, 0, 0, 83.7, 9.12, 7.0);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (180, 12, 16, N'Balanced (4-2-3-1)', 75, 0, 1, 86.6, 7.99, 7.93);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (181, 12, 15, N'Balanced (4-2-3-1)', 90, 0, 1, 80.0, 10.72, 7.71);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (182, 12, 9, N'Balanced (4-2-3-1)', 60, 0, 0, 89.0, 7.05, 6.62);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (183, 12, 14, N'Balanced (4-2-3-1)', 90, 0, 1, 91.9, 10.73, 6.98);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (184, 12, 17, N'Balanced (4-2-3-1)', 90, 0, 0, 80.0, 9.86, 6.6);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (185, 12, 19, N'Balanced (4-2-3-1)', 90, 0, 0, 93.5, 9.75, 6.97);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (186, 12, 10, N'Balanced (4-2-3-1)', 30, 1, 0, 91.4, 4.02, 7.82);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (187, 12, 6, N'Balanced (4-2-3-1)', 90, 0, 0, 91.8, 11.58, 6.33);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (188, 12, 5, N'Balanced (4-2-3-1)', 90, 0, 0, 81.5, 11.28, 6.45);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (189, 12, 2, N'Balanced (4-2-3-1)', 60, 0, 0, 80.5, 7.42, 6.54);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (190, 12, 21, N'Balanced (4-2-3-1)', 90, 0, 1, 87.1, 11.49, 7.58);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (191, 12, 1, N'Balanced (4-2-3-1)', 60, 0, 1, 92.4, 7.91, 7.02);
INSERT INTO PlayerMatchStats (StatID, MatchID, PlayerID, TacticalPlanUsed, MinutesPlayed, Goals, Assists, PassAccuracyPct, DistanceCoveredKm, PerformanceRating) VALUES (192, 12, 13, N'Balanced (4-2-3-1)', 60, 0, 0, 86.7, 6.34, 6.7);

-- Insert data into TacticalPayoffMatrix (9 rows)
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (1, N'A1: Offensive (4-3-3)', N'S1: High Press Opponent', 0.35, 42.0, N'High counter-attack vulnerability & severe fatigue risk for Limited players');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (2, N'A1: Offensive (4-3-3)', N'S2: Balanced Opponent', 0.4, 78.0, N'Strong attacking output with manageable defensive transitions');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (3, N'A1: Offensive (4-3-3)', N'S3: Low Block Opponent', 0.25, 92.0, N'Maximum goal-scoring advantage against deep defense');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (4, N'A2: Balanced (4-2-3-1)', N'S1: High Press Opponent', 0.35, 74.0, N'Solid midfield control and safe workload rotation');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (5, N'A2: Balanced (4-2-3-1)', N'S2: Balanced Opponent', 0.4, 82.0, N'Optimal tactical symmetry and high win probability');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (6, N'A2: Balanced (4-2-3-1)', N'S3: Low Block Opponent', 0.25, 76.0, N'Steady possession though slightly slower breakthrough');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (7, N'A3: Defensive (5-3-2)', N'S1: High Press Opponent', 0.35, 85.0, N'Absorbs pressure effectively and protects fatigued squad');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (8, N'A3: Defensive (5-3-2)', N'S2: Balanced Opponent', 0.4, 64.0, N'Lowers injury risk but sacrifices offensive initiative');
INSERT INTO TacticalPayoffMatrix (PayoffID, DecisionAlternative, StateOfNature, StateProbability, PayoffValue, AnalyticalRationale) VALUES (9, N'A3: Defensive (5-3-2)', N'S3: Low Block Opponent', 0.25, 50.0, N'Stalemate risk; too passive against a defensive opponent');

