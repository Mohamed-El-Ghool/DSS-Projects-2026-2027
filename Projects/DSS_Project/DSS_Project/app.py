"""DSS live demo window. Run: python app.py"""
import tkinter as tk
from tkinter import ttk, messagebox
import dss

db = dss.build_db()
root = tk.Tk(); root.title("Smart Inventory DSS")
names = [p[1] for p in dss.PRODUCTS]
tk.Label(root, text="Product").grid(row=0, column=0, padx=8, pady=4, sticky="w")
box = ttk.Combobox(root, values=names, state="readonly"); box.grid(row=0, column=1, padx=8)
entries = []
for i, label in enumerate(["Price", "Cost", "P(Low)", "P(Medium)", "P(High)"], 1):
    tk.Label(root, text=label).grid(row=i, column=0, padx=8, sticky="w")
    e = tk.Entry(root); e.grid(row=i, column=1, pady=2); entries.append(e)
out = tk.Text(root, width=62, height=14); out.grid(row=7, column=0, columnspan=2, padx=8, pady=8)

def load(_=None):
    p = dss.PRODUCTS[box.current()]
    for e, v in zip(entries, [p[2], p[3]] + [round(x, 3) for x in dss.probabilities(db, p[0])]):
        e.delete(0, "end"); e.insert(0, v)

def run():
    try:
        price, cost, *pr = [float(e.get()) for e in entries]
        if min(pr) < 0 or abs(sum(pr) - 1) > 0.01:
            raise ValueError
    except ValueError:
        messagebox.showerror("Input", "Enter numbers; probabilities must add up to 1."); return
    m, _, scores, choice = dss.analyze(price, cost, pr)
    out.delete("1.0", "end")
    out.insert("end", "PAYOFF  order | Low | Medium | High\n")
    for q, row in m.items():
        out.insert("end", f"  {q} | " + " | ".join(f"{v:.0f}" for v in row) + "\n")
    for k, c in choice.items():
        out.insert("end", f"\n{k}: order {c} (score {scores[k][c]:.0f})")
    out.insert("end", f"\n\nRECOMMENDATION (highest EMV): order {choice['EMV']} units per week")

box.bind("<<ComboboxSelected>>", load); box.current(0); load()
tk.Button(root, text="Analyze", command=run).grid(row=6, column=0, columnspan=2, pady=6)
run(); root.mainloop()
