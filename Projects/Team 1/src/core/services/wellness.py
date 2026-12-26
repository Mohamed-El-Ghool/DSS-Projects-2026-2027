from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Max

from core import constants as C
from core.models import DailyWellness, MedicalRecord, Player, PlayerMatchStat


def readiness(sleep, fatigue, soreness):
    """Linear formula that reproduces every seeded ReadinessScore exactly: clamp(45 + 10*sleep - 4*fatigue - 3*soreness, 0, 100)."""
    v = Decimal(45) + 10 * sleep - 4 * fatigue - 3 * soreness
    return max(Decimal(0), min(Decimal(100), v))


def submit(player_id, sleep, fatigue, soreness, pain):
    today = date.today()
    e = DailyWellness.objects.filter(player_id=player_id, entry_date=today).first()
    creating = e is None
    if creating:
        nid = (DailyWellness.objects.aggregate(m=Max("wellness_id"))["m"] or 0) + 1
        e = DailyWellness(wellness_id=nid, player_id=player_id, entry_date=today)
    e.sleep_hours, e.fatigue_level, e.muscle_soreness, e.has_pain = sleep, fatigue, soreness, pain
    e.readiness_score = readiness(sleep, fatigue, soreness)
    e.save(force_insert=creating)


def page(player_id):
    player = Player.objects.filter(player_id=player_id).first()
    hist = list(DailyWellness.objects.filter(player_id=player_id).order_by("-entry_date")[:14])
    stats = list(PlayerMatchStat.objects.filter(player_id=player_id))
    med = MedicalRecord.objects.filter(player_id=player_id).first()
    n = len(stats)
    return {
        "player": player,
        "today": next((h for h in hist if h.entry_date == date.today()), None),
        "history": sorted(hist, key=lambda h: h.entry_date),
        "history_desc": hist,
        "status": med.availability_status if med else "Available",      # status only - own diagnosis not shown
        "latest_readiness": hist[0].readiness_score if hist else None,
        "avg_readiness": round(sum(h.readiness_score for h in hist) / len(hist), 1) if hist else None,
        "appearances": n, "goals": sum(s.goals for s in stats), "assists": sum(s.assists for s in stats),
        "avg_rating": round(sum(s.performance_rating for s in stats) / n, 2) if n else 0,
    }


def snapshots():
    """7-day average readiness (window ends at the latest recorded date) + latest check-in per player."""
    rows = list(DailyWellness.objects.all())
    if not rows:
        return {}
    start = max(r.entry_date for r in rows) - timedelta(days=C.READINESS_WINDOW_DAYS - 1)
    by_player = {}
    for r in rows:
        by_player.setdefault(r.player_id, []).append(r)
    out = {}
    for pid, lst in by_player.items():
        win = [r for r in lst if r.entry_date >= start]
        last = max(lst, key=lambda r: r.entry_date)
        if not win:
            win = [last]
        out[pid] = {
            "avg7": round(sum(r.readiness_score for r in win) / len(win), 1),
            "latest_readiness": last.readiness_score, "latest_fatigue": last.fatigue_level,
            "latest_soreness": last.muscle_soreness, "latest_pain": bool(last.has_pain), "latest_date": last.entry_date,
        }
    return out
