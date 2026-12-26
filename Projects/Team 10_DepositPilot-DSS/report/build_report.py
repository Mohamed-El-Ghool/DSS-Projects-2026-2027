"""
report/build_report.py
======================
Builds report/report_ar.docx (Arabic, right-to-left) from the live database.

Every number in the report is read from database/bank_dss.duckdb or computed by
src/payoff.py at build time, so the report cannot drift away from the data.

    python report/build_report.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import payoff  # noqa: E402
import content_ar  # noqa: E402

DB = ROOT / "database" / "bank_dss.duckdb"
OUT = ROOT / "report" / "report_ar.docx"
SHOTS = ROOT / "report" / "screenshots"

ARABIC_FONT = "Arial"


# ----------------------------------------------------------------------
# facts straight from the database
# ----------------------------------------------------------------------
def gather_facts() -> dict:
    con = duckdb.connect(str(DB), read_only=True)

    def one(sql):
        return con.execute(sql).fetchone()

    total, subs, conv, dur, hours, att, jobs, months = one("""
        SELECT COUNT(*), SUM(converted), AVG(converted), AVG(duration),
               SUM(duration) / 3600.0, AVG(attempts),
               COUNT(DISTINCT job), COUNT(DISTINCT month)
        FROM campaign
    """)
    jobs_tbl = con.execute("""
        SELECT job, COUNT(*) AS n, ROUND(AVG(converted) * 100, 2) AS p
        FROM campaign GROUP BY job HAVING COUNT(*) > 1000
        ORDER BY p DESC
    """).fetchall()
    channels = con.execute("""
        SELECT contact, COUNT(*), ROUND(AVG(converted) * 100, 2),
               ROUND(AVG(attempts), 2)
        FROM campaign GROUP BY contact ORDER BY 3 DESC
    """).fetchall()
    pout = con.execute("""
        SELECT poutcome, COUNT(*), ROUND(AVG(converted) * 100, 2)
        FROM campaign GROUP BY poutcome ORDER BY 3 DESC
    """).fetchall()
    quarters = con.execute("""
        SELECT quarter, COUNT(*), ROUND(AVG(converted) * 100, 2)
        FROM campaign GROUP BY quarter ORDER BY quarter
    """).fetchall()
    classes = con.execute("""
        SELECT job_class, COUNT(*), ROUND(AVG(converted) * 100, 2)
        FROM campaign GROUP BY job_class ORDER BY 3 DESC
    """).fetchall()
    dice = con.execute("""
        SELECT month, COUNT(*), ROUND(AVG(converted) * 100, 2)
        FROM campaign WHERE month IN ('mar', 'sep', 'oct') AND poutcome = 'success'
        GROUP BY month ORDER BY 3 DESC
    """).fetchall()
    states = con.execute("""
        SELECT CASE WHEN euribor3m < 2 THEN 'favourable'
                    WHEN euribor3m < 4.5 THEN 'neutral'
                    ELSE 'unfavourable' END AS st,
               COUNT(*), ROUND(AVG(converted) * 100, 2), ROUND(AVG(euribor3m), 3)
        FROM campaign GROUP BY 1
    """).fetchall()
    months_tbl = con.execute("""
        SELECT month, n_calls, ROUND(avg_euribor3m, 2), economic_state,
               ROUND(conversion_rate * 100, 2)
        FROM macro ORDER BY month_num
    """).fetchall()
    attempts_tbl = con.execute("""
        SELECT CASE WHEN attempts = 1 THEN '1'
                    WHEN attempts = 2 THEN '2'
                    WHEN attempts = 3 THEN '3'
                    WHEN attempts <= 5 THEN '4-5'
                    ELSE '6+' END AS bucket,
               COUNT(*), ROUND(AVG(converted) * 100, 2), MIN(attempts)
        FROM campaign GROUP BY bucket ORDER BY MIN(attempts)
    """).fetchall()
    drill3_tbl = con.execute("""
        SELECT job_class, job, education, COUNT(*), ROUND(AVG(converted) * 100, 2)
        FROM campaign WHERE job IN ('student', 'retired')
        GROUP BY job_class, job, education
        HAVING COUNT(*) >= 30
        ORDER BY job, 5 DESC
    """).fetchall()
    slice_tbl = con.execute("""
        SELECT job_class, COUNT(*), ROUND(AVG(converted) * 100, 2),
               ROUND(AVG(attempts), 2)
        FROM campaign WHERE contact = 'cellular'
        GROUP BY job_class ORDER BY 3 DESC
    """).fetchall()
    segments = con.execute("""
        SELECT 'A1', COUNT(*), ROUND(AVG(converted) * 100, 2), ROUND(AVG(attempts), 2)
        FROM campaign
        UNION ALL
        SELECT 'A2', COUNT(*), ROUND(AVG(converted) * 100, 2), ROUND(AVG(attempts), 2)
        FROM campaign WHERE poutcome = 'success' OR job IN ('student', 'retired')
        UNION ALL
        SELECT 'A3', COUNT(*), ROUND(AVG(converted) * 100, 2), ROUND(AVG(attempts), 2)
        FROM campaign WHERE contact = 'cellular' AND attempts <= 2
    """).fetchall()
    con.close()

    res = payoff.criteria()
    der = payoff.payoff_from_assumptions()

    facts = {
        "total_calls": f"{int(total):,}",
        "subs": f"{int(subs):,}",
        "conv_pct": f"{conv * 100:.2f}",
        "avg_duration": f"{dur:.0f}",
        "total_hours": f"{hours:,.0f}",
        "avg_attempts": f"{att:.2f}",
        "n_jobs": jobs,
        "n_months": months,
        "n_rows": f"{int(total):,}",
        "maxim": res["maximin"],
        "maximax": res["maximax"],
        "minimax": res["minimax_regret"],
        "emv_best": res["best_emv"],
        "emv_a1": f"{res['emv']['A1']:.1f}",
        "emv_a2": f"{res['emv']['A2']:.1f}",
        "emv_a3": f"{res['emv']['A3']:.1f}",
        "row_min_a1": res["row_min"]["A1"],
        "row_min_a2": res["row_min"]["A2"],
        "row_min_a3": res["row_min"]["A3"],
        "row_max_a1": res["row_max"]["A1"],
        "row_max_a2": res["row_max"]["A2"],
        "row_max_a3": res["row_max"]["A3"],
        "reg_a1": res["max_regret"]["A1"],
        "reg_a2": res["max_regret"]["A2"],
        "reg_a3": res["max_regret"]["A3"],
        "margin": f"{payoff.MARGIN_PER_CONVERSION:.0f}",
        "cost": f"{payoff.COST_PER_CALL:.0f}",
    }
    tables = {
        "jobs": jobs_tbl,
        "channels": channels,
        "poutcome": pout,
        "quarters": quarters,
        "classes": classes,
        "dice": dice,
        "states": states,
        "months": months_tbl,
        "attempts": attempts_tbl,
        "drill3": drill3_tbl,
        "slice": slice_tbl,
        "segments": segments,
        "derivation": der,
        "criteria": res,
    }
    return {"facts": facts, "tables": tables}


# ----------------------------------------------------------------------
# docx helpers (Arabic / RTL)
# ----------------------------------------------------------------------
def _rtl_paragraph(par):
    pPr = par._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    pPr.append(bidi)
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    return par


def _rtl_run(run):
    rPr = run._element.get_or_add_rPr()
    rtl = OxmlElement("w:rtl")
    rPr.append(rtl)
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:cs"), ARABIC_FONT)
    fonts.set(qn("w:ascii"), ARABIC_FONT)
    fonts.set(qn("w:hAnsi"), ARABIC_FONT)
    rPr.append(fonts)
    return run


def add_par(doc, text, *, size=12, bold=False, align="right", color=None,
            space_after=6, italic=False):
    par = doc.add_paragraph()
    run = par.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    _rtl_run(run)
    if align == "center":
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        _rtl_paragraph(par)
    par.paragraph_format.space_after = Pt(space_after)
    return par


def add_heading(doc, text, level=1):
    size = {0: 20, 1: 16, 2: 13.5}.get(level, 12)
    color = {0: (0x1F, 0x3B, 0x57), 1: (0x1F, 0x4E, 0x79), 2: (0x2E, 0x2E, 0x2E)}.get(level)
    par = add_par(doc, text, size=size, bold=True, color=color, space_after=8)
    if level <= 1:
        par.paragraph_format.space_before = Pt(14)
    return par


def add_bullets(doc, items):
    for item in items:
        par = doc.add_paragraph(style="List Bullet")
        run = par.add_run(item)
        run.font.size = Pt(12)
        _rtl_run(run)
        _rtl_paragraph(par)


def add_table(doc, header, rows, widths=None, header_bg="1F4E79", font=10):
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    tblPr.append(bidi)

    hdr = table.rows[0].cells
    for i, text in enumerate(header):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        run = par.add_run(str(text))
        run.bold = True
        run.font.size = Pt(font)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _rtl_run(run)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), header_bg)
        hdr[i]._tc.get_or_add_tcPr().append(shd)

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            run = par.add_run(str(value))
            run.font.size = Pt(font)
            _rtl_run(run)
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_caption(doc, text):
    add_par(doc, text, size=9.5, italic=True, color=(0x55, 0x55, 0x55), space_after=10)


def add_image(doc, path: Path, width_cm=15.5, caption=None):
    if not path.exists():
        add_caption(doc, f"(الصورة غير متوفرة: {path.name})")
        return
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(str(path), width=Cm(width_cm))
    if caption:
        add_caption(doc, caption)


def add_box(doc, text, fill="EAF1F8"):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    cell.text = ""
    par = cell.paragraphs[0]
    run = par.add_run(text)
    run.font.size = Pt(11)
    _rtl_run(run)
    _rtl_paragraph(par)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def setup_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    sectPr = section._sectPr
    bidi = OxmlElement("w:bidi")
    sectPr.append(bidi)

    normal = doc.styles["Normal"]
    normal.font.name = ARABIC_FONT
    normal.font.size = Pt(12)
    rPr = normal.element.get_or_add_rPr()
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:cs"), ARABIC_FONT)
    rPr.append(fonts)

    # page numbers in the footer
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    for instr in ("PAGE",):
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), instr)
        run._r.addnext(fld)
    return doc


# ----------------------------------------------------------------------
# build
# ----------------------------------------------------------------------
def build() -> Path:
    data = gather_facts()
    facts, tables = data["facts"], data["tables"]
    doc = setup_document()
    content_ar.render(doc, facts, tables, {
        "add_heading": add_heading,
        "add_par": add_par,
        "add_bullets": add_bullets,
        "add_table": add_table,
        "add_caption": add_caption,
        "add_image": add_image,
        "add_box": add_box,
        "shots": SHOTS,
        "doc": doc,
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    return OUT


if __name__ == "__main__":
    build()
