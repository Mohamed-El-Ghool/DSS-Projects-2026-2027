"""One-page PDF decision report (ReportLab). Clearly labelled as a simulation."""
from __future__ import annotations

import io
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.config import ALTERNATIVES, STATES


def _tbl(data, col_widths=None):
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14213d")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("GRID", (0, 0), (-1, -1), 0.3, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), 8),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")])]))
    return t


def decision_report(result: dict, title: str = "SENTINEL decision report") -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.4 * cm, bottomMargin=1.4 * cm)
    ss = getSampleStyleSheet()
    small = ParagraphStyle("s", parent=ss["Normal"], fontSize=8, leading=10)
    el = [Paragraph(title, ss["Title"]),
          Paragraph(f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Academic decision-support simulation. Not an operational dispatch instruction. "
                    f"Resources are simulated units.", small), Spacer(1, 8)]
    inp = result["inputs"]
    el.append(Paragraph(f"Planning date {inp['planning_date']} | units {inp['resources_effective']} | capacity/unit {inp['capacity_per_unit']:.1f} incidents/day | mode {inp['mode']}", small))
    for n in inp.get("notes", []):
        el.append(Paragraph("Note: " + n, small))
    el += [Spacer(1, 8), Paragraph("Recommendation", ss["Heading3"]), Paragraph(result["recommendation"]["summary"], ss["Normal"]), Spacer(1, 6)]
    st = result["payoff"]["states"]
    probs = result["states"]
    el.append(Paragraph("Payoff matrix (utility 0-100, higher is better)", ss["Heading3"]))
    el.append(_tbl([["Alternative"] + [f"{s} {STATES[s]} (p={probs[s]['probability']:.2f})" for s in st]] +
                   [[f"{a} {ALTERNATIVES[a]}"] + [f"{v:.1f}" for v in row] for a, row in zip(result["payoff"]["alternatives"], result["payoff"]["matrix"])]))
    el.append(Paragraph("Regret matrix", ss["Heading3"]))
    el.append(_tbl([["Alternative"] + st] + [[a] + [f"{v:.1f}" for v in row] for a, row in zip(result["payoff"]["alternatives"], result["regret"]["matrix"])]))
    el.append(Paragraph("Criteria", ss["Heading3"]))
    el.append(_tbl([["Criterion", "Selected", "Value"]] + [[k.replace("_", " ").title(), v["alternative"], f"{v['value']:.2f}"] for k, v in result["criteria"].items()]))
    el.append(Paragraph("Why the criteria differ", ss["Heading3"]))
    for line in result["explanation"]:
        el.append(Paragraph("- " + line, small))
    el.append(Paragraph("Allocation (units per area)", ss["Heading3"]))
    head = ["Area"] + list(ALTERNATIVES)
    rows = [[a["name"]] + [str(result["allocations"][alt][i]) for alt in ALTERNATIVES] for i, a in enumerate(result["areas"])]
    el.append(_tbl([head] + rows))
    doc.build(el)
    return buf.getvalue()
