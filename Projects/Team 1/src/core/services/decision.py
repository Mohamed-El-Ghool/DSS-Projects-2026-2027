"""Decision-making under uncertainty on TacticalPayoffMatrix: Maximin, Maximax, Minimax Regret, EMV."""
import re
from collections import Counter
from decimal import Decimal

from core.models import TacticalPayoff
from core.services.sqlrunner import run


def analyse():
    entries = list(TacticalPayoff.objects.order_by("decision_alternative", "state_of_nature"))
    states = sorted({e.state_of_nature for e in entries})
    probs = [next(e.state_probability for e in entries if e.state_of_nature == s) for s in states]
    alts = sorted({e.decision_alternative for e in entries})
    pay = {(e.decision_alternative, e.state_of_nature): e.payoff_value for e in entries}
    col_max = {s: max(pay[(a, s)] for a in alts) for s in states}

    rows = []
    for a in alts:
        payoffs = [pay[(a, s)] for s in states]
        regrets = [col_max[s] - pay[(a, s)] for s in states]      # opportunity loss
        rows.append({"alternative": a, "payoffs": payoffs, "regrets": regrets,
                     "maximin": min(payoffs), "maximax": max(payoffs), "max_regret": max(regrets),
                     "emv": round(sum(p * pr for p, pr in zip(payoffs, probs)), 2)})

    w = {"maximin": max(rows, key=lambda r: r["maximin"])["alternative"],
         "maximax": max(rows, key=lambda r: r["maximax"])["alternative"],
         "regret": min(rows, key=lambda r: r["max_regret"])["alternative"],
         "emv": max(rows, key=lambda r: r["emv"])["alternative"]}
    by_alt = {r["alternative"]: r for r in rows}
    votes = sorted(Counter(w.values()).items(), key=lambda kv: (-kv[1], kv[0]))
    top_alt, top_n = votes[0]

    expl = [
        f"Maximin picks {w['maximin']}: its worst case ({by_alt[w['maximin']]['maximin']:g}) is the best of all worst cases - the safe choice.",
        f"Maximax picks {w['maximax']}: its best case ({by_alt[w['maximax']]['maximax']:g}) is the highest - the high-risk, high-reward choice.",
        f"Minimax Regret picks {w['regret']}: its largest opportunity loss ({by_alt[w['regret']]['max_regret']:g}) is the smallest - the 'least sorry' choice.",
        f"EMV picks {w['emv']}: weighting each payoff by the state probability gives {by_alt[w['emv']]['emv']:g}, the highest expected tactical advantage.",
        (f"{top_alt} wins {top_n} of 4 criteria, so the recommendation is robust across decision attitudes." if top_n >= 2 else
         "The criteria disagree - the coach should choose according to his risk attitude; EMV is the default recommendation because it uses the probability estimates."),
    ]
    evidence = run("""SELECT s.TacticalPlanUsed, m.OpponentStyle, COUNT(*) AS Appearances,
       ROUND(AVG(s.PerformanceRating), 2) AS AvgRating, SUM(s.Goals) AS Goals
FROM PlayerMatchStats s
JOIN Matches m ON m.MatchID = s.MatchID
GROUP BY s.TacticalPlanUsed, m.OpponentStyle
ORDER BY s.TacticalPlanUsed, m.OpponentStyle""", title="Evidence")
    frequency = run("""SELECT OpponentStyle, COUNT(*) AS MatchesPlayed,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS HistoricalSharePct
FROM Matches
WHERE Result <> 'Scheduled'
GROUP BY OpponentStyle
ORDER BY OpponentStyle""", title="Frequency")
    return {"states": states, "probs": probs, "state_cols": list(zip(states, probs)), "rows": rows, "winners": w, "recommendation": w["emv"],
            "explanations": expl, "entries": entries, "evidence": evidence, "frequency": frequency,
            "emv_labels": [r["alternative"] for r in rows], "emv_values": [float(r["emv"]) for r in rows]}


def recommended_alternative():
    return analyse()["recommendation"]


def recommended_formation_and_style():
    rec = recommended_alternative() or ""
    m = re.search(r"\((\d-[\d-]+)\)", rec)
    style = next((s for s in ("Offensive", "Balanced", "Defensive") if s in rec), "Balanced")
    return (m.group(1) if m else ""), style, rec


def save_payoffs(posted):
    """posted: list of dicts {payoff_id, state_of_nature, state_probability, payoff_value}. Returns an error string or None."""
    if not posted:
        return "No data submitted."
    if any(p["payoff_value"] < 0 or p["payoff_value"] > 100 for p in posted):
        return "Payoff values must be between 0 and 100."
    per_state = {}
    for p in posted:
        per_state.setdefault(p["state_of_nature"], set()).add(p["state_probability"])
    for s, vals in per_state.items():
        if len(vals) > 1:
            return f"State {s} has different probabilities in different rows."
    total = sum(next(iter(v)) for v in per_state.values())
    if abs(total - Decimal(1)) > Decimal("0.011"):
        return f"State probabilities must sum to 1.00 (currently {total:.2f})."
    db = {e.payoff_id: e for e in TacticalPayoff.objects.all()}
    for p in posted:
        e = db.get(p["payoff_id"])
        if e:
            e.payoff_value, e.state_probability = p["payoff_value"], p["state_probability"]
            e.save()
    return None
