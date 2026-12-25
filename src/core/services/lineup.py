"""Lineup Lab engine: win-probability model for ANY formation, line-up, playing style, venue and opponent profile.

Win% = smoothed historical win rate vs the opponent style                                   (history)
     + 0.6 pt x matchup index  [our attack vs their defence, midfield duel, our defence vs their attack,
                                 weighted by the chosen playing style]                       (team vs opponent lines)
     + 0.4 pt x (plan payoff - average payoff)   [TacticalPayoffMatrix: our style vs their style]
     + venue (home +3 / away -3)
clamped to 5-95%. Educational heuristic - not a validated prediction model."""
import re

from core import constants as C
from core.models import Match, TacticalPayoff
from core.services import dashboard, decision, opponents

_IDX = {"DEF": 1, "MID": 2, "FWD": 3}


# ---------------------------------------------------------------- formations / pitch geometry
def parse_formation(s):
    """'4-2-3-1' -> [('GK',1),('DEF',4),('MID',2),('MID',3),('FWD',1)]; None if invalid (10 outfield players required)."""
    if not isinstance(s, str) or not re.fullmatch(r"\d(?:-\d){2,4}", s):
        return None
    n = [int(x) for x in s.split("-")]
    if sum(n) != 10 or min(n) < 1 or not 2 <= n[0] <= 6 or n[-1] > 5:
        return None
    return [("GK", 1), ("DEF", n[0])] + [("MID", k) for k in n[1:-1]] + [("FWD", n[-1])]


def formation_counts(s):
    lines = parse_formation(s)
    if not lines:
        return None
    return (sum(n for p, n in lines if p == "DEF"), sum(n for p, n in lines if p == "MID"), sum(n for p, n in lines if p == "FWD"))


def slots_for(formation):
    """Slot list in order: GK, then each line bottom -> top, left -> right (0-100 wide, 0-140 high pitch)."""
    lines = parse_formation(formation)
    out = []
    for k, (pos, n) in enumerate(lines):
        y = 126 - k * (126 - 26) / (len(lines) - 1)
        for i in range(n):
            out.append({"i": len(out), "position": pos, "x": round(100 * (i + 1) / (n + 1), 1), "y": round(y, 1)})
    return out


def build_pitch(formation, players, rec_ids=None, contrib=None):
    """Static pitch (Squad page): players placed on the slots of their natural position."""
    slots = slots_for(formation)
    by_pos = {pos: [p for p in players if p.position == pos] for pos in C.POSITIONS}
    taken = {pos: 0 for pos in C.POSITIONS}
    out = []
    for s in slots:
        lst = by_pos[s["position"]]
        if taken[s["position"]] >= len(lst):
            continue
        p = lst[taken[s["position"]]]
        taken[s["position"]] += 1
        out.append({"x": s["x"], "y": s["y"], "player_id": p.player_id, "full_name": p.full_name, "short": p.full_name.split()[-1],
                    "position": s["position"], "score": f"{p.final_score:.0f}", "status": p.status, "limited": p.gate == "Review",
                    "changed": rec_ids is not None and p.player_id not in rec_ids, "contribution": (contrib or {}).get(p.player_id)})
    return out


# ---------------------------------------------------------------- player pool
def fit(natural, slot):
    if natural == slot:
        return 1.0
    if "GK" in (natural, slot):
        return C.FIT_GK
    return C.FIT_ADJACENT if abs(_IDX[natural] - _IDX[slot]) == 1 else C.FIT_FAR


def _pool():
    out = {}
    for p in dashboard.all_players():
        if p.gate == "Excluded":
            continue
        base = float(p.final_score) * (float(C.LIMITED_FACTOR) if p.gate == "Review" else 1.0)
        out[p.player_id] = {"id": p.player_id, "name": p.full_name, "short": p.full_name.split()[-1], "pos": p.position,
                            "base": base, "score": float(p.final_score), "status": p.status, "gate": p.gate,
                            "readiness": float(p.readiness)}
    return out


# ---------------------------------------------------------------- model
def _ratings(entries):
    by = {p: [] for p in C.POSITIONS}
    for pos, eff in entries:
        by[pos].append(eff)
    avg = lambda l: sum(l) / len(l) if l else 0.0
    gk, d, m, f = avg(by["GK"]), avg(by["DEF"]), avg(by["MID"]), avg(by["FWD"])
    s = C.SHAPE_STEP
    return {"gk": gk, "attack": (0.70 * f + 0.30 * m) * (1 + s * (len(by["FWD"]) - 2)),
            "midfield": m * (1 + s * (len(by["MID"]) - 4)),
            "defense": (0.15 * gk + 0.65 * d + 0.20 * m) * (1 + s * (len(by["DEF"]) - 4))}


def _opp_ratings(opp):
    d, m, f = formation_counts(opp["formation"]) or (4, 4, 2)
    s = C.SHAPE_STEP
    return {"attack": opp["attack"] * (1 + s * (f - 2)), "midfield": opp["midfield"] * (1 + s * (m - 4)),
            "defense": opp["defense"] * (1 + s * (d - 4))}


class _Ctx:
    def __init__(self, opp_style):
        self.matrix = [(t.decision_alternative, t.state_of_nature, float(t.payoff_value), float(t.state_probability))
                       for t in TacticalPayoff.objects.all()]
        played = list(Match.objects.exclude(result="Scheduled"))
        self.played, self.wins = len(played), sum(m.result == "Won" for m in played)
        overall = self.wins / self.played if self.played else 0.5
        if opp_style in C.STYLES:
            vs = [m for m in played if m.opponent_style == opp_style]
            self.sample = len(vs)
            base = (sum(m.result == "Won" for m in vs) + C.SMOOTHING_K * overall) / (len(vs) + C.SMOOTHING_K)
        else:
            self.sample, base = self.played, overall
        self.baseline = round(base * 100, 1)
        self.opp_style, self._plan = opp_style, {}

    def plan(self, style):
        if style not in self._plan:
            mine = [m for m in self.matrix if style in m[0]]
            if self.opp_style in C.STYLES:
                col = [m for m in self.matrix if self.opp_style in m[1]]
                pay = [m[2] for m in col if style in m[0]]
                pay = sum(pay) / len(pay) if pay else 0.0
                ref = sum(m[2] for m in col) / len(col) if col else 0.0
            else:
                pay = sum(m[2] * m[3] for m in mine)
                alts = {}
                for m in self.matrix:
                    alts[m[0]] = alts.get(m[0], 0.0) + m[2] * m[3]
                ref = sum(alts.values()) / len(alts) if alts else 0.0
            self._plan[style] = (pay, ref)
        return self._plan[style]


def _estimate(entries, play_style, opp, venue, ctx):
    r, o = _ratings(entries), _opp_ratings(opp)
    wa, wm, wd = C.STYLE_WEIGHTS[play_style]
    duels = {"attack": r["attack"] - o["defense"], "midfield": r["midfield"] - o["midfield"], "defense": r["defense"] - o["attack"]}
    index = wa * duels["attack"] + wm * duels["midfield"] + wd * duels["defense"]
    pay, ref = ctx.plan(play_style)
    matchup = C.MATCHUP_PTS * index
    plan_eff = float(C.PLAN_SLOPE) * 100 * (pay - ref)
    venue_eff = C.VENUE_PTS.get(venue, 0.0)
    raw = ctx.baseline + matchup + plan_eff + venue_eff
    return {"raw": raw, "win": max(5.0, min(95.0, raw)), "baseline": ctx.baseline, "matchup_effect": matchup, "plan_effect": plan_eff,
            "venue_effect": venue_eff, "plan_payoff": pay, "plan_reference": ref, "index": index, "duels": duels,
            "ratings": r, "opp_ratings": o, "weights": {"attack": wa, "midfield": wm, "defense": wd}, "style_sample": ctx.sample}


def _entries(assign, slots, pool):
    return [(s["position"], pool[pid]["base"] * fit(pool[pid]["pos"], s["position"])) for s, pid in zip(slots, assign)]


# ---------------------------------------------------------------- assignment helpers
def _fill(slots, pool, hint_ids=()):
    """Keep hinted players on slots of their natural position, then fill the rest with the best available."""
    out, used = [None] * len(slots), set()
    hints = [pid for pid in dict.fromkeys(hint_ids) if pid in pool]
    for i, s in enumerate(slots):
        for pid in hints:
            if pid not in used and pool[pid]["pos"] == s["position"]:
                out[i] = pid
                used.add(pid)
                break
    for i, s in enumerate(slots):
        if out[i] is None:
            cand = sorted((p for p in pool.values() if p["id"] not in used),
                          key=lambda p: (p["pos"] != s["position"], -p["base"] * fit(p["pos"], s["position"])))
            if cand:
                out[i] = cand[0]["id"]
                used.add(cand[0]["id"])
    return out


def _optimize(assign, slots, pool, play_style, opp, venue, ctx, max_iter=8):
    """Hill-climb: best single swap / substitution while the win probability keeps improving.
    Moves never reduce the number of players who are in their natural position (the coach can still do that by hand)."""
    cur = list(assign)
    val = lambda a: _estimate(_entries(a, slots, pool), play_style, opp, venue, ctx)["raw"]
    nat = lambda a: sum(pool[pid]["pos"] == s["position"] for s, pid in zip(slots, a))
    best, best_nat = val(cur), nat(cur)
    for _ in range(max_iter):
        move, move_val = None, best + 1e-6
        for i in range(len(cur)):
            for j in range(i + 1, len(cur)):
                cur[i], cur[j] = cur[j], cur[i]
                v = val(cur)
                if v > move_val and nat(cur) >= best_nat:
                    move, move_val = ("swap", i, j), v
                cur[i], cur[j] = cur[j], cur[i]
            for pid in pool:
                if pid in cur:
                    continue
                old, cur[i] = cur[i], pid
                v = val(cur)
                if v > move_val and nat(cur) >= best_nat:
                    move, move_val = ("sub", i, pid), v
                cur[i] = old
        if move is None:
            break
        if move[0] == "swap":
            cur[move[1]], cur[move[2]] = cur[move[2]], cur[move[1]]
        else:
            cur[move[1]] = move[2]
        best, best_nat = move_val, nat(cur)
    return cur, best


# ---------------------------------------------------------------- public API
def default_formation():
    f, _, _ = decision.recommended_formation_and_style()
    return f if parse_formation(f) else "4-2-3-1"


def page_config(selected_match_id=None):
    opponents.ensure_profiles()
    up = list(Match.objects.filter(result="Scheduled").order_by("match_date"))
    f, style, _ = decision.recommended_formation_and_style()
    return {"matches": [{"id": m.match_id, "date": m.match_date.isoformat(), "name": m.opponent_name, "stage": m.tournament_stage,
                         "venue": m.venue, "style": m.opponent_style, "opponent": opponents.profile_for(m.opponent_name, m.opponent_style)}
                        for m in up],
            "selected": selected_match_id if any(m.match_id == selected_match_id for m in up) else (up[0].match_id if up else None),
            "presets": C.FORMATION_PRESETS, "play_styles": C.PLAYING_STYLES, "venues": C.VENUES, "styles": C.STYLES + ["Unknown"],
            "default_formation": default_formation(), "default_style": style}


def _clean_opponent(raw, match):
    base = opponents.profile_for(match.opponent_name if match else "", match.opponent_style if match else "Unknown")
    raw = raw if isinstance(raw, dict) else {}
    out = dict(base)
    for k in ("attack", "midfield", "defense"):
        try:
            out[k] = max(0.0, min(100.0, float(raw[k]))) if raw.get(k) not in (None, "") else base[k]
        except (TypeError, ValueError):
            out[k] = base[k]
    if raw.get("style") in C.STYLES + ["Unknown"]:
        out["style"] = raw["style"]
    if raw.get("formation") and parse_formation(raw["formation"]):
        out["formation"] = raw["formation"]
    if raw.get("name"):
        out["name"] = str(raw["name"])[:100]
    return out


def _best_setups(pool, opp, venue, ctx, hints=(), limit=8):
    """Try every preset formation x playing style against THIS opponent, optimise the XI for each, rank by win probability."""
    rows = []
    for f in C.FORMATION_PRESETS:
        sl = slots_for(f)
        start = _fill(sl, pool, hints)
        for st in C.PLAYING_STYLES:
            a, _ = _optimize(start, sl, pool, st, opp, venue, ctx, max_iter=6)
            e = _estimate(_entries(a, sl, pool), st, opp, venue, ctx)
            rows.append({"formation": f, "playing_style": st, "win": round(e["win"], 1), "raw": round(e["raw"], 2), "assignments": a})
    rows.sort(key=lambda r: -r["raw"])           # unclamped score, so ties at the 95% cap are still ordered
    return rows[:limit]


def _auto(state):
    """Pick the best formation + playing style + XI for the selected match's opponent and return it as the new state."""
    mid = state.get("match_id")
    match = Match.objects.filter(match_id=mid).first() if isinstance(mid, int) else None
    venue = state.get("venue") if state.get("venue") in C.VENUES else (match.venue if match and match.venue in C.VENUES else "Home")
    opp = _clean_opponent(state.get("opponent"), match)
    sets = _best_setups(_pool(), opp, venue, _Ctx(opp["style"]), limit=4)
    top = sets[0]
    auto = {"formation": top["formation"], "playing_style": top["playing_style"], "win": top["win"], "opponent": opp["name"],
            "opponent_style": opp["style"], "opponent_formation": opp["formation"], "match_id": match.match_id if match else None,
            "alternatives": [{"formation": x["formation"], "playing_style": x["playing_style"], "win": x["win"]} for x in sets[1:4]]}
    new = dict(state, formation=top["formation"], playing_style=top["playing_style"], assignments=top["assignments"], reflow=False, action="evaluate")
    return auto, new


def simulate(state):
    """state: match_id, formation, playing_style, venue, opponent{...}, assignments[ids|None x11], action."""
    errors = []
    auto = None
    if state.get("action") == "auto_setup":
        auto, state = _auto(state)
    action = state.get("action", "evaluate")
    formation = state.get("formation")
    if not parse_formation(formation):
        if formation:
            errors.append(f"Invalid formation '{formation}' (use e.g. 4-4-2 with 10 outfield players) - default used.")
        formation = default_formation()
    play_style = state.get("playing_style") if state.get("playing_style") in C.PLAYING_STYLES else decision.recommended_formation_and_style()[1]
    mid = state.get("match_id")
    match = Match.objects.filter(match_id=mid).first() if isinstance(mid, int) else None
    venue = state.get("venue") if state.get("venue") in C.VENUES else (match.venue if match and match.venue in C.VENUES else "Home")
    opp = _clean_opponent(state.get("opponent"), match)

    pool, slots, ctx = _pool(), slots_for(formation), None
    ctx = _Ctx(opp["style"])
    raw_assign = state.get("assignments")
    reflow = bool(state.get("reflow"))        # formation just changed: keep players where they fit, re-place the rest
    valid = (not reflow and isinstance(raw_assign, list) and len(raw_assign) == len(slots) and all(isinstance(x, int) for x in raw_assign)
             and len(set(raw_assign)) == len(raw_assign) and all(x in pool for x in raw_assign))
    hints = [x for x in raw_assign if isinstance(x, int)] if isinstance(raw_assign, list) else []
    if valid:
        assign = list(raw_assign)
    else:
        if isinstance(raw_assign, list) and any(isinstance(x, int) and x not in pool for x in raw_assign):
            errors.append("An unavailable (medical gate) or unknown player was removed from the line-up.")
        assign = _fill(slots, pool, hints)
        if not hints:                         # fresh start -> start from the best XI the system can find
            assign, _ = _optimize(assign, slots, pool, play_style, opp, venue, ctx)
    if action == "optimize":
        assign, _ = _optimize(assign, slots, pool, play_style, opp, venue, ctx)

    mine = _estimate(_entries(assign, slots, pool), play_style, opp, venue, ctx)
    out = {"ok": True, "errors": errors, "formation": formation, "playing_style": play_style, "venue": venue,
           "match_id": match.match_id if match else None, "assignments": assign, "opponent": opp,
           "mine": _pack(mine, ctx), "played": ctx.played, "wins": ctx.wins}
    if auto:
        out["auto"] = auto

    slot_rows = []
    for s, pid in zip(slots, assign):
        p = pool[pid]
        same = [q["base"] for q in pool.values() if q["pos"] == s["position"]]
        repl = sum(same) / len(same) if same else p["base"]
        ent = _entries(assign, slots, pool)
        ent[s["i"]] = (s["position"], repl)
        contrib = mine["raw"] - _estimate(ent, play_style, opp, venue, ctx)["raw"]
        f = fit(p["pos"], s["position"])
        slot_rows.append({"i": s["i"], "slot": s["position"], "x": s["x"], "y": s["y"], "player_id": pid, "name": p["name"],
                          "short": p["short"], "natural": p["pos"], "fit": round(f, 2), "score": round(p["score"], 1),
                          "eff": round(p["base"] * f, 1), "status": p["status"], "gate": p["gate"], "contribution": round(contrib, 2)})
    out["slots"] = slot_rows
    out["bench"] = [{"player_id": p["id"], "name": p["name"], "short": p["short"], "position": p["pos"], "score": round(p["score"], 1),
                     "status": p["status"], "gate": p["gate"]}
                    for p in sorted(pool.values(), key=lambda p: (C.POSITIONS.index(p["pos"]), -p["base"])) if p["id"] not in assign]

    if state.get("light"):
        out["best"] = {"win": out["mine"]["win"], "assignments": assign, "names": []}
        out["by_style"] = []
        return out
    best_assign, _ = _optimize(list(assign), slots, pool, play_style, opp, venue, ctx)
    best = _estimate(_entries(best_assign, slots, pool), play_style, opp, venue, ctx)
    out["best"] = {"win": round(best["win"], 1), "assignments": best_assign,
                   "names": [pool[i]["name"] for i in best_assign]}
    out["by_style"] = [{"style": st, "win": round(_estimate(_entries(assign, slots, pool), st, opp, venue, ctx)["win"], 1)}
                       for st in C.PLAYING_STYLES]

    if action == "best_setups":
        out["setups"] = _best_setups(pool, opp, venue, ctx, assign)
    return out


def _pack(e, ctx):
    r1 = lambda x: round(x, 1)
    return {"win": r1(e["win"]), "raw": r1(e["raw"]), "baseline": r1(e["baseline"]), "matchup_effect": r1(e["matchup_effect"]),
            "plan_effect": r1(e["plan_effect"]), "venue_effect": r1(e["venue_effect"]), "plan_payoff": r1(e["plan_payoff"]),
            "plan_reference": r1(e["plan_reference"]), "index": r1(e["index"]), "style_sample": e["style_sample"],
            "duels": {k: r1(v) for k, v in e["duels"].items()},
            "ratings": {k: r1(v) for k, v in e["ratings"].items()}, "opp_ratings": {k: r1(v) for k, v in e["opp_ratings"].items()},
            "weights": e["weights"]}
