"""
src/mining.py
=============
Lab 5 ("Asking the warehouse questions"), mining half, applied to this project.

Trains a small decision tree on the same prediction question the campaign
raises - will this customer subscribe? - and then shows why the headline
accuracy number is worthless on its own, because 88.7% of the calls end in
"no".

    python src/mining.py

Three models are compared on the same split:
  1. the lazy baseline: predict "no" for everybody
  2. a depth-3 tree on features that exist BEFORE the call
  3. the same tree with `duration` added, to show the leak Lab 4 found
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pandas as pd
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "database" / "bank_dss.duckdb"
OUT = ROOT / "analysis" / "mining_results.md"

NUMERIC = ["age", "attempts", "previous", "pdays_days", "euribor3m", "emp_var_rate",
           "cons_price_idx", "cons_conf_idx", "nr_employed"]
CATEGORICAL = ["job", "marital", "education", "default_flag", "housing", "loan",
               "contact", "month", "day_of_week", "poutcome", "never_contacted"]


def load() -> pd.DataFrame:
    con = duckdb.connect(str(DB), read_only=True)
    df = con.execute("""
        SELECT age, job, marital, education, default_flag, housing, loan, contact,
               month, day_of_week, duration, attempts, pdays, previous, poutcome,
               emp_var_rate, cons_price_idx, cons_conf_idx, euribor3m, nr_employed,
               converted
        FROM campaign
    """).df()
    con.close()
    df["never_contacted"] = (df["pdays"] == 999).map({True: "yes", False: "no"})
    df["pdays_days"] = df["pdays"].where(df["pdays"] != 999, 0)
    return df


def build_xy(df: pd.DataFrame, with_duration: bool):
    cats = CATEGORICAL + ([] if not with_duration else [])
    X = pd.get_dummies(df[CATEGORICAL + NUMERIC], columns=cats, drop_first=False)
    if with_duration:
        X = X.assign(duration=df["duration"])
    return X, df["converted"]


def score(name, model, X_te, y_te, lazy_acc, lines, extra=None):
    pred = model.predict(X_te)
    acc = accuracy_score(y_te, pred)
    rec = recall_score(y_te, pred, zero_division=0)
    prec = precision_score(y_te, pred, zero_division=0)
    cm = confusion_matrix(y_te, pred)
    tp = int(cm[1, 1]); fn = int(cm[1, 0]); fp = int(cm[0, 1]); tn = int(cm[0, 0])
    lines.append(f"### {name}\n")
    lines.append(f"- accuracy: **{acc:.4f}** (lazy baseline {lazy_acc:.4f})")
    lines.append(f"- recall on subscribers: **{rec:.4f}**  (lazy baseline 0.0000)")
    lines.append(f"- precision on subscribers: {prec:.4f}")
    lines.append(f"- confusion matrix: TP {tp}, FN {fn}, FP {fp}, TN {tn}")
    lines.append("")
    lines.append("```")
    lines.append(classification_report(y_te, pred, target_names=["no", "yes"], zero_division=0).rstrip())
    lines.append("```")
    lines.append("")
    return {"name": name, "accuracy": acc, "recall": rec, "precision": prec,
            "tp": tp, "fn": fn, "fp": fp, "tn": tn}


def main() -> None:
    df = load()
    rate = df["converted"].mean()
    lines = ["# Lab 5 - The mining half: a tree, and the accuracy trap\n"]
    lines.append(f"{len(df):,} calls, {int(df['converted'].sum()):,} subscriptions, "
                 f"so the positive class is **{rate * 100:.2f}%** of the file. "
                 "That single number is what makes accuracy useless on its own.\n")

    X, y = build_xy(df, with_duration=False)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.30, random_state=42, stratify=y)
    lazy_acc = float((y_te == 0).mean())
    lines.append(f"Split: 70/30 stratified, random_state 42 -> {len(X_tr):,} train, {len(X_te):,} test. "
                 f"Features available **before** the call only; `duration` is excluded because "
                 f"Lab 4 showed it is only known after the outcome.\n")

    results = []
    model = DecisionTreeClassifier(max_depth=3, random_state=42)
    model.fit(X_tr, y_tr)
    results.append(score("Depth-3 tree, no leakage", model, X_te, y_te, lazy_acc, lines))
    rules = export_text(model, feature_names=list(X.columns), max_depth=3)
    lines.append("### What the tree actually learned\n")
    lines.append("```")
    lines.append(rules.rstrip())
    lines.append("```")
    lines.append("")

    bal = DecisionTreeClassifier(max_depth=3, random_state=42, class_weight="balanced")
    bal.fit(X_tr, y_tr)
    results.append(score("Depth-3 tree, class_weight='balanced'", bal, X_te, y_te, lazy_acc, lines))

    Xd, yd = build_xy(df, with_duration=True)
    Xd_tr, Xd_te, yd_tr, yd_te = train_test_split(Xd, yd, test_size=0.30, random_state=42, stratify=yd)
    leaky = DecisionTreeClassifier(max_depth=3, random_state=42)
    leaky.fit(Xd_tr, yd_tr)
    results.append(score("Depth-3 tree, `duration` added (the leak)", leaky, Xd_te, yd_te,
                         float((yd_te == 0).mean()), lines))

    lines.append("## The comparison that matters\n")
    lines.append("| model | accuracy | recall on subscribers | precision on subscribers |")
    lines.append("|---|---:|---:|---:|")
    lines.append(f"| lazy baseline (predict 'no') | {lazy_acc:.4f} | 0.0000 | undefined |")
    for r in results:
        lines.append(f"| {r['name']} | {r['accuracy']:.4f} | {r['recall']:.4f} | {r['precision']:.4f} |")
    lines.append("")

    best_honest = results[0]
    lines.append("## Reading it honestly\n")
    lines.append(f"- The lazy model scores {lazy_acc:.4f} by learning nothing. The honest tree scores "
                 f"{best_honest['accuracy']:.4f}, which is **{'higher' if best_honest['accuracy'] > lazy_acc else 'lower'}** "
                 f"than doing nothing.")
    lines.append(f"- On the job the model exists for - finding the customers who will subscribe - the tree catches "
                 f"{best_honest['tp']} of the {best_honest['tp'] + best_honest['fn']} subscribers in the test set "
                 f"({best_honest['recall'] * 100:.1f}%), and the lazy model catches none.")
    lines.append(f"- Adding `duration` pushes accuracy to {results[2]['accuracy']:.4f}, but that number is not "
                 "available at decision time: you only know how long the call lasted after you made it. "
                 "This is the same column Lab 4 flagged, and it is why the deployed model excludes it.")
    lines.append("- The tree is shallow on purpose. A deeper tree fits the training sample and tells the "
                 "manager nothing they can repeat out loud.\n")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
