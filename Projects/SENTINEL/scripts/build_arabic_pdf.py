"""Builds docs/SENTINEL_Arabic_Guide.pdf (Arabic project guide). Needs: reportlab, arabic-reshaper, python-bidi.
Run: python scripts/build_arabic_pdf.py"""
from __future__ import annotations

from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph, Preformatted, Spacer,
                                Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / "docs" / "fonts"
pdfmetrics.registerFont(TTFont("AR", str(F / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("AR-B", str(F / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("MONO", str(F / "DejaVuSansMono.ttf")))

NAVY, CYAN, LIGHT, GRID = colors.HexColor("#0b1220"), colors.HexColor("#0e7490"), colors.HexColor("#eef4f8"), colors.HexColor("#b8c4d4")
W = A4[0] - 4 * cm


def wrap_lines(text: str, font: str, size: float, width: float) -> list[str]:
    """Greedy word wrap using the shaped width; each returned line is already in visual (bidi) order."""
    words = [arabic_reshaper.reshape(w) for w in text.split(" ") if w != ""]
    sp = pdfmetrics.stringWidth(" ", font, size)
    lines, cur, cw = [], [], 0.0
    for w in words:
        ww = pdfmetrics.stringWidth(w, font, size)
        add = ww if not cur else sp + ww
        if cur and cw + add > width:
            lines.append(cur)
            cur, cw = [w], ww
        else:
            cur.append(w)
            cw += add
    if cur:
        lines.append(cur)
    return [get_display(" ".join(l), base_dir="R") for l in lines]


import re as _re
from reportlab.platypus import Flowable

_AR = _re.compile(r"[\u0600-\u06FF]")


class TextBlock(Flowable):
    """Pre-wrapped text drawn line by line (no re-wrapping, so mixed Arabic/Latin lines cannot break)."""

    def __init__(self, lines: list[str], style: ParagraphStyle, rtl: bool, width: float):
        super().__init__()
        self.lines, self.st, self.rtl, self.avail = lines, style, rtl, width
        self.spaceBefore, self.spaceAfter = style.spaceBefore, style.spaceAfter
        self.pad = 6 if style.backColor else 0

    def wrap(self, aw, ah):
        self.w = self.avail
        self.h = len(self.lines) * self.st.leading + 2 * self.pad
        return self.w, self.h

    def draw(self):
        c, st = self.canv, self.st
        if st.backColor:
            c.setFillColor(st.backColor)
            c.rect(0, 0, self.w, self.h, stroke=0, fill=1)
        c.setFillColor(st.textColor)
        c.setFont(st.fontName, st.fontSize)
        y = self.h - self.pad - st.fontSize * 1.05 - (st.leading - st.fontSize) / 2
        for ln in self.lines:
            if st.alignment == 1:
                c.drawCentredString(self.w / 2, y, ln)
            elif self.rtl:
                c.drawRightString(self.w - self.pad - st.rightIndent, y, ln)
            else:
                c.drawString(self.pad + st.leftIndent, y, ln)
            y -= st.leading


def ar(text: str, style: ParagraphStyle, width: float, right: bool = False):
    """Arabic (or mixed) text -> TextBlock. Pure Latin/number text is laid out left-to-right."""
    inner = width - style.rightIndent - style.leftIndent - (12 if style.backColor else 0) - 2
    if not _AR.search(text):
        words, lines, cur = text.split(" "), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and pdfmetrics.stringWidth(t, style.fontName, style.fontSize) > inner:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
        ls = ParagraphStyle("ltr_" + style.name, parent=style, alignment=TA_LEFT)
        return TextBlock(lines, style if right else ls, right, width)
    return TextBlock(wrap_lines(text, style.fontName, style.fontSize, inner), style, True, width)


def S(name, size=10.5, font="AR", lead=None, color=colors.black, align=TA_RIGHT, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead or size * 1.75, textColor=color, alignment=align, **kw)


ST = {"body": S("body"), "h1": S("h1", 16, "AR-B", color=CYAN, spaceBefore=14, spaceAfter=6), "h2": S("h2", 12.5, "AR-B", color=NAVY, spaceBefore=8, spaceAfter=3),
      "bul": S("bul", rightIndent=10, spaceAfter=1), "cell": S("cell", 9, lead=14), "cellb": S("cellb", 9, "AR-B", lead=14, color=colors.white),
      "note": S("note", 10, color=colors.HexColor("#7c2d12"), rightIndent=6, leftIndent=6, backColor=colors.HexColor("#fff4e5"), borderPadding=6, spaceBefore=6, spaceAfter=8),
      "ltr": S("ltr", 9, "AR", lead=13, align=TA_LEFT), "ltrb": S("ltrb", 9, "AR-B", lead=13, align=TA_LEFT, color=colors.white)}
CODE = ParagraphStyle("code", fontName="MONO", fontSize=8, leading=11, backColor=colors.HexColor("#f1f5f9"), borderPadding=5, spaceBefore=4, spaceAfter=8)

story: list = []


def H1(t): story.append(ar(t, ST["h1"], W))
def H2(t): story.append(ar(t, ST["h2"], W))
def P(t): story.append(ar(t, ST["body"], W)); story.append(Spacer(1, 4))
def NOTE(t): story.append(ar(t, ST["note"], W))
def B(items):
    for i in items:
        story.append(ar("• " + i, ST["bul"], W))
    story.append(Spacer(1, 5))
def CODEB(t): story.append(Preformatted(t.strip("\n"), CODE))


def T(rows, widths, header=True, ltr_cols=()):
    """Rows are written key-column LAST (as in the source below); this wrapper puts the key column on the right."""
    _T([r[::-1] for r in rows], widths[::-1], header)


def _T(rows, widths, header=True):
    """rows: first element is the right-most column. widths = fractions. Direction is detected per cell."""
    cw = [w * W for w in widths]
    data = []
    for ri, r in enumerate(rows):
        hdr = ri == 0 and header
        data.append([ar(c, ST["cellb"] if hdr else ST["cell"], cw[ci] - 12, right=(ci == 0)) for ci, c in enumerate(r)][::-1])
    t = Table(data, colWidths=cw[::-1], repeatRows=1 if header else 0)
    sty = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
           ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
           ("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [colors.white, LIGHT])]
    if header:
        sty.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    t.setStyle(TableStyle(sty))
    story.append(t)
    story.append(Spacer(1, 8))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("AR", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "SENTINEL - Arabic project guide")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, get_display(arabic_reshaper.reshape(f"صفحة {doc.page}"), base_dir="R"))
    canvas.restoreState()


# ------------------------------------------------------------------ content
story.append(Spacer(1, 3 * cm))
story.append(Paragraph("SENTINEL", S("t", 34, "AR-B", color=NAVY, align=1)))
story.append(Spacer(1, 8))
story.append(ar("نظام دعم قرار للاستجابة للطوارئ وتوزيع الموارد", S("t2", 16, "AR-B", color=CYAN, align=1), W))
story.append(Spacer(1, 6))
story.append(ar("دليل شامل للمشروع: الفكرة، البيانات، النماذج، القرار، التشغيل، والأسئلة المتوقعة", S("t3", 11.5, align=1), W))
story.append(Spacer(1, 1.2 * cm))
NOTE("مشروع أكاديمي لمقرر نظم دعم القرار. هو محاكاة للدراسة فقط، ولا يعطي تعليمات إرسال حقيقية لسيارات الإسعاف.")
NOTE("البيانات المرفقة مع المشروع محاكاة (SIMULATED) وليست سجلات حقيقية. سكربتات تحميل بيانات نيويورك الحقيقية موجودة لكنها لم تُجرَّب لعدم وجود إنترنت وقت البناء.")
story.append(Spacer(1, 1 * cm))
T([["المحتوى", "الباب"], ["الفكرة والمشكلة", "1"], ["شكل المشروع ومسار البيانات", "2-3"], ["المصادر والمستودع و SQL و OLAP", "4-6"], ["التعلم الآلي", "7"],
   ["محرك القرار والتحسين وماذا لو", "8-10"], ["الـ API والواجهة", "11-12"], ["التشغيل خطوة بخطوة والاختبارات", "13-14"], ["القيود، الفريق، الأسئلة المتوقعة، المصطلحات", "15-18"]],
  [0.75, 0.25])
story.append(PageBreak())

H1("1. فكرة المشروع")
P("جهة إسعاف عندها عدد محدود من وحدات الاستجابة. الطلب يتغير حسب المنطقة واليوم والموسم والطقس، ولا أحد يعرف طلب الغد. المطلوب: كيف نوزع الوحدات، وكيف نبرر القرار لو التوقع طلع غلط؟")
P("المشروع يجاوب على ثلاثة أسئلة:")
B(["ماذا سيحدث؟ (تحليل تنبؤي): توقع عدد الحوادث لكل منطقة في اليوم التالي.",
   "ماذا نفعل؟ (تحليل وصفي): نقارن أربع طرق للتوزيع تحت ثلاث حالات للطلب ونختار الأنسب.",
   "لماذا هذا القرار؟ (التفسير): معايير القرار الأربعة، و SHAP لتفسير التوقع، وتحليل الحساسية."])
H2("المتطلبات الأكاديمية وأين تجدها")
T([["أين في المشروع", "المطلوب"],
   ["قسم المشكلة في هذا الدليل والتقرير", "مشكلة إدارية تحت عدم التأكد"],
   ["database/olap_queries.sql + views.sql", "SQL: SELECT و JOIN و GROUP BY ودوال التجميع"],
   ["قسم 6 + صفحة Data Explorer", "OLAP: Slice و Dice و Roll-up و Drill-down"],
   ["src/decision/analysis.py", "3 بدائل أو أكثر و 3 حالات طبيعة ومصفوفة عوائد (عندنا 4 بدائل)"],
   ["src/decision/criteria.py", "Maximin و Maximax و Minimax Regret و EMV"],
   ["صفحة Decision Analysis + PDF", "توصية إدارية مع التبرير"]], [0.42, 0.58])

H1("2. شكل المشروع")
T([["المحتوى", "المجلد"],
   ["سكربتات التحميل، المحاكاة، فحص جودة البيانات", "src/data"],
   ["تعريف الجداول، ETL، استعلامات OLAP، حفظ السيناريوهات", "src/etl"],
   ["هندسة الخصائص (lags وغيرها)", "src/features"],
   ["التدريب والتنبؤ و SHAP وتخزين النماذج", "src/models"],
   ["مصفوفة العوائد والمعايير والبدائل وماذا لو", "src/decision"],
   ["نموذج البرمجة الصحيحة (ILP) للبديل A4", "src/optimization"],
   ["واجهة FastAPI (المسارات والتحقق)", "backend"],
   ["واجهة Streamlit (10 صفحات)", "frontend"],
   ["سكربتات SQL Server و SQLite", "database"],
   ["100 اختبار آلي", "tests"],
   ["الوثائق والخطوط", "docs"]], [0.62, 0.38], ltr_cols=(1,))
P("القاعدة: مجلد src لا يستورد شيئا من الواجهة أو الـ API. الـ API يستدعي src فقط. الواجهة تكلم الـ API فقط. بهذا كل جزء يُختبر لوحده.")

H1("3. مسار البيانات")
flow = ["مصادر البيانات (NYC / NOAA / Census أو المحاكي)", "ملفات raw موحدة الشكل (CSV)", "بوابة جودة البيانات (13 فحص، ولو فشل واحد يتوقف الـ ETL)",
        "ETL: staging ثم الأبعاد ثم الحقائق", "مستودع نجمي (SQL Server أو SQLite)", "خصائص ثم نماذج التعلم الآلي", "محرك القرار + ILP", "FastAPI", "Streamlit"]
rows = [[s] for s in flow]
T(rows, [1.0], header=False)
P("كل رقم يظهر في الواجهة يأتي من استعلام SQL أو من مخرجات نموذج أو من محاكاة موسومة صراحة. الواجهة تضع وسما: تاريخي، تنبؤ نموذج، أو محاكاة.")

H1("4. مصادر البيانات")
T([["الحالة", "الاستخدام", "المصدر"],
   ["لم يُنفذ ولم يُتحقق من الأعمدة", "عدد الحوادث بالساعة والمنطقة ونوع النداء والخطورة وزمن الاستجابة", "NYC EMS Incident Dispatch (NYC Open Data)"],
   ["لم يُنفذ", "درجة الحرارة والمطر والثلج (محطة Central Park)", "NOAA CDO"],
   ["لم يُنفذ", "عدد السكان ومساحة المنطقة ومركزها", "Census ACS + Gazetteer"],
   ["مُشغَّل ومُختبر", "بيانات العرض: 12 منطقة، سنتان، 3.26 مليون حادث، seed = 42", "المحاكي src/data/simulate.py"]],
  [0.2, 0.5, 0.3], ltr_cols=(2,))
NOTE("قبل تشغيل بيانات حقيقية نفذ: python run.py schema. السكربت يحمل مخطط البيانات الحي ويتوقف إذا غيّرت نيويورك اسم عمود مطلوب. أسماء الأعمدة في السكربت من الذاكرة وليست مؤكدة.")
P("المحاكاة تضع أنماطا معروفة (يوم الأسبوع، ساعات اليوم، الموسم، أثر الحرارة، نمو مختلف لكل منطقة) كي يمكن اختبار كل مراحل المشروع. أي نتيجة عليها تثبت أن خط المعالجة سليم، ولا تصف الطلب الحقيقي في نيويورك.")

H1("5. المستودع (Star Schema)")
P("جدولا حقائق أساسيان وجدولا حقائق للقرار، مع أبعاد مشتركة:")
T([["الحبيبة (grain)", "الجدول"],
   ["تاريخ × ساعة × منطقة: عدد الحوادث، عالية الخطورة، متوسط الاستجابة", "FactHourlyDemand"],
   ["تاريخ × منطقة × نوع × خطورة: العدد ومتوسط الاستجابة", "FactEmergencyIncident"],
   ["سيناريو × بديل × منطقة: الوحدات، الطلب، غير المخدوم", "FactResourceAllocation"],
   ["سيناريو × بديل × حالة: العائد والندم والمعيار المختار", "FactDecisionAnalysis"],
   ["اليوم، الموقع، نوع الحادث (EMS/FIRE)، الطقس", "DimDate / DimLocation / DimIncidentType / DimWeather"],
   ["الموارد، السيناريو، البديل، حالة الطبيعة", "DimResource / DimScenario / DimAlternative / DimStateOfNature"],
   ["سجل مراجعة لكل تحليل يمر من الـ API", "AuditLog"]], [0.55, 0.45], ltr_cols=(1,))
P("الملخص: FactEmergencyIncident يحمل أعدادا مجمعة وليس حادثا واحدا في كل صف، لأن التجميع يتم على الخادم وقت التحميل لتجنب تحميل ملايين الصفوف.")
P("الـ views الجاهزة: vw_daily_demand (مدخل النماذج)، vw_monthly_demand، vw_area_summary، vw_incident_mix. مكتوبة بـ SQL قياسي يعمل على SQL Server و SQLite.")

H1("6. SQL و OLAP")
P("كل الاستعلامات في database/olap_queries.sql وتعمل على بيانات المستودع الفعلية، والواجهة تعرض نص الـ SQL المنفذ.")
_T([["الاستعلام", "الفكرة", "العملية"],
   ["olap_slice_year", "نثبت بعدا واحدا (السنة) ونعرض الشهر × المحافظة", "Slice"],
   ["olap_dice", "نقيد ثلاثة أبعاد: مدى تاريخ + محافظة + نوع حادث", "Dice"],
   ["olap_rollup_daily / monthly / subtotals", "ساعة ثم يوم ثم شهر، ومجاميع جزئية (سنة × محافظة) وإجمالي عام", "Roll-up"],
   ["olap_drill_city / borough / area / hour", "مدينة ثم محافظة ثم منطقة ثم ساعة", "Drill-down"],
   ["sql_group_aggregates وغيرها", "COUNT و SUM و AVG و MIN و MAX مع JOIN و GROUP BY و HAVING", "SQL الأساسي"]],
  [0.3, 0.5, 0.2])
P("الاختبارات تتأكد أن المستويات تتطابق: مجموع Roll-up اليومي = الشهري = الإجمالي العام = مجموع ملف CSV الأصلي.")
P("مثال من بيانات المحاكاة (إجمالي الحوادث حسب المحافظة): بروكلين 978,347 ثم برونكس 822,252 ثم كوينز 790,226 ثم مانهاتن 539,095 ثم ستاتن آيلاند 129,607.")

H1("7. التعلم الآلي")
H2("التقسيم والخصائص")
B(["التقسيم زمني وليس عشوائيا: تدريب حتى 2023-05-30، تحقق حتى 2023-09-14، اختبار من 2023-09-15 حتى 2023-12-31.",
   "الهدف: الطلب النسبي = عدد اليوم ÷ متوسط آخر 28 يوما، ثم يُحوَّل إلى عدد حوادث.",
   "الخصائص: يوم الأسبوع، الشهر، عطلة، lag1 و lag7 و lag14، متوسطات متحركة، الحرارة والمطر والثلج، كثافة السكان، رقم المنطقة.",
   "منع التسرب: كل lag ومتوسط متحرك يستخدم بيانات حتى اليوم السابق فقط، وفيه اختبار يثبت ذلك."])
H2("نموذج 1: التنبؤ بالطلب")
T([["WAPE", "RMSE", "MAE", "النموذج"],
   ["0.108", "53.01", "40.96", "Seasonal naive (t-7) - خط الأساس"],
   ["0.087", "42.87", "33.20", "Random Forest"],
   ["0.084", "41.36", "32.08", "XGBoost (الأفضل على التحقق)"]], [0.15, 0.15, 0.15, 0.55], ltr_cols=(0, 1, 2, 3))
P("WAPE = مجموع الأخطاء المطلقة ÷ مجموع القيم الفعلية. XGBoost خفّض الخطأ حوالي 22% عن خط الأساس، على بيانات محاكاة. هذا يثبت سلامة خط المعالجة لا أداء حقيقيا.")
H2("نموذج 2: تصنيف خطر الطلب (منخفض / عادي / مرتفع)")
P("التصنيف: أقل من المئين 20 للطلب النسبي في فترة التدريب = منخفض، أعلى من المئين 80 = مرتفع. أفضل نموذج XGBoost: Recall للمرتفع = 0.42 و macro F1 = 0.38.")
NOTE("المصنف ضعيف. الطلب النسبي لمتوسط 28 يوما معظمه ضوضاء. اقرأ التصنيف كإشارة مساعدة وليس كحكم.")
H2("نموذج 3: تجميع المناطق (K-Means)")
P("اختير k = 5 بأعلى silhouette وهو 0.29، أي تمايز ضعيف. الاستخدام وصفي فقط.")
H2("التفسير (SHAP)")
P("SHAP يبين كم ساهمت كل خاصية في رفع أو خفض توقع منطقة معينة، ومجموعها يساوي التوقع (وفيه اختبار). هذا يشرح النموذج، ولا يثبت أسبابا حقيقية للحوادث.")
P("الفاصل المعروض مع التوقع هو المئين 10 إلى 90 لأخطاء فترة التحقق. مؤشر تقريبي وليس ضمانا إحصائيا.")

H1("8. محرك القرار")
H2("البدائل والحالات")
T([["القاعدة", "البديل"],
   ["حصص ثابتة من أول 60 يوما في البيانات ولا تتحدث (خطة قديمة)", "A1 - توزيع ثابت"],
   ["نفس العدد في كل منطقة", "A2 - توزيع متساو"],
   ["الوحدات بنسبة الطلب المتوقع", "A3 - حسب الطلب"],
   ["نموذج ILP يأخذ الطلب المتوقع والخطر والتذبذب والعدالة", "A4 - محسّن حسب الخطر"]], [0.6, 0.4])
T([["مضاعف الطلب", "نسبة الأيام التاريخية", "التعريف", "الحالة"],
   ["0.889", "17.8%", "نسبة اليوم إلى اتجاهه المحلي أقل من 0.93", "S1 - طلب منخفض"],
   ["1.001", "65.1%", "بين 0.93 و 1.07", "S2 - طلب عادي"],
   ["1.111", "17.1%", "أكبر من 1.07", "S3 - طلب مرتفع"]], [0.17, 0.2, 0.43, 0.2], ltr_cols=(0, 1))
P("الاحتمالات هي نسب تكرار الأيام تاريخيا، ويمكن تغييرها من الواجهة. حدود 0.93 و 1.07 قرار تقديري موثق في docs/assumptions.md.")
H2("دالة المنفعة (العائد)")
CODEB("""served_i    = min(demand_i , capacity * units_i)
coverage    = sum(served) / sum(demand)
worst_area  = min_i ( served_i / demand_i )
utilization = sum(served) / (capacity * sum(units))
U = 100 * (0.5*coverage + 0.3*worst_area + 0.2*utilization)""")
P("كل المكونات نسب بلا وحدات بين 0 و 1، فلا نخلط وحدات مختلفة. العائد الأعلى أفضل. التكلفة لم تدخل الدالة لأن كل البدائل تنشر نفس عدد الوحدات. الأوزان تقديرية ويمكن تعديلها في src/config.py.")
P("سعة الوحدة تُحسب مرة واحدة من توقع اليوم التالي عند 60 وحدة وبنسبة استخدام 85%، ثم تثبت. لذلك نقص الوحدات يقلل السعة الكلية.")
H2("المعايير الأربعة")
T([["الفكرة", "المعيار"],
   ["المتشائم: نختار البديل الذي أسوأ عائد له هو الأعلى", "Maximin"],
   ["المتفائل: نختار البديل الذي أفضل عائد له هو الأعلى", "Maximax"],
   ["الندم = أفضل عائد في الحالة - عائد البديل. نختار أقل أقصى ندم", "Minimax Regret"],
   ["القيمة المتوقعة = مجموع (احتمال الحالة × العائد). نختار الأعلى", "EMV"]], [0.7, 0.3], ltr_cols=(1,))
H2("مثال محلول يدويا (من ملف الاختبارات)")
P("مصفوفة عوائد لثلاثة بدائل وثلاث حالات، والاحتمالات 0.2 و 0.5 و 0.3:")
T([["S3", "S2", "S1", "البديل"], ["150", "100", "50", "بديل 1"], ["120", "90", "80", "بديل 2"], ["70", "60", "100", "بديل 3"]], [0.25, 0.25, 0.25, 0.25], ltr_cols=(0, 1, 2))
B(["Maximin: أدنى القيم 50 و 80 و 60، فالأعلى هو بديل 2 (80).",
   "Maximax: أعلى القيم 150 و 120 و 100، فالأعلى هو بديل 1 (150).",
   "مصفوفة الندم (أعمدة الأفضل 100 و 100 و 150): الصف 1 = (50, 0, 0)، الصف 2 = (20, 10, 30)، الصف 3 = (0, 40, 80). أقصى ندم: 50 و 30 و 80، فالأقل هو بديل 2 (30).",
   "EMV: بديل 1 = 0.2×50 + 0.5×100 + 0.3×150 = 105، بديل 2 = 97، بديل 3 = 71. الأعلى بديل 1.",
   "النتيجة: المعايير اختلفت (بديل 2 و 1 و 2 و 1) لأن كل معيار يجاوب سؤالا مختلفا. البرنامج لا يجبرها على الاتفاق."])
H2("نتيجة التشغيل على بيانات المحاكاة (60 وحدة)")
T([["S3", "S2", "S1", "البديل"], ["93.91", "96.52", "95.14", "A1 ثابت"], ["85.97", "89.48", "91.21", "A2 متساو"], ["95.14", "96.52", "95.14", "A3 حسب الطلب"], ["97.34", "97.02", "95.14", "A4 محسّن ILP"]],
  [0.2, 0.2, 0.2, 0.4], ltr_cols=(0, 1, 2, 3))
P("المعايير الأربعة اختارت A4. متوسط غير المخدوم يوميا: A1 = 20 و A2 = 176 و A3 = 7 و A4 = 5 حادثا. اتفاق المعايير هنا ناتج عن أن A4 لا يخسر أمام أحد. في حالة تعادل (مثل S1 حيث الكل مخدوم) يُحسم التعادل بالأعلى EMV.")
NOTE("تنبيه أمانة علمية: A4 يستخدم نفس احتمالات الحالات التي يستخدمها EMV، فتفوقه جزئيا بحكم البناء. وفرقه عن A3 صغير (5 مقابل 7).")
H2("تحليل الحساسية والتوصية")
P("نغير احتمال الطلب المرتفع من 0 إلى 1 ونرى هل يتغير فائز EMV، ونرسم خريطة الفائز لكل خلطات الاحتمالات. الواجهة تعرض أيضا جدول لماذا لا بقية البدائل، ومعيارين إضافيين (Laplace و Hurwicz) خارج المطلوب. التوصية = البديل الذي اختارته أغلب المعايير الأربعة.")

H1("9. التحسين (ILP)")
P("المتغيرات: x_i عدد الوحدات الصحيح في المنطقة i. الدالة: تقليل مجموع (وزن الخطر × غير المخدوم) + حد عدالة (أكبر نسبة غير مخدومة) + تكلفة صغيرة لكل وحدة.")
B(["مجموع الوحدات ≤ المتاح.", "x_i عدد صحيح، وأكبر أو يساوي الحد الأدنى (افتراضيا 1 لكل منطقة).", "غير المخدوم u_i ≥ الطلب المخطط - السعة × x_i.",
   "وزن الخطر = 1 + α × احتمال الطلب المرتفع + β × التذبذب. الطلب المخطط = المتوقع + κ × (المرتفع - المتوقع)."])
P("القيم الافتراضية α = 1 و β = 0.5 و κ = 0.5 و μ = 0.5، وكلها قابلة للتعديل من الواجهة. الحل بمحلل CBC عبر PuLP (النسخة المثبتة 2.x لأن 3 و 4 غيّرتا الواجهة البرمجية).")
NOTE("لا توجد أزمنة سفر أو شبكة طرق. معنى التغطية هنا: الطلب ضمن السعة اليومية المحاكاة للوحدات المعينة.")
P("إن كان عدد الوحدات أقل من عدد المناطق × الحد الأدنى، يعيد النظام حالة غير ممكنة مع رسالة واضحة بدل أن يخفيها. لهذا السبب 8 وحدات على 12 منطقة غير ممكن.")

H1("10. محاكي ماذا لو")
P("يقارن سيناريو أساسي بسيناريو معدل ويعرض: الوحدات، الطلب، التوزيع قبل وبعد، مصفوفتي العوائد، وأي المعايير تغيرت، والتوصية.")
T([["ماذا يحدث", "الخيار"],
   ["التوقع ثابت، والتغيير افتراض فوقه (مضاعف الطقس: موجة حر 1.08، برد 1.04، مطر 1.03، عاصفة ثلج 0.97 - افتراضات توضيحية)", "assumption"],
   ["نموذج التعلم الآلي يتوقع من جديد بقيم الطقس المعدلة. لكن الأشجار لا تستقرئ خارج ما رأته في التدريب", "reforecast"]], [0.8, 0.2], ltr_cols=(1,))
P("النمو بنسبة مئوية وتعديل المناطق وتوفر الوحدات تُطبق دائما كافتراضات. الصفحة تقول صراحة هل استُخدم تنبؤ جديد أم لا. عرض المشروع الافتراضي: من 60 إلى 45 وحدة (-25%) مع طلب +30%.")
NOTE("المطلوب في التكليف 8 ثم 6 وحدات. مع 12 منطقة وحد أدنى وحدة لكل منطقة هذا غير ممكن، لذلك استخدمنا 60 ثم 45 (نفس نسبة التخفيض).")

H1("11. الـ API (FastAPI)")
P("التوثيق التفاعلي (Swagger): http://localhost:8000/docs . كل مسار فيه تحقق Pydantic وأخطاء واضحة (422 مدخل خاطئ، 404 غير موجود، 503 لا يوجد نموذج).")
T([["الوظيفة", "المسار"],
   ["حالة النظام ونسخة النموذج ونوع البيانات", "GET /api/v1/health"],
   ["ملخص تاريخي بفلاتر (SQL)", "GET /api/v1/incidents/summary"],
   ["المناطق", "GET /api/v1/locations"],
   ["توقع الطلب لعدة أيام", "GET /api/v1/forecast"],
   ["تصنيف الخطر لكل منطقة", "GET /api/v1/risk/areas"],
   ["مصفوفة العوائد", "GET /api/v1/decision/payoff-matrix"],
   ["التحليل الكامل والتوصية (ويحفظ السيناريو)", "POST /api/v1/decision/analyze"],
   ["التحسين ومقارنة البدائل", "POST /api/v1/allocation/optimize"],
   ["ماذا لو", "POST /api/v1/simulation/what-if"],
   ["مقاييس النماذج", "GET /api/v1/models/metrics"],
   ["إضافات: SHAP، OLAP، جودة البيانات، السيناريوهات، السجل، تقرير PDF", "/models/explain  /olap/{name}  /data/quality  /scenarios  /audit  /decision/report"]],
  [0.42, 0.58], ltr_cols=(1,))

H1("12. الواجهة (Streamlit)")
P("ثيم داكن (كحلي وفحمي مع سماوي وأحمر)، شريط أحمر يوضح أن البيانات محاكاة، وأوسمة لنوع كل رقم. مفتاح اللغة في الشريط الجانبي يترجم أسماء الصفحات والعناوين ومؤشرات الصفحة الرئيسية فقط، أما الرسوم والجداول والشرح الطويل فبالإنجليزية.")
T([["ما تعرضه", "الصفحة"],
   ["مؤشرات رئيسية، التاريخ مع توقع 7 أيام، خطر الغد، ملخص القرار", "Executive Overview"],
   ["فلاتر التاريخ والمحافظة والمنطقة والنوع، الاتجاهات، مكعب OLAP، استعلامات SQL", "Data Explorer"],
   ["الفعلي مقابل المتوقع، مقارنة النماذج، الجداول لكل منطقة", "Demand Forecasting"],
   ["خريطة الخطر، SHAP، التجمعات، النمط التاريخي", "Risk Analysis"],
   ["توزيع A1 إلى A4، غير المخدوم، نسبة التحسن", "Resource Allocation"],
   ["مصفوفة العوائد والندم، المعايير، التوصية، الحساسية، تقرير PDF", "Decision Analysis"],
   ["قبل وبعد، تغير القرار، حفظ السيناريو", "What-if Simulator"],
   ["المقاييس، مصفوفة الالتباس، الأهمية، حدود النموذج", "Model Performance"],
   ["نتائج فحوص الجودة ومعلومات المصدر", "Data Quality"],
   ["مقارنة السيناريوهات المحفوظة وسجل التشغيل", "Scenarios & Audit"]], [0.65, 0.35], ltr_cols=(1,))

H1("13. التشغيل خطوة بخطوة (Windows)")
P("افتح CMD داخل مجلد المشروع:")
CODEB("""python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python run.py start""")
B(["python run.py start: نافذة واحدة. يبني البيانات والنماذج في أول مرة (حوالي 30 ثانية) ثم يشغل الـ API والواجهة معا. الواجهة على localhost:8501 والـ API على localhost:8000/docs. Ctrl+C يوقف الاثنين.",
   "الطريقة المقسمة: python run.py all يعمل مرة واحدة وينتهي وحده (يبني البيانات والمستودع والنماذج). بعده python run.py api في نافذة و python run.py app في نافذة ثانية، وكل منهما يبقى شغالا. لذلك تحتاج نافذتين.",
   "python run.py demo: اختياري، يطبع سيناريو العرض خطوة خطوة بلا واجهة ويكتب docs/demo_output.md.",
   "pytest -q: اختياري، يشغل 100 اختبار آلي في حوالي دقيقة، وآخر سطر يجب أن يكون 100 passed.",
   "إعداد قاعدة البيانات: لا تحتاجه. المشروع يستخدم ملف SQLite محلي ينشئه run.py all. استخدمه فقط إذا طلب المقرر SQL Server.",
   "البيانات الحقيقية: اختياري ولم نجربه بسبب عدم وجود إنترنت. الترتيب: schema ثم acquire_ems ثم acquire_weather ثم acquire_census ثم etl ثم train."])
NOTE("إن فشل التثبيت عند pyodbc احذف سطره من requirements.txt (لا تحتاجه إلا مع SQL Server). استخدم Python 3.11 أو 3.12. وإذا ظهر ModuleNotFoundError فالبيئة لم تُفعَّل أو التثبيت تم في Python آخر.")
H2("استخدام بيانات حقيقية")
CODEB("""python run.py schema
python -m src.data.acquire_ems --start 2022-01-01 --end 2024-01-01
set NOAA_CDO_TOKEN=your_token
python -m src.data.acquire_weather --start 2022-01-01 --end 2023-12-31
python -m src.data.acquire_census
python run.py etl
python run.py train""")
P("البيانات الحقيقية فيها حوالي 200 رمز بريدي بدل 12 منطقة، فتحتاج وحدات أكثر (الحد الأدنى وحدة لكل منطقة)، وراجع صفحة Data Quality قبل الاعتماد على النتائج.")
H2("SQL Server")
P("شغّل حاوية SQL Server (docker compose up -d) أو استخدم خادمك، وثبّت ODBC Driver 18، أنشئ قاعدة SentinelDW، ثم ضع DATABASE_URL في ملف .env كما في .env.example وشغّل python run.py etl. سكربتات T-SQL (schema.sql و staging.sql) لم تُنفذ على SQL Server أثناء البناء، فجرّبها وبلّغ عن أي خطأ.")

H1("14. الاختبارات")
T([["ما يغطيه", "العدد", "الملف"],
   ["جودة البيانات، تجميع صحيح، توقيع المحاكاة", "7", "test_data.py"],
   ["ETL ومطابقة مستويات OLAP", "7", "test_etl_olap.py"],
   ["المعايير بمصفوفة محلولة يدويا، الاحتمالات الخاطئة، التعادل", "20", "test_decision.py"],
   ["قيود ILP وعدم الإمكان والمقارنة", "11", "test_optimization.py"],
   ["عدم تسرب الخصائص، التقسيم الزمني، التنبؤ، SHAP، التدريب", "12", "test_ml.py"],
   ["كل مسارات الـ API صحيحة وخاطئة", "22", "test_api.py"],
   ["كل صفحات الواجهة، والعربية، وخطأ الـ API، والمدخلات", "21", "test_frontend.py"]], [0.55, 0.12, 0.33], ltr_cols=(2,))
P("المجموع 100 اختبار نجحت على نسخة نظيفة أعيد بناؤها من الصفر وأعطت نفس الأرقام. غير مختبر: SQL Server، سكربتات التحميل الحقيقية، وشكل الصفحات في المتصفح (لا توجد لقطات شاشة).")

H1("15. القيود")
B(["بيانات العرض محاكاة، والمقاييس تصف خط المعالجة لا الواقع.", "سكربتات التحميل الحقيقية وأسماء الأعمدة لم تُجرَّب.", "الطقس المستقبلي = متوسط مناخي أو قيمة سيناريو، وليس نشرة جوية.",
   "نماذج الأشجار لا تستقرئ خارج نطاق التدريب (موجة حر في الشتاء تغير قليلا).", "المصنف والتجميع ضعيفان.", "السعة لكل وحدة افتراض معاير، ولا توجد أزمنة سفر.",
   "أوزان المنفعة وحدود الحالات قرارات تقديرية والنتائج تعتمد عليها.", "التوقع يومي لكل منطقة فقط."])

H1("16. توزيع الفريق المقترح")
T([["الملفات", "المسؤولية", "العضو"],
   ["src/data, src/etl, database", "البيانات و SQL Server والنجمة و OLAP و ETL", "العضو 1: [الاسم]"],
   ["src/features, src/models", "الاستكشاف والخصائص والتنبؤ والتصنيف و SHAP", "العضو 2: [الاسم]"],
   ["src/decision, src/optimization", "العوائد والمعايير و EMV و ILP", "العضو 3: [الاسم]"],
   ["backend", "FastAPI والتحقق واختبارات الواجهة الخلفية", "العضو 4: [الاسم]"],
   ["frontend, docs", "Streamlit والرسوم وماذا لو والتكامل والتوثيق", "العضو 5: [الاسم]"]], [0.28, 0.45, 0.27], ltr_cols=(0,))
P("اكتبوا أسماءكم بأنفسكم. وكل عضو يجب أن يعرف يشرح مصفوفة العوائد والندم والمعايير الأربعة.")

H1("17. أسئلة متوقعة في المناقشة")
qa = [
    ("لماذا بيانات محاكاة؟", "لعدم وجود إنترنت وقت البناء. المحاكاة بنفس شكل الملفات الحقيقية، وموسومة SIMULATED، وسكربتات التحميل الحقيقي جاهزة."),
    ("لماذا تقسيم زمني للبيانات؟", "التنبؤ يعتمد على الزمن. التقسيم العشوائي يجعل النموذج يرى المستقبل أثناء التدريب فتظهر نتائج أحسن من الحقيقة."),
    ("ما هو الـ data leakage وكيف منعتموه؟", "استخدام معلومة غير متاحة وقت التنبؤ. كل lag ومتوسط يُحسب بإزاحة يوم على الأقل، وفيه اختبار يغير قيمة اليوم ولا تتغير خصائصه."),
    ("لماذا WAPE؟", "لأنه نسبي ويتحمل اختلاف حجم المناطق، وسهل الشرح: نسبة الخطأ الكلي إلى الطلب الكلي."),
    ("لماذا اختلفت المعايير في المثال؟", "Maximin يحمي الأسوأ، Maximax يراهن على الأفضل، Minimax Regret يقلل الفرصة الضائعة، EMV يستخدم الاحتمالات. كل واحد سؤال مختلف."),
    ("من أين جاءت الاحتمالات؟", "من نسبة الأيام التاريخية في كل حالة (17.8% و 65.1% و 17.1%). وتحليل الحساسية يبين هل القرار يتغير لو اختلفت."),
    ("كيف عرفتم الحالات الثلاث؟", "نسبة الطلب اليومي للمدينة إلى اتجاهه المحلي بعد إزالة أثر يوم الأسبوع، وحدود 0.93 و 1.07. الحدود قرار تقديري موثق."),
    ("لماذا هذه الأوزان في دالة المنفعة؟", "اجتهاد: التغطية الأهم (0.5) ثم عدالة أسوأ منطقة (0.3) ثم الكفاءة (0.2). تُعدل في config وتؤثر على النتائج."),
    ("ما الفرق بين التنبؤ والتحسين؟", "التنبؤ يقدر الطلب. التحسين يوزع الوحدات المحدودة بأفضل شكل بناء على الطلب والخطر والقيود."),
    ("هل SHAP يثبت سبب زيادة الحوادث؟", "لا. يشرح كيف وصل النموذج لرقمه فقط."),
    ("لماذا 60 وحدة ثم 45 وليس 8 ثم 6؟", "12 منطقة تحتاج وحدة على الأقل لكل منها، فـ 8 غير ممكنة. النظام يعرض ذلك كحالة غير ممكنة."),
    ("هل A4 أفضل دائما؟", "ليس بالضرورة. هنا فاز لأنه يخطط بنفس الاحتمالات ويقيم على كل الحالات، وفرقه عن A3 صغير. تغيير الأوزان أو الاحتمالات قد يغير الفائز."),
    ("هل يمكن استخدامه فعليا في الطوارئ؟", "لا. هو محاكاة أكاديمية بوحدات افتراضية وبلا أزمنة سفر ولا بيانات أسطول حقيقية."),
]
for q, a in qa:
    story.append(KeepTogether([ar("س: " + q, ST["h2"], W), ar("ج: " + a, ST["body"], W), Spacer(1, 3)]))

H1("18. مصطلحات")
T([["المعنى", "المصطلح"],
   ["جدول مركزي للقياسات (حوادث) محاط بجداول أوصاف (تاريخ، موقع)", "Star Schema"],
   ["تحليل متعدد الأبعاد على المكعب", "OLAP"],
   ["تجميع بيانات من مصدر إلى المستودع: استخراج وتحويل وتحميل", "ETL"],
   ["عائد البديل في حالة طبيعة معينة", "Payoff"],
   ["الفرق بين أفضل عائد في الحالة وعائد البديل", "Regret"],
   ["القيمة المتوقعة باحتمالات الحالات", "EMV"],
   ["نموذج رياضي بمتغيرات صحيحة وقيود وهدف", "ILP"],
   ["نسبة الخطأ المطلق الكلي إلى الطلب الكلي", "WAPE"],
   ["Recall: نسبة الحالات المرتفعة الحقيقية التي اكتشفها النموذج", "Recall"],
   ["مقياس لوضوح تجمعات K-Means من -1 إلى 1", "Silhouette"],
   ["طريقة لتفسير مساهمة الخصائص في توقع واحد", "SHAP"],
   ["معلومة من المستقبل دخلت التدريب بالخطأ", "Data leakage"]], [0.7, 0.3], ltr_cols=(1,))

out = ROOT / "docs" / "SENTINEL_Arabic_Guide.pdf"
doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
                      title="SENTINEL - دليل المشروع", author="SENTINEL team")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=footer)])
doc.build(story)
print("written", out)
