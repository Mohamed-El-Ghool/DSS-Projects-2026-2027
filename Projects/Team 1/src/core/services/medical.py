from datetime import date

from django.db.models import Max

from core import constants as C
from core.models import MedicalRecord, Player
from core.services import wellness


def overview():
    players = list(Player.objects.all())
    meds = {m.player_id: m for m in MedicalRecord.objects.all()}
    snaps = wellness.snapshots()
    rows = []
    for p in players:
        s, m = snaps.get(p.player_id), meds.get(p.player_id)
        alerts = []
        if s:
            if s["latest_pain"]:
                alerts.append("Pain reported")
            if s["latest_fatigue"] >= C.HIGH_FATIGUE:
                alerts.append("High fatigue")
            if s["avg7"] < C.LOW_READINESS:
                alerts.append("Low readiness")
        rows.append({
            "player_id": p.player_id, "full_name": p.full_name, "position": p.position,
            "avg7": s["avg7"] if s else 0, "fatigue": s["latest_fatigue"] if s else 0,
            "soreness": s["latest_soreness"] if s else 0, "pain": s["latest_pain"] if s else False,
            "status": m.availability_status if m else "Available",
            "diagnosis": m.diagnosis if m else "", "alert": ", ".join(alerts),
        })
    return sorted(rows, key=lambda r: (not r["alert"], r["player_id"]))


def get(player_id):
    return MedicalRecord.objects.select_related("player").filter(player_id=player_id).first()


def update(player_id, status, diagnosis, notes):
    m = MedicalRecord.objects.filter(player_id=player_id).first()
    creating = m is None
    if creating:
        m = MedicalRecord(record_id=(MedicalRecord.objects.aggregate(x=Max("record_id"))["x"] or 0) + 1, player_id=player_id)
    m.availability_status, m.diagnosis, m.doctor_notes, m.report_date = status, diagnosis, notes, date.today()
    m.save(force_insert=creating)
