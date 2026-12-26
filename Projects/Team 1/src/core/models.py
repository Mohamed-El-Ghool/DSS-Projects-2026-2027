"""Models mapped (managed=False) to the existing FTIDSS_DB tables created by Database/FTIDSS_Full_Database_With_Data.sql."""
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator
from django.db import models


class Player(models.Model):
    player_id = models.IntegerField(primary_key=True, db_column="PlayerID")
    full_name = models.CharField("Full name", max_length=100, db_column="FullName")
    position = models.CharField(max_length=10, db_column="Position",
                                choices=[("GK", "GK"), ("DEF", "DEF"), ("MID", "MID"), ("FWD", "FWD")])
    age = models.IntegerField(db_column="Age")
    base_fitness = models.DecimalField("Base fitness", max_digits=5, decimal_places=2, db_column="BaseFitness")
    base_performance = models.DecimalField("Base performance", max_digits=5, decimal_places=2, db_column="BasePerformance")
    tactical_fit = models.DecimalField("Tactical fit", max_digits=5, decimal_places=2, db_column="TacticalFit")

    class Meta:
        managed = False
        db_table = "Players"
        ordering = ["player_id"]

    def __str__(self):
        return self.full_name


class Match(models.Model):
    match_id = models.IntegerField(primary_key=True, db_column="MatchID")
    opponent_name = models.CharField("Opponent", max_length=100, db_column="OpponentName")
    match_date = models.DateField("Date", db_column="MatchDate")
    month_name = models.CharField(max_length=20, db_column="MonthName", blank=True)
    tournament_stage = models.CharField("Stage", max_length=30, db_column="TournamentStage", blank=True)
    opponent_style = models.CharField("Opponent style", max_length=30, db_column="OpponentStyle", blank=True,
                                      choices=[(s, s) for s in ["High Press", "Balanced", "Low Block", "Unknown"]])
    venue = models.CharField(max_length=20, db_column="Venue", choices=[("Home", "Home"), ("Away", "Away")])
    result = models.CharField(max_length=20, db_column="Result",
                              choices=[(s, s) for s in ["Scheduled", "Won", "Draw", "Lost"]])
    goals_for = models.IntegerField(db_column="GoalsFor", default=0)
    goals_against = models.IntegerField(db_column="GoalsAgainst", default=0)

    class Meta:
        managed = False
        db_table = "Matches"
        ordering = ["match_date"]

    def __str__(self):
        return f"#{self.match_id} {self.match_date} vs {self.opponent_name}"


class DailyWellness(models.Model):
    wellness_id = models.IntegerField(primary_key=True, db_column="WellnessID")
    player = models.ForeignKey(Player, models.DO_NOTHING, db_column="PlayerID", related_name="wellness")
    entry_date = models.DateField(db_column="EntryDate")
    sleep_hours = models.IntegerField(db_column="SleepHours")
    fatigue_level = models.IntegerField(db_column="FatigueLevel")
    muscle_soreness = models.IntegerField(db_column="MuscleSoreness")
    has_pain = models.BooleanField(db_column="HasPain", default=False)
    readiness_score = models.DecimalField(max_digits=5, decimal_places=2, db_column="ReadinessScore")

    class Meta:
        managed = False
        db_table = "DailyWellness"


class MedicalRecord(models.Model):
    record_id = models.IntegerField(primary_key=True, db_column="RecordID")
    player = models.ForeignKey(Player, models.DO_NOTHING, db_column="PlayerID", related_name="medical")
    report_date = models.DateField(db_column="ReportDate")
    availability_status = models.CharField(max_length=20, db_column="AvailabilityStatus")
    diagnosis = models.CharField(max_length=100, db_column="Diagnosis", blank=True, null=True)         # CONFIDENTIAL
    doctor_notes = models.CharField(max_length=255, db_column="DoctorNotes", blank=True, null=True)    # CONFIDENTIAL

    class Meta:
        managed = False
        db_table = "MedicalRecords"


class PlayerMatchStat(models.Model):
    stat_id = models.IntegerField(primary_key=True, db_column="StatID")
    match = models.ForeignKey(Match, models.DO_NOTHING, db_column="MatchID", related_name="stats")
    player = models.ForeignKey(Player, models.DO_NOTHING, db_column="PlayerID", related_name="stats")
    tactical_plan_used = models.CharField("Tactical plan", max_length=50, db_column="TacticalPlanUsed")
    minutes_played = models.IntegerField("Minutes", db_column="MinutesPlayed")
    goals = models.IntegerField(db_column="Goals", default=0)
    assists = models.IntegerField(db_column="Assists", default=0)
    pass_accuracy_pct = models.DecimalField("Pass accuracy %", max_digits=5, decimal_places=2, db_column="PassAccuracyPct")
    distance_covered_km = models.DecimalField("Distance (km)", max_digits=5, decimal_places=2, db_column="DistanceCoveredKm")
    performance_rating = models.DecimalField("Rating (0-10)", max_digits=4, decimal_places=2, db_column="PerformanceRating")

    class Meta:
        managed = False
        db_table = "PlayerMatchStats"


class TacticalPayoff(models.Model):
    payoff_id = models.IntegerField(primary_key=True, db_column="PayoffID")
    decision_alternative = models.CharField(max_length=50, db_column="DecisionAlternative")
    state_of_nature = models.CharField(max_length=50, db_column="StateOfNature")
    state_probability = models.DecimalField(max_digits=4, decimal_places=2, db_column="StateProbability")
    payoff_value = models.DecimalField(max_digits=6, decimal_places=2, db_column="PayoffValue")
    analytical_rationale = models.CharField(max_length=255, db_column="AnalyticalRationale", blank=True, null=True)

    class Meta:
        managed = False
        db_table = "TacticalPayoffMatrix"


class UserProfile(models.Model):
    """Managed table (created by `migrate`): links a Django user to a Players.PlayerID for Player-role accounts."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    display_name = models.CharField(max_length=100, blank=True)
    player_id = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.display_name or self.user.username


class OpponentProfile(models.Model):
    """Scouting profile of an opponent (managed table created by `migrate`). Ratings are 0-100 line strengths."""
    STYLES = [(x, x) for x in ["High Press", "Balanced", "Low Block", "Unknown"]]
    name = models.CharField(max_length=100, unique=True)
    style = models.CharField("Playing style", max_length=20, choices=STYLES, default="Unknown")
    formation = models.CharField(max_length=12, default="4-4-2", help_text="e.g. 4-4-2, 3-5-2, 4-2-3-1")
    attack = models.PositiveSmallIntegerField(default=72, validators=[MaxValueValidator(100)])
    midfield = models.PositiveSmallIntegerField(default=72, validators=[MaxValueValidator(100)])
    defense = models.PositiveSmallIntegerField(default=72, validators=[MaxValueValidator(100)])
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
