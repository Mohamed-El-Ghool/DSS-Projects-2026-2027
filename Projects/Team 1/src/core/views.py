import json
from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Max
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core import constants as C
from core.forms import MatchForm, OpponentForm, PlayerForm, StatForm
from core.management.commands.seed_users import ensure_user, player_username
from core.models import (DailyWellness, Match, MedicalRecord, OpponentProfile, Player, PlayerMatchStat, UserProfile)
from core.permissions import COACH_OR_ANALYST, STAFF, role_required, user_roles
from core.services import dashboard, decision, lineup as lineup_svc, medical, olap, opponents, stats, wellness


def _table(res):
    res["table"] = [[r[c] for c in res["columns"]] for r in res["rows"]]
    return res


def _next_id(model, field):
    return (model.objects.aggregate(m=Max(field))["m"] or 0) + 1


# ---------------------------------------------------------------- home
def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    r = user_roles(request.user)
    if C.COACH in r:
        return redirect("coach_dashboard")
    if C.MEDICAL in r:
        return redirect("medical_list")
    if C.ANALYST in r:
        return redirect("olap")
    return redirect("wellness")


# ---------------------------------------------------------------- coach
@role_required(C.COACH)
def coach_dashboard(request):
    d, season = dashboard.coach(), stats.season()
    hero, per_match = None, []
    for m in d["upcoming"]:
        sim = lineup_svc.simulate({"match_id": m.match_id, "action": "auto_setup", "light": True})
        row = {"match": m, "days": (m.match_date - date.today()).days, "win": sim["mine"]["win"], "formation": sim["formation"],
               "style": sim["playing_style"], "opp": sim["opponent"], "auto": sim["auto"], "dash": round(sim["mine"]["win"] / 100 * 439.8, 1)}
        per_match.append(row)
    if per_match:
        hero = per_match[0]
    charts = {"series": season["series"], "sparks": season["sparks"], "wellness": stats.wellness_trend(), "positions": stats.position_profile(),
              "ready_bins": stats.distributions()["readiness"],
              "avail": {"available": d["available"], "limited": d["limited"], "unavailable": d["unavailable"]}}
    return render(request, "coach/dashboard.html", {"d": d, "s": season, "hero": hero, "per_match": per_match, "charts": charts, "leaders": stats.squad_leaders(5)})


@role_required(C.COACH)
def squad(request):
    return render(request, "coach/squad.html", {"s": dashboard.squad(request.GET.get("formation")), "upcoming": Match.objects.filter(result="Scheduled").order_by("match_date")[:6]})


# ---------------------------------------------------------------- players CRUD
@role_required(*STAFF)
def players_list(request):
    status = {m.player_id: m.availability_status for m in MedicalRecord.objects.all()}
    players = list(Player.objects.all())
    for p in players:
        p.status = status.get(p.player_id, "Available")
    can_edit = bool(user_roles(request.user) & set(COACH_OR_ANALYST))
    return render(request, "players/list.html", {"players": players, "can_edit": can_edit})


@role_required(*COACH_OR_ANALYST)
def player_create(request):
    form = PlayerForm(request.POST or None, initial={"age": 24, "base_fitness": 80, "base_performance": 70, "tactical_fit": 70})
    if request.method == "POST" and form.is_valid():
        p = form.save(commit=False)
        p.player_id = _next_id(Player, "player_id")
        p.save(force_insert=True)
        MedicalRecord(record_id=_next_id(MedicalRecord, "record_id"), player_id=p.player_id, report_date=date.today(),
                      availability_status="Available", diagnosis="None", doctor_notes="Initial record").save(force_insert=True)
        ensure_user(player_username(p.player_id), p.full_name, C.PLAYER, p.player_id)
        messages.success(request, f"Player added. Login: {player_username(p.player_id)} / {C.DEFAULT_PASSWORD}")
        return redirect("players")
    return render(request, "players/form.html", {"form": form, "title": "Add player"})


@role_required(*COACH_OR_ANALYST)
def player_edit(request, pk):
    p = get_object_or_404(Player, pk=pk)
    form = PlayerForm(request.POST or None, instance=p)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Player updated.")
        return redirect("players")
    return render(request, "players/form.html", {"form": form, "title": "Edit player"})


@role_required(*COACH_OR_ANALYST)
@require_POST
def player_delete(request, pk):
    p = get_object_or_404(Player, pk=pk)
    PlayerMatchStat.objects.filter(player_id=pk).delete()
    DailyWellness.objects.filter(player_id=pk).delete()
    MedicalRecord.objects.filter(player_id=pk).delete()
    p.delete()
    User.objects.filter(username=player_username(pk)).delete()
    messages.success(request, "Player and related records deleted.")
    return redirect("players")


# ---------------------------------------------------------------- player wellness
def _my_player_id(request):
    prof = UserProfile.objects.filter(user=request.user).first()
    return prof.player_id if prof else None


@role_required(C.PLAYER)
def wellness_page(request):
    pid = _my_player_id(request)
    if pid is None:
        return render(request, "no_player.html")
    return render(request, "wellness/index.html", {"w": wellness.page(pid), "today": date.today()})


@role_required(C.PLAYER)
@require_POST
def wellness_submit(request):
    pid = _my_player_id(request)
    if pid is None:
        return HttpResponseBadRequest("No player profile")
    try:
        sleep, fat, sore = (int(request.POST[k]) for k in ("sleep_hours", "fatigue_level", "muscle_soreness"))
    except (KeyError, ValueError):
        messages.error(request, "Please enter valid numbers.")
        return redirect("wellness")
    if not (0 <= sleep <= 14 and 1 <= fat <= 10 and 1 <= sore <= 10):
        messages.error(request, "Please enter valid values (sleep 0-14, fatigue/soreness 1-10).")
        return redirect("wellness")
    wellness.submit(pid, sleep, fat, sore, request.POST.get("has_pain") == "true")
    messages.success(request, "Wellness form saved. Thank you!")
    return redirect("wellness")


# ---------------------------------------------------------------- medical
@role_required(C.MEDICAL)
def medical_list(request):
    return render(request, "medical/list.html", {"rows": medical.overview()})


@role_required(C.MEDICAL)
def medical_edit(request, pk):
    rec = medical.get(pk)
    if rec is None:
        raise Http404
    if request.method == "POST":
        status = request.POST.get("status")
        if status not in C.STATUSES:
            return HttpResponseBadRequest("Invalid status")
        medical.update(pk, status, request.POST.get("diagnosis", "")[:100], request.POST.get("notes", "")[:255])
        messages.success(request, "Medical report saved.")
        return redirect("medical_list")
    return render(request, "medical/edit.html", {"rec": rec, "statuses": C.STATUSES})


# ---------------------------------------------------------------- matches
@role_required(*COACH_OR_ANALYST)
def matches_list(request):
    return render(request, "matches/list.html", {"matches": Match.objects.all(),
                                                 "is_analyst": C.ANALYST in user_roles(request.user)})


def _save_match(form, obj_id=None):
    m = form.save(commit=False)
    m.month_name = m.match_date.strftime("%B")
    if obj_id is None:
        m.match_id = _next_id(Match, "match_id")
        m.save(force_insert=True)
    else:
        m.match_id = obj_id
        m.save()
    opponents.ensure_profiles()


@role_required(C.ANALYST)
def match_create(request):
    form = MatchForm(request.POST or None, initial={"match_date": date.today(), "result": "Scheduled", "venue": "Home",
                                                    "opponent_style": "Unknown", "tournament_stage": "Final"})
    if request.method == "POST" and form.is_valid():
        _save_match(form)
        return redirect("matches")
    return render(request, "matches/form.html", {"form": form, "title": "Add match"})


@role_required(C.ANALYST)
def match_edit(request, pk):
    m = get_object_or_404(Match, pk=pk)
    form = MatchForm(request.POST or None, instance=m)
    if request.method == "POST" and form.is_valid():
        _save_match(form, pk)
        return redirect("matches")
    return render(request, "matches/form.html", {"form": form, "title": "Edit match"})


# ---------------------------------------------------------------- performance stats
@role_required(C.ANALYST)
def stats_page(request):
    recent = PlayerMatchStat.objects.select_related("player", "match").order_by("-stat_id")[:30]
    form = StatForm(initial={"minutes_played": 90, "performance_rating": "6.5", "pass_accuracy_pct": 80, "distance_covered_km": 9})
    return render(request, "stats/index.html", {"form": form, "recent": recent})


@role_required(C.ANALYST)
@require_POST
def stats_create(request):
    form = StatForm(request.POST)
    if form.is_valid():
        s = form.save(commit=False)
        s.stat_id = _next_id(PlayerMatchStat, "stat_id")
        s.save(force_insert=True)
        messages.success(request, "Statistics saved.")
    else:
        messages.error(request, "Please complete the form with valid values.")
    return redirect("stats")


# ---------------------------------------------------------------- analytics (OLAP + SQL)
@role_required(*COACH_OR_ANALYST)
def olap_page(request):
    return render(request, "analytics/olap.html", {"styles": C.STYLES})


@role_required(*COACH_OR_ANALYST)
def cube_data(request):
    return JsonResponse(olap.cube_cells()["rows"], safe=False)


@role_required(*COACH_OR_ANALYST)
def olap_op(request):
    op, g = request.GET.get("op"), request.GET
    style = g.get("style", "High Press")
    if style not in C.STYLES:
        style = "High Press"
    if op == "slice":
        res = olap.slice_(style)
    elif op == "dice":
        res = olap.dice()
    elif op == "rollup":
        res = olap.rollup()
    elif op == "drill1":
        res = olap.drill_positions()
    elif op == "drill2" and g.get("position") in C.POSITIONS:
        res = olap.drill_players(g["position"])
    elif op == "drill3" and g.get("playerId", "").isdigit():
        res = olap.drill_matches(int(g["playerId"]))
    else:
        return HttpResponseBadRequest("Bad operation")
    return JsonResponse(res)


@role_required(*COACH_OR_ANALYST)
def sql_explorer(request):
    try:
        pid = int(request.GET.get("id", 1))
    except ValueError:
        pid = 1
    res = _table(olap.preset(pid))
    pid = pid if 1 <= pid <= 7 else 7
    purpose = next(p for i, _, p in olap.PRESETS if i == pid)
    return render(request, "analytics/sql.html", {"res": res, "presets": olap.PRESETS, "selected": pid, "purpose": purpose})


# ---------------------------------------------------------------- decision analysis
@role_required(*COACH_OR_ANALYST)
def payoff(request):
    d = decision.analyse()
    d["evidence"], d["frequency"] = _table(d["evidence"]), _table(d["frequency"])
    d["is_analyst"] = C.ANALYST in user_roles(request.user)
    return render(request, "dss/payoff.html", {"d": d})


@role_required(C.ANALYST)
def payoff_edit(request):
    if request.method == "POST":
        posted, i = [], 0
        try:
            while f"payoff_id_{i}" in request.POST:
                posted.append({"payoff_id": int(request.POST[f"payoff_id_{i}"]),
                               "state_of_nature": request.POST[f"state_{i}"],
                               "state_probability": Decimal(request.POST[f"prob_{i}"]),
                               "payoff_value": Decimal(request.POST[f"value_{i}"])})
                i += 1
        except (InvalidOperation, ValueError):
            messages.error(request, "Please enter valid numbers.")
            return redirect("payoff_edit")
        err = decision.save_payoffs(posted)
        if err:
            messages.error(request, err)
            return redirect("payoff_edit")
        messages.success(request, "Payoff matrix updated.")
        return redirect("payoff")
    return render(request, "dss/payoff_edit.html", {"entries": list(decision.analyse()["entries"])})


# ---------------------------------------------------------------- lineup lab (interactive)
@role_required(C.COACH)
def lineup(request):
    mid = request.GET.get("match_id", "")
    return render(request, "lineup/index.html", {"config": lineup_svc.page_config(int(mid) if mid.isdigit() else None)})


@role_required(C.COACH)
@require_POST
def lineup_api(request):
    try:
        state = json.loads(request.body or b"{}")
    except ValueError:
        return HttpResponseBadRequest("Bad JSON")
    if not isinstance(state, dict):
        return HttpResponseBadRequest("Bad request")
    action = state.get("action", "evaluate")
    if action == "save_opponent":
        err = opponents.save_profile(state.get("opponent") or {})
        return JsonResponse({"ok": err is None, "error": err})
    if action not in ("evaluate", "optimize", "best_setups", "auto_setup"):
        return HttpResponseBadRequest("Bad action")
    return JsonResponse(lineup_svc.simulate(state))


# ---------------------------------------------------------------- opponents
@role_required(*COACH_OR_ANALYST)
def opponents_list(request):
    opponents.ensure_profiles()
    nxt = {}
    for m in Match.objects.filter(result="Scheduled").order_by("match_date"):
        nxt.setdefault(m.opponent_name.lower(), m)
    rows = [{"p": p, "next": nxt.get(p.name.lower())} for p in OpponentProfile.objects.all()]
    rows.sort(key=lambda r: (r["next"] is None, r["next"].match_date if r["next"] else date.max, r["p"].name))
    return render(request, "opponents/list.html", {"rows": rows})


@role_required(*COACH_OR_ANALYST)
def opponent_create(request):
    form = OpponentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Opponent profile added.")
        return redirect("opponents")
    return render(request, "opponents/form.html", {"form": form, "title": "Add opponent"})


@role_required(*COACH_OR_ANALYST)
def opponent_edit(request, pk):
    obj = get_object_or_404(OpponentProfile, pk=pk)
    form = OpponentForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Opponent profile updated.")
        return redirect("opponents")
    return render(request, "opponents/form.html", {"form": form, "title": f"Edit opponent - {obj.name}"})


# ---------------------------------------------------------------- insights and player profiles
@role_required(*COACH_OR_ANALYST)
def insights(request):
    season, table = stats.season(), stats.player_table()
    charts = {"series": season["series"], "home_away": stats.home_away(), "styles": stats.by_opponent_style(), "monthly": stats.monthly(),
              "leaders": stats.leaderboards(8), "positions": stats.position_profile(), "scatter": stats.readiness_vs_rating(),
              "wellness": stats.wellness_trend(), "dist": stats.distributions()}
    return render(request, "analytics/insights.html", {"s": season, "players": sorted(table, key=lambda r: -r["rating"]), "charts": charts})


@role_required(*STAFF)
def player_profile(request, pk):
    prof = stats.player_profile(pk)
    if prof is None:
        raise Http404
    charts = {"matches": prof["matches"], "radar": prof["radar"], "well": prof["well"]}
    med = medical.get(pk) if C.MEDICAL in user_roles(request.user) else None
    return render(request, "players/profile.html", {"p": prof, "charts": charts, "med": med})
