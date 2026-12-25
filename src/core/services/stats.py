"""Season / squad / player statistics used by the dashboard, the Insights page and player profiles."""
from collections import defaultdict
from datetime import date, timedelta

from django.db.models import Avg, Count, Max, Sum

from core import constants as C
from core.models import DailyWellness, Match, MedicalRecord, Player, PlayerMatchStat
from core.services import wellness

LETTER = {"Won": "W", "Draw": "D", "Lost": "L"}
MONTH_ORDER = ["September", "October", "November", "December", "January", "February", "March", "April", "May", "June", "July", "August"]


def _f(v, nd=1):
    return round(float(v), nd) if v is not None else 0.0


def _played():
    return list(Match.objects.exclude(result="Scheduled").order_by("match_date", "match_id"))


def results_series():
    played = _played()
    rating = {r["match_id"]: r for r in PlayerMatchStat.objects.values("match_id").annotate(a=Avg("performance_rating"), d=Sum("distance_covered_km"), p=Avg("pass_accuracy_pct"))}
    out = []
    for m in played:
        r = rating.get(m.match_id, {})
        out.append({"id": m.match_id, "label": f"{m.match_date:%m-%d} {m.opponent_name}", "date": m.match_date.isoformat(), "opponent": m.opponent_name,
                    "venue": m.venue, "style": m.opponent_style, "stage": m.tournament_stage, "result": LETTER.get(m.result, "?"),
                    "gf": m.goals_for, "ga": m.goals_against, "rating": _f(r.get("a"), 2), "distance": _f(r.get("d")), "pass": _f(r.get("p"))})
    return out


def season():
    series = results_series()
    n = len(series)
    w, d, l = (sum(s["result"] == x for s in series) for x in "WDL")
    gf, ga = sum(s["gf"] for s in series), sum(s["ga"] for s in series)
    agg = PlayerMatchStat.objects.aggregate(r=Avg("performance_rating"), g=Sum("goals"), a=Sum("assists"), p=Avg("pass_accuracy_pct"), k=Avg("distance_covered_km"))
    snaps = wellness.snapshots()
    avg_ready = round(sum(s["avg7"] for s in snaps.values()) / len(snaps), 1) if snaps else 0
    return {"played": n, "won": w, "drawn": d, "lost": l, "points": 3 * w + d, "win_rate": round(100 * w / n, 1) if n else 0,
            "gf": gf, "ga": ga, "gd": gf - ga, "clean_sheets": sum(s["ga"] == 0 for s in series),
            "gf_avg": round(gf / n, 2) if n else 0, "ga_avg": round(ga / n, 2) if n else 0,
            "form": [s["result"] for s in series[-5:]], "avg_rating": _f(agg["r"], 2), "pass_acc": _f(agg["p"]), "avg_km": _f(agg["k"], 1),
            "avg_ready": float(avg_ready), "series": series, "sparks": {"gf": [s["gf"] for s in series], "rating": [s["rating"] for s in series]}}


def home_away():
    out = []
    for venue in ("Home", "Away"):
        ms = [m for m in _played() if m.venue == venue]
        out.append({"venue": venue, "played": len(ms), "won": sum(m.result == "Won" for m in ms), "drawn": sum(m.result == "Draw" for m in ms),
                    "lost": sum(m.result == "Lost" for m in ms), "gf": sum(m.goals_for for m in ms), "ga": sum(m.goals_against for m in ms)})
    return out


def by_opponent_style():
    out = []
    for st in C.STYLES:
        ms = [m for m in _played() if m.opponent_style == st]
        if ms:
            out.append({"style": st, "played": len(ms), "won": sum(m.result == "Won" for m in ms), "drawn": sum(m.result == "Draw" for m in ms),
                        "lost": sum(m.result == "Lost" for m in ms), "gf": sum(m.goals_for for m in ms), "ga": sum(m.goals_against for m in ms),
                        "win_rate": round(100 * sum(m.result == "Won" for m in ms) / len(ms), 1)})
    return out


def monthly():
    d = defaultdict(lambda: {"gf": 0, "ga": 0, "played": 0})
    for m in _played():
        d[m.month_name]["gf"] += m.goals_for
        d[m.month_name]["ga"] += m.goals_against
        d[m.month_name]["played"] += 1
    return [dict(month=k, **d[k]) for k in MONTH_ORDER if k in d]


def player_table():
    rows = PlayerMatchStat.objects.values("player_id", "player__full_name", "player__position", "player__age").annotate(
        apps=Count("stat_id"), minutes=Sum("minutes_played"), goals=Sum("goals"), assists=Sum("assists"),
        rating=Avg("performance_rating"), pass_acc=Avg("pass_accuracy_pct"), km=Avg("distance_covered_km"))
    status = {m.player_id: m.availability_status for m in MedicalRecord.objects.all()}
    out = []
    for r in rows:
        mins = r["minutes"] or 0
        out.append({"id": r["player_id"], "name": r["player__full_name"], "short": r["player__full_name"].split()[-1], "pos": r["player__position"],
                    "age": r["player__age"], "apps": r["apps"], "minutes": mins, "goals": r["goals"] or 0, "assists": r["assists"] or 0,
                    "rating": _f(r["rating"], 2), "pass": _f(r["pass_acc"]), "km": _f(r["km"]), "status": status.get(r["player_id"], "Available"),
                    "g90": round((r["goals"] or 0) * 90 / mins, 2) if mins else 0, "a90": round((r["assists"] or 0) * 90 / mins, 2) if mins else 0})
    return out


def leaderboards(limit=8):
    t = player_table()
    top = lambda key, rev=True: sorted(t, key=lambda r: (-r[key] if rev else r[key], r["name"]))[:limit]
    return {"scorers": [r for r in top("goals") if r["goals"] > 0], "assists": [r for r in top("assists") if r["assists"] > 0],
            "rated": [r for r in top("rating") if r["apps"] >= 5], "runners": top("km"), "passers": [r for r in top("pass") if r["apps"] >= 5]}


def position_profile():
    out = []
    for r in PlayerMatchStat.objects.values("player__position").annotate(n=Count("stat_id"), rating=Avg("performance_rating"), goals=Sum("goals"),
                                                                       assists=Sum("assists"), pass_acc=Avg("pass_accuracy_pct"), km=Avg("distance_covered_km")):
        out.append({"pos": r["player__position"], "apps": r["n"], "rating": _f(r["rating"], 2), "goals": r["goals"] or 0, "assists": r["assists"] or 0,
                    "pass": _f(r["pass_acc"]), "km": _f(r["km"])})
    return sorted(out, key=lambda r: C.POSITIONS.index(r["pos"]))


def wellness_trend():
    rows = DailyWellness.objects.values("entry_date").annotate(r=Avg("readiness_score"), f=Avg("fatigue_level"), s=Avg("sleep_hours"),
                                                              m=Avg("muscle_soreness"), n=Count("wellness_id")).order_by("entry_date")
    pain = {r["entry_date"]: r["n"] for r in DailyWellness.objects.filter(has_pain=True).values("entry_date").annotate(n=Count("wellness_id"))}
    return [{"date": r["entry_date"].strftime("%m-%d"), "readiness": _f(r["r"]), "fatigue": _f(r["f"], 2), "sleep": _f(r["s"], 2), "soreness": _f(r["m"], 2),
             "pain": pain.get(r["entry_date"], 0), "entries": r["n"]} for r in rows]


def distributions():
    snaps = wellness.snapshots()
    bins = [("<60", 0, 60), ("60-69", 60, 70), ("70-79", 70, 80), ("80-89", 80, 90), ("90+", 90, 101)]
    ready = [{"label": l, "n": sum(lo <= float(s["avg7"]) < hi for s in snaps.values())} for l, lo, hi in bins]
    ages = [("<=21", 0, 22), ("22-25", 22, 26), ("26-29", 26, 30), ("30+", 30, 99)]
    pl = list(Player.objects.all())
    age = [{"label": l, "n": sum(lo <= p.age < hi for p in pl)} for l, lo, hi in ages]
    status = {m.player_id: m.availability_status for m in MedicalRecord.objects.all()}
    by_pos = []
    for pos in C.POSITIONS:
        ps = [p for p in pl if p.position == pos]
        by_pos.append({"pos": pos, **{s: sum(status.get(p.player_id, "Available") == s for p in ps) for s in C.STATUSES}})
    return {"readiness": ready, "age": age, "availability_by_position": by_pos}


def readiness_vs_rating():
    snaps = wellness.snapshots()
    return [{"x": float(snaps[r["id"]]["avg7"]), "y": r["rating"], "name": r["name"], "pos": r["pos"]} for r in player_table() if r["id"] in snaps]


def squad_leaders(limit=5):
    lb = leaderboards(limit)
    return {k: lb[k] for k in ("scorers", "assists", "rated")}


def player_profile(pid):
    p = Player.objects.filter(player_id=pid).first()
    if not p:
        return None
    stats = list(PlayerMatchStat.objects.filter(player_id=pid).select_related("match").order_by("match__match_date"))
    well = list(DailyWellness.objects.filter(player_id=pid).order_by("entry_date"))
    table = {r["id"]: r for r in player_table()}
    me = table.get(pid)
    peers = [r for r in table.values() if r["pos"] == p.position]
    allp = list(table.values())
    mx = lambda k: max((r[k] for r in allp), default=1) or 1
    metrics = [("Rating", "rating"), ("Pass accuracy", "pass"), ("Distance", "km"), ("Goals/90", "g90"), ("Assists/90", "a90")]
    norm = lambda r, k: round(100 * r[k] / mx(k), 1)
    avg_peer = lambda k: sum(r[k] for r in peers) / len(peers) if peers else 0
    radar = {"labels": [m[0] for m in metrics], "player": [norm(me, k) for _, k in metrics] if me else [],
             "peers": [round(100 * avg_peer(k) / mx(k), 1) for _, k in metrics]}
    team_series = {s["id"]: s["rating"] for s in results_series()}
    matches = [{"date": s.match.match_date.strftime("%m-%d"), "opponent": s.match.opponent_name, "result": LETTER.get(s.match.result, "?"),
                "plan": s.tactical_plan_used, "minutes": s.minutes_played, "goals": s.goals, "assists": s.assists, "rating": float(s.performance_rating),
                "pass": float(s.pass_accuracy_pct), "km": float(s.distance_covered_km), "team_rating": team_series.get(s.match_id)} for s in stats]
    snap = wellness.snapshots().get(pid)
    med = MedicalRecord.objects.filter(player_id=pid).first()
    return {"player": p, "me": me, "radar": radar, "matches": matches, "status": med.availability_status if med else "Available", "snap": snap,
            "rank_pos": sorted(peers, key=lambda r: -r["rating"]).index(me) + 1 if me else None, "peers": len(peers),
            "well": [{"date": w.entry_date.strftime("%m-%d"), "readiness": float(w.readiness_score), "fatigue": w.fatigue_level, "soreness": w.muscle_soreness,
                      "sleep": w.sleep_hours, "pain": bool(w.has_pain)} for w in well]}
