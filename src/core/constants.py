from decimal import Decimal

# Roles (Django groups)
PLAYER, MEDICAL, ANALYST, COACH = "Player", "MedicalStaff", "PerformanceAnalyst", "Coach"
ALL_ROLES = [PLAYER, MEDICAL, ANALYST, COACH]

# Player ranking: Final = Readiness*40% + Performance*35% + Tactical fit*25%
W_READINESS, W_PERFORMANCE, W_TACTICAL = Decimal("0.40"), Decimal("0.35"), Decimal("0.25")
READINESS_WINDOW_DAYS = 7
LOW_READINESS = Decimal(60)
HIGH_FATIGUE = 7
DEFAULT_PASSWORD = "Pass@123"

POSITIONS = ["GK", "DEF", "MID", "FWD"]
STYLES = ["High Press", "Balanced", "Low Block"]
STATUSES = ["Available", "Limited", "Unavailable"]
PLAYING_STYLES = ["Offensive", "Balanced", "Defensive"]
PLANS = ["Offensive (4-3-3)", "Balanced (4-2-3-1)", "Defensive (5-3-2)"]
# formation -> players needed per position (GK, DEF, MID, FWD)
FORMATIONS = {"4-3-3": [1, 4, 3, 3], "4-2-3-1": [1, 4, 5, 1], "5-3-2": [1, 5, 3, 2]}

# Lineup win-probability model (educational heuristic)
LINEUP_SLOPE = Decimal("0.008")    # probability per line-up strength point
PLAN_SLOPE = Decimal("0.004")      # probability per payoff point
LIMITED_FACTOR = Decimal("0.90")   # 'Limited' players count at 90% of their score
SMOOTHING_K = 3                    # pseudo-matches to smooth small samples


# ---------------------------------------------------------------- Lineup Lab (interactive win-probability model)
# Any formation "D-M-F" or "D-M-M-F" ... with 10 outfield players is allowed; these are the quick presets.
FORMATION_PRESETS = ["4-3-3", "4-2-3-1", "4-4-2", "3-5-2", "3-4-3", "5-3-2", "4-1-4-1", "5-4-1", "4-5-1"]
VENUES = ["Home", "Away", "Neutral"]

# Playing a player outside his natural position keeps only a share of his strength
FIT_GK = 0.35          # goalkeeper <-> outfield
FIT_ADJACENT = 0.88    # DEF<->MID, MID<->FWD
FIT_FAR = 0.72         # DEF<->FWD

# Team line ratings: more players on a line = stronger line (and fewer on the others)
SHAPE_STEP = 0.025
# How much each line matters for the chosen playing style: (attack, midfield, defense)
STYLE_WEIGHTS = {"Offensive": (0.45, 0.30, 0.25), "Balanced": (0.35, 0.35, 0.30), "Defensive": (0.25, 0.30, 0.45)}
MATCHUP_PTS = 0.6                                    # win-probability points per point of matchup index
VENUE_PTS = {"Home": 3.0, "Away": -3.0, "Neutral": 0.0}
# Placeholder opponent line ratings (attack, midfield, defense) used until the analyst scouts the opponent
OPPONENT_DEFAULTS = {"High Press": (75, 76, 68), "Balanced": (73, 73, 73), "Low Block": (66, 68, 78), "Unknown": (72, 72, 72)}
