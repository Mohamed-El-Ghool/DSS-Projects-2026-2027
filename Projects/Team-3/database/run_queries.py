"""Run every query in queries.sql against smart_inventory.db and write query_results.md."""
import re, sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "smart_inventory.db"

def parse_queries(text):
    out = []
    for block in re.split(r"(?m)^-- (?=Q\d+ \|)", text)[1:]:
        head, _, sql = block.partition("\n")
        qid, section, title = [x.strip() for x in head.split("|", 2)]
        out.append({"id": qid, "section": section, "title": title, "sql": sql.strip().rstrip(";") + ";"})
    return out

def run_all(db=DB):
    con = sqlite3.connect(db)
    queries = parse_queries((HERE / "queries.sql").read_text(encoding="utf-8"))
    for q in queries:
        cur = con.execute(q["sql"])
        q["columns"] = [d[0] for d in cur.description]
        q["rows"] = cur.fetchall()
    con.close()
    return queries

def main():
    lines = ["# SQL query results\n"]
    for q in run_all():
        lines += [f"## {q['id']} - {q['title']}  ({q['section']})\n", "```sql", q["sql"], "```\n",
                  "| " + " | ".join(q["columns"]) + " |", "|" + "---|" * len(q["columns"])]
        shown = q["rows"][:25]
        lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in shown]
        if len(q["rows"]) > 25:
            lines.append(f"\n_{len(q['rows'])} rows, first 25 shown._")
        lines.append("")
    (HERE / "query_results.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote query_results.md")

if __name__ == "__main__":
    main()
