"""English/Arabic support.

`tr(key, lang)`   short keys for page titles and Executive Overview KPIs.
`install()`       wraps Streamlit text and widget functions once per process so that any literal English UI string found in
                  AR below is shown in Arabic when the language switch is set to Arabic. Strings that contain numbers built at
                  run time (f-strings), chart titles and table contents stay in English.
"""
from __future__ import annotations

import functools
import re

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

T = {
    "en": {"overview": "Executive Overview", "explorer": "Data Explorer", "forecast": "Demand Forecasting", "risk": "Risk Analysis",
           "allocation": "Resource Allocation", "decision": "Decision Analysis", "whatif": "What-if Simulator", "models": "Model Performance",
           "quality": "Data Quality", "scenarios": "Scenarios & Audit", "total_incidents": "Total incidents (historical)",
           "areas": "Geographical areas", "avg_response": "Avg response time", "pred_demand": "Predicted demand (next day)",
           "high_areas": "High-demand areas", "resources": "Resources (simulated)", "recommended": "Recommended alternative",
           "language": "Language", "run": "Run analysis"},
    "ar": {"overview": "نظرة عامة", "explorer": "استكشاف البيانات", "forecast": "التنبؤ بالطلب", "risk": "تحليل المخاطر",
           "allocation": "توزيع الموارد", "decision": "تحليل القرار", "whatif": "محاكي ماذا لو", "models": "أداء النماذج",
           "quality": "جودة البيانات", "scenarios": "السيناريوهات والسجل", "total_incidents": "إجمالي الحوادث (تاريخي)",
           "areas": "المناطق الجغرافية", "avg_response": "متوسط زمن الاستجابة", "pred_demand": "الطلب المتوقع (اليوم التالي)",
           "high_areas": "مناطق الطلب المرتفع", "resources": "الموارد (محاكاة)", "recommended": "البديل الموصى به",
           "language": "اللغة", "run": "تشغيل التحليل"},
}

AR = {
    # sidebar / tags
    "Emergency response decision support · academic simulation": "دعم قرار الاستجابة للطوارئ · محاكاة أكاديمية",
    "Filters": "الفلاتر", "Historical": "تاريخي", "Model prediction": "تنبؤ النموذج", "Simulation": "محاكاة",
    "The warehouse or the models are not ready yet.": "المستودع أو النماذج غير جاهزة بعد.",
    # overview
    "from the warehouse dimension": "من أبعاد المستودع", "mean of recorded response times": "متوسط أزمنة الاستجابة المسجلة",
    "classifier output for the next day": "مخرجات المصنف لليوم التالي", "default simulated fleet": "الأسطول المحاكى الافتراضي",
    "Citywide demand: history and 7-day forecast": "طلب المدينة: التاريخ وتوقع 7 أيام", "Next-day risk by area": "خطر اليوم التالي لكل منطقة",
    "Incidents by borough": "الحوادث حسب المحافظة", "Hourly profile": "التوزيع على ساعات اليوم", "Decision summary": "ملخص القرار",
    # shared scenario form
    "Available units (simulated)": "الوحدات المتاحة (محاكاة)", "Unit availability %": "نسبة توفر الوحدات %", "Demand growth %": "نمو الطلب %",
    "Weather scenario": "سيناريو الطقس", "Weather handling": "طريقة معالجة الطقس", "Planning day (forecast step)": "يوم التخطيط (خطوة التنبؤ)",
    "Regional demand distribution (optional multipliers)": "توزيع الطلب على المناطق (مضاعفات اختيارية)", "Areas to adjust": "المناطق المراد تعديلها",
    "State probabilities (default: historical frequencies)": "احتمالات الحالات (الافتراضي: التكرارات التاريخية)",
    "Override probabilities": "تغيير الاحتمالات", "P(S1 Low)": "احتمال S1 (منخفض)", "P(S3 High)": "احتمال S3 (مرتفع)",
    # explorer
    "Date range": "الفترة الزمنية", "Borough": "المحافظة", "Area": "المنطقة", "Incident type": "نوع الحادث", "Pick an end date.": "اختر تاريخ النهاية.",
    "No incidents match these filters.": "لا توجد حوادث تطابق هذه الفلاتر.", "Incidents": "الحوادث", "High severity": "خطورة عالية", "Areas": "المناطق",
    "Avg response": "متوسط الاستجابة", "Trends": "الاتجاهات", "Hour of day": "ساعة اليوم", "Geography": "الجغرافيا", "Incident types": "أنواع الحوادث",
    "OLAP cube": "مكعب OLAP", "SQL queries": "استعلامات SQL", "Operation": "العملية", "Year": "السنة", "Level": "المستوى", "Query": "الاستعلام",
    "Borough (dice)": "المحافظة (Dice)", "Incident type (dice)": "نوع الحادث (Dice)", "SQL executed": "الـ SQL المنفذ",
    "Every result below is a SQL query on the star schema (database/olap_queries.sql). The SQL text is shown.":
        "كل نتيجة هنا هي استعلام SQL على المستودع النجمي (database/olap_queries.sql) ويظهر نص الاستعلام.",
    "No incident-type data for this filter.": "لا توجد بيانات أنواع حوادث لهذا الفلتر.",
    "The dice selection is empty (for real data use a call type that exists).": "اختيار Dice فارغ (في البيانات الحقيقية استخدم نوع نداء موجودا).",
    # forecasting
    "Forecast horizon (days)": "أفق التنبؤ (أيام)", "Weather scenario for forecast days": "سيناريو الطقس لأيام التنبؤ", "Forecast": "التنبؤ",
    "Actual vs predicted (test period)": "الفعلي مقابل المتوقع (فترة الاختبار)", "Model comparison": "مقارنة النماذج", "Area table": "جدول المناطق",
    "The band is the empirical 10th–90th percentile of validation errors (summed across areas when several are shown, so it is only indicative).":
        "الشريط هو المئين 10 إلى 90 لأخطاء التحقق (يُجمع عبر المناطق عند عرض عدة مناطق، فهو تقريبي فقط).",
    # risk
    "Planning day": "يوم التخطيط",
    "Circle size = forecast incidents, colour = predicted risk class. Locations of simulated areas are approximate.":
        "حجم الدائرة = الحوادث المتوقعة، واللون = فئة الخطر المتوقعة. مواقع المناطق المحاكاة تقريبية.",
    "Historical pattern for an area": "النمط التاريخي للمنطقة", "Why this forecast? (SHAP)": "لماذا هذا التوقع؟ (SHAP)",
    "SHAP shows how the model arrived at the next-day number for this area. It describes the model, it is not proof of cause.":
        "يوضح SHAP كيف وصل النموذج إلى رقم اليوم التالي لهذه المنطقة. هو يشرح النموذج وليس دليلا على السبب.",
    "Area clusters (K-Means)": "تجمعات المناطق (K-Means)",
    # allocation
    "Run optimization": "تشغيل التحسين", "Units deployed (A4)": "الوحدات المنشورة (A4)", "Expected unserved (A4)": "المتوقع غير المخدوم (A4)",
    "Expected coverage (A4)": "التغطية المتوقعة (A4)", "incidents/day, probability-weighted": "حادثا/يوم، موزون بالاحتمالات",
    "Units per area": "الوحدات لكل منطقة", "ILP parameters (A4)": "معاملات ILP (للبديل A4)", "α weight of P(high)": "α وزن احتمال الطلب المرتفع",
    "β weight of volatility": "β وزن التذبذب", "κ risk buffer toward high state": "κ هامش الخطر نحو الحالة المرتفعة", "μ equity weight": "μ وزن العدالة",
    "Set the parameters and press **Run optimization**.": "اضبط المعاملات ثم اضغط **تشغيل التحسين**.",
    "Unserved demand by area (normal-demand state)": "الطلب غير المخدوم لكل منطقة (حالة الطلب العادي)", "Comparison by indicator": "المقارنة حسب المؤشر",
    # decision
    "Save this run as scenario (optional)": "احفظ هذا التشغيل كسيناريو (اختياري)", "Run decision analysis": "تشغيل تحليل القرار",
    "Alternatives and states of nature": "البدائل وحالات الطبيعة", "Decision criteria": "معايير القرار", "Payoff matrix": "مصفوفة العوائد",
    "Regret matrix": "مصفوفة الندم", "Calculation details": "تفاصيل الحساب", "Why not the other alternatives?": "لماذا لا بقية البدائل؟",
    "**Why the criteria can differ**": "**لماذا قد تختلف المعايير**",
    "Sensitivity to the probability of High demand": "الحساسية لاحتمال الطلب المرتفع",
    "Press **Run decision analysis**.": "اضغط **تشغيل تحليل القرار**.", "Download PDF report": "تحميل تقرير PDF",
    "States are derived from history: a day is Low/High when citywide demand is below/above its local trend by the documented threshold (see docs/assumptions.md). Probabilities are the share of historical days.":
        "الحالات مشتقة من التاريخ: اليوم منخفض أو مرتفع عندما يقل أو يزيد طلب المدينة عن اتجاهه المحلي بالحد الموثق (docs/assumptions.md). الاحتمالات هي نسبة الأيام التاريخية.",
    "The EMV winner does not change for any P(High) from 0 to 1 (other probabilities scaled proportionally).":
        "فائز EMV لا يتغير لأي احتمال للطلب المرتفع من 0 إلى 1 (باقي الاحتمالات تتناسب).",
    "Decision under uncertainty: 4 alternatives × 3 states of nature. Higher payoff = better (utility 0–100).":
        "قرار تحت عدم التأكد: 4 بدائل × 3 حالات طبيعة. العائد الأعلى أفضل (منفعة 0–100).",
    "Units are simulated response units. Capacity per unit is calibrated once on the baseline forecast, so fewer units means less capacity.":
        "الوحدات هنا وحدات استجابة محاكاة. سعة الوحدة تُعاير مرة واحدة على التنبؤ الأساسي، فنقص الوحدات يعني سعة أقل.",
    "Compare a baseline with a changed scenario. The page says whether the ML model predicted again or whether the change is an assumption on a fixed prediction.":
        "قارن سيناريو أساسيا بسيناريو معدل. توضح الصفحة هل أعاد نموذج التعلم الآلي التنبؤ أم أن التغيير افتراض فوق تنبؤ ثابت.",
    # what-if
    "#### Baseline": "#### الأساس", "#### Scenario": "#### السيناريو", "Save the scenario as (optional)": "احفظ السيناريو باسم (اختياري)",
    "Run what-if": "تشغيل ماذا لو", "Clear": "مسح", "Units (effective)": "الوحدات (الفعلية)", "City demand / day": "طلب المدينة / يوم",
    "Recommendation": "التوصية", "Allocation before and after (A4, risk-based ILP)": "التوزيع قبل وبعد (A4، ILP حسب الخطر)",
    "Payoff matrices": "مصفوفات العوائد", "Decision changes": "تغيرات القرار", "Scenario recommendation": "توصية السيناريو",
    "Defaults reproduce the demo: units 60 → 45 (−25%) and demand +30%.": "القيم الافتراضية تعيد العرض: الوحدات 60 ← 45 (−25%) والطلب +30%.",
    "Expected unserved demand and coverage, all alternatives": "الطلب غير المخدوم المتوقع والتغطية لكل البدائل",
    # models
    "Forecasting": "التنبؤ", "Risk classification": "تصنيف الخطر", "Clustering": "التجميع", "Explainability": "قابلية التفسير", "Limitations": "القيود",
    "Model": "النموذج", "Model version": "نسخة النموذج", "Training period": "فترة التدريب", "Validation": "التحقق", "Test": "الاختبار",
    "Importance and SHAP show what the model used, not what causes emergencies.": "الأهمية و SHAP تبين ما استخدمه النموذج وليس أسباب الطوارئ.",
    "- Area-level daily forecasts only; no incident-level or intra-day prediction.\n- Resource model is a simulation with a documented capacity assumption; no travel times.":
        "- تنبؤات يومية على مستوى المنطقة فقط، بلا تنبؤ لحادث منفرد أو داخل اليوم.\n- نموذج الموارد محاكاة بافتراض سعة موثق، وبلا أزمنة سفر.",
    # quality / scenarios
    "Overall": "الإجمالي", "Hourly rows": "الصفوف بالساعة", "Period": "الفترة", "Source": "المصدر", "Checks": "الفحوص",
    "The ETL stops if any check fails (quality gate). Results come from data/processed/data_quality.json written by src/data/quality.py.":
        "يتوقف الـ ETL إذا فشل أي فحص (بوابة الجودة). النتائج من data/processed/data_quality.json الذي يكتبه src/data/quality.py.",
    "Saved scenarios": "السيناريوهات المحفوظة", "Audit log (every API analysis run)": "سجل المراجعة (كل تحليل يمر عبر الـ API)",
    "No saved scenarios yet. Run a decision analysis or what-if and fill in 'Save as'.": "لا توجد سيناريوهات محفوظة. شغّل تحليل قرار أو ماذا لو واكتب اسما للحفظ.",
    "Compare scenarios (up to 3)": "قارن السيناريوهات (حتى 3)", "No runs logged yet.": "لا توجد عمليات مسجلة بعد.",
}
_TAG = re.compile(r'^(<span class="sent-tag[^>]*>)(.*?)(</span>)\s*(.*)$', re.S)
NAMES = ("title", "header", "subheader", "caption", "markdown", "info", "warning", "error", "success", "button", "expander", "checkbox",
         "selectbox", "slider", "number_input", "radio", "multiselect", "text_input", "download_button", "date_input", "tabs")


def tr(key: str, lang: str = "en") -> str:
    return T.get(lang, T["en"]).get(key, T["en"].get(key, key))


def translate(text: str) -> str:
    """English -> Arabic for known literal strings. Handles a leading tag span. Unknown strings are returned unchanged."""
    if text in AR:
        return AR[text]
    m = _TAG.match(text)
    if m:
        tag, inner, close, rest = m.groups()
        return f"{tag}{AR.get(inner, inner)}{close} {AR.get(rest, rest)}"
    return text


def _active() -> bool:
    try:
        return st.session_state.get("lang") == "ar"
    except Exception:
        return False


def _wrap(fn, is_method: bool):
    @functools.wraps(fn)
    def inner(*a, **k):
        if _active():
            i = 1 if is_method else 0
            if len(a) > i:
                first = a[i]
                if isinstance(first, str):
                    a = a[:i] + (translate(first),) + a[i + 1:]
                elif isinstance(first, (list, tuple)) and first and all(isinstance(x, str) for x in first) and fn.__name__ == "tabs":
                    a = a[:i] + ([translate(x) for x in first],) + a[i + 1:]
        return fn(*a, **k)
    inner._sentinel_wrapped = True
    return inner


def install() -> None:
    """Idempotent: safe to call on every script run."""
    for name in NAMES:
        f = getattr(st, name, None)
        if f is not None and not getattr(f, "_sentinel_wrapped", False):
            setattr(st, name, _wrap(f, False))
        m = getattr(DeltaGenerator, name, None)
        if m is not None and not getattr(m, "_sentinel_wrapped", False):
            setattr(DeltaGenerator, name, _wrap(m, True))
