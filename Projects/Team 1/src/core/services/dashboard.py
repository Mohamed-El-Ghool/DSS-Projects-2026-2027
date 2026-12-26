"""Player-level DSS: Final = Readiness*40% + Performance*35% + Tactical*25%.
Medical status is a GATE: Unavailable = excluded, Limited = flagged for review, Available = cleared."""
from dataclasses import dataclass
from decimal import Decimal

from django.db.models import Avg

from core import constants as C
from core.models import Match, MedicalRecord, Player, PlayerMatchStat
from core.services import decision, wellness


@dataclass
class PlayerReadiness:           # Coach-safe: availability STATUS only, never Diagnosis / DoctorNotes
    player_id: int
    full_name: str
    position: str
    age: int
    status: str
    readiness: Decimal
    performance: Decimal
    tactical_fit: Decimal
    final_score: Decimal
    pain: bool
    gate: str                    # Cleared / Review / Excluded
    explanation: str
    rank: int = 0


def all_players():
    players = list(Player.objects.all())
    meds = {m.player_id: m.availability_status for m in MedicalRecord.objects.all()}
    snaps = wellness.snapshots()
    avg = {r["player_id"]: Decimal(str(r["a"])) for r in
           PlayerMatchStat.objects.values("player_id").annotate(a=Avg("performance_rating"))}
    out = []
    for p in players:
        s = snaps.get(p.player_id)
        status = meds.get(p.player_id, "Available")
        readiness = s["avg7"] if s else p.base_fitness
        perf = round(avg[p.player_id] * 10, 1) if p.player_id in avg else p.base_performance
        final = round(readiness * C.W_READINESS + perf * C.W_PERFORMANCE + p.tactical_fit * C.W_TACTICAL, 1)
        gate = "Excluded" if status == "Unavailable" else "Review" if status == "Limited" else "Cleared"
        why = f"Readiness {readiness:.1f} x40% + Performance {perf:.1f} x35% + Tactical fit {p.tactical_fit:.1f} x25% = {final:.1f}."
        if s and s["latest_pain"]:
            why += " Player reported pain at the latest check-in."
        if gate == "Excluded":
            why += " EXCLUDED by medical gate (Unavailable)."
        if gate == "Review":
            why += " Medical status is Limited - flagged for coach/medical review."
        out.append(PlayerReadiness(p.player_id, p.full_name, p.position, p.age, status, readiness, perf, p.tactical_fit,
                                   final, bool(s and s["latest_pain"]), gate, why))
    return out


def coach():
    allp = all_players()
    eligible = sorted([x for x in allp if x.gate != "Excluded"], key=lambda x: -x.final_score)
    for i, x in enumerate(eligible, 1):
        x.rank = i
    rec = decision.recommended_alternative()
    return {
        "available": sum(x.status == "Available" for x in allp),
        "limited": sum(x.status == "Limited" for x in allp),
        "unavailable": sum(x.status == "Unavailable" for x in allp),
        "top_ready": sorted(eligible, key=lambda x: -x.readiness)[:5],
        "attention": sorted([x for x in allp if x.gate != "Cleared" or x.pain], key=lambda x: x.status),
        "upcoming": list(Match.objects.filter(result="Scheduled").order_by("match_date")[:6]),
        "recommended": rec, "recommendation_short": "Decision analysis recommends " + rec,
    }


def squad(formation=None):
    rec_formation, _, _ = decision.recommended_formation_and_style()
    if formation not in C.FORMATIONS:
        formation = rec_formation if rec_formation in C.FORMATIONS else "4-3-3"
    allp = all_players()
    ranked = sorted([x for x in allp if x.gate != "Excluded"], key=lambda x: -x.final_score)
    for i, x in enumerate(ranked, 1):
        x.rank = i
    need = C.FORMATIONS[formation]
    lineup = [{"position": pos, "players": [x for x in ranked if x.position == pos][:need[i]]}
              for i, pos in enumerate(C.POSITIONS)]
    from core.services.lineup import build_pitch
    xi = [p for g in lineup for p in g["players"]]
    return {"pitch": build_pitch(formation, xi), "formation": formation, "recommended_formation": rec_formation, "formations": list(C.FORMATIONS),
            "ranked": ranked, "excluded": sorted([x for x in allp if x.gate == "Excluded"], key=lambda x: x.full_name),
            "lineup": lineup}
