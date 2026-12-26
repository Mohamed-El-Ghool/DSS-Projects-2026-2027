"""Smart Inventory Replenishment DSS. Run: python dss.py  (standard library only)"""
import csv, os, random, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
path = lambda n: os.path.join(HERE, n)
ORDERS = [100, 200, 300]
STATES = {"Low": 100, "Medium": 200, "High": 300}
STORES = [(1, "Minia"), (2, "Cairo"), (3, "Alexandria")]
PRODUCTS = [(1, "Juice Pack", 50, 30), (2, "Yogurt Box", 40, 28), (3, "Fresh Bread", 20, 12)]

def generate():
    """Synthetic weekly demand, 2025-2026, fixed seed so results are reproducible."""
    r = random.Random(42)
    with open(path("sales.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("year month week store_id product_id demand".split())
        for y in (2025, 2026):
            for wk in range(1, 53):
                month = min(12, (wk - 1) * 12 // 52 + 1)
                for s, _ in STORES:
                    for p in PRODUCTS:
                        level = r.choices([100, 200, 300], [3, 5, 2])[0]
                        w.writerow([y, month, wk, s, p[0], level + r.randint(-30, 30)])

def build_db():
    if not os.path.exists(path("sales.csv")):
        generate()
    db = sqlite3.connect(path("inventory.db"))
    db.executescript("""
    DROP TABLE IF EXISTS sales; DROP TABLE IF EXISTS stores; DROP TABLE IF EXISTS products;
    CREATE TABLE stores(store_id INTEGER PRIMARY KEY, branch TEXT);
    CREATE TABLE products(product_id INTEGER PRIMARY KEY, product TEXT, price REAL, cost REAL);
    CREATE TABLE sales(year INT, month INT, week INT, store_id INT REFERENCES stores,
                       product_id INT REFERENCES products, demand INT);""")
    db.executemany("INSERT INTO stores VALUES(?,?)", STORES)
    db.executemany("INSERT INTO products VALUES(?,?,?,?)", PRODUCTS)
    with open(path("sales.csv")) as f:
        db.executemany("INSERT INTO sales VALUES(?,?,?,?,?,?)", list(csv.reader(f))[1:])
    db.commit()
    return db

def probabilities(db, product_id):
    """Share of weeks falling in each demand state (Low<150, Medium<250, High>=250)."""
    d = [x for (x,) in db.execute("SELECT demand FROM sales WHERE product_id=?", (product_id,))]
    n = [sum(x < 150 for x in d), sum(150 <= x < 250 for x in d), sum(x >= 250 for x in d)]
    return [c / len(d) for c in n]

def analyze(price, cost, probs):
    """Profit = price*min(order,demand) - cost*order. Unsold units are a total loss."""
    m = {q: [price * min(q, d) - cost * q for d in STATES.values()] for q in ORDERS}
    best = [max(col) for col in zip(*m.values())]
    regret = {q: [b - v for b, v in zip(best, row)] for q, row in m.items()}
    scores = {"Maximin": {q: min(v) for q, v in m.items()},
              "Maximax": {q: max(v) for q, v in m.items()},
              "Minimax Regret": {q: max(v) for q, v in regret.items()},
              "EMV": {q: sum(p * v for p, v in zip(probs, row)) for q, row in m.items()}}
    choice = {k: (min if k == "Minimax Regret" else max)(s, key=s.get) for k, s in scores.items()}
    return m, regret, scores, choice

def report_text(db):
    out = []
    sql = open(path("queries.sql")).read()
    for block in sql.split(";"):
        if "SELECT" not in block:
            continue
        cur = db.execute(block)
        out.append("\n" + block.strip().splitlines()[0])
        out.append(" | ".join(c[0] for c in cur.description))
        out += [" | ".join(map(str, row)) for row in cur]
    for pid, name, price, cost in PRODUCTS:
        probs = probabilities(db, pid)
        m, regret, scores, choice = analyze(price, cost, probs)
        out.append(f"\n=== {name}: price {price}, cost {cost} ===")
        out.append("P(Low, Medium, High) = " + ", ".join(f"{p:.3f}" for p in probs))
        out.append("Order | Low | Medium | High")
        out += [f"{q} | " + " | ".join(f"{v:.0f}" for v in m[q]) for q in ORDERS]
        out.append("Regret matrix")
        out += [f"{q} | " + " | ".join(f"{v:.0f}" for v in regret[q]) for q in ORDERS]
        for k in scores:
            vals = ", ".join(f"{q}: {v:.0f}" for q, v in scores[k].items())
            out.append(f"{k}: {vals}  ->  order {choice[k]}")
    return "\n".join(out)

if __name__ == "__main__":
    text = report_text(build_db())
    print(text)
    with open(path("results.txt"), "w") as f:
        f.write(text)
