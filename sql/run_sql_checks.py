#!/usr/bin/env python3
"""Execute sql/*.sql in DuckDB (from project root) and compare headline
values with results/results.json. Writes results/sql_verification.json."""
import json
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results/results.json").read_text())
con = duckdb.connect()
checks = []

def run(name):
    sql = (ROOT / "sql" / name).read_text()
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]

def check(label, sql_val, py_val, tol=0.01):
    ok = abs(float(sql_val) - float(py_val)) <= tol
    checks.append({"check": label, "sql": round(float(sql_val), 4),
                   "python": round(float(py_val), 4), "match": ok})
    print(f"{'MATCH' if ok else 'DIFF '} {label}: sql={sql_val:.4f} python={py_val:.4f}")

weekly = run("01_weekly_kpis.sql")
check("weekly rows", len(weekly), 102, 0)
check("total sales (weekly)", sum(r["sales"] for r in weekly),
      R["inventory"]["total_sales_value"], 1.0)
check("total baskets (weekly)", sum(r["baskets"] for r in weekly),
      R["inventory"]["baskets"], 0)

dec = {r["period"]: r for r in run("02_decomposition.sql")}
check("stable 27-52 sales/week", dec["stable_27_52"]["sales_per_week"],
      R["decomposition"]["stable_27_52_vs_79_102_ALL"]["period_a"]["sales_per_week"], 1.0)
check("stable 79-102 avg basket", dec["stable_79_102"]["avg_basket"],
      R["decomposition"]["stable_27_52_vs_79_102_ALL"]["period_b"]["avg_basket"], 0.01)
check("naive y1 active hh/week", dec["naive_y1_1_52"]["active_hh_per_week"],
      R["decomposition"]["naive_year1_vs_year2_ALL_households"]["period_a"]["active_hh_per_week"], 0.1)

ina = {r["no_basket_final_weeks"]: r for r in run("03_inactivity.sql")}
for x in (4, 13, 26):
    check(f"inactive final {x}w households", ina[x]["households"],
          R["inactivity"]["inactive_sensitivity"][f"no_basket_final_{x}w"]["households"], 0)

disc = {r["scope"]: r for r in run("04_discount_depth.sql")}
# SQL 'other' scope excludes stable periods; compare the two stable scopes.
for scope in ("stable_27_52", "stable_79_102"):
    check(f"{scope} discount depth %", disc[scope]["discount_depth_pct_of_shelf"],
          R["discounts"][scope]["discount_depth_pct_of_shelf"], 0.05)

camp = {(r["window"], r["grp"]): r for r in run("05_campaign_association.sql")}
for row in R["campaigns"]["association_summary"]:
    s = camp[(row["window"], row["group"])]
    check(f"campaign {row['window']} {row['group']} sales/hh/wk",
          s["sales_per_hh_per_week"], row["sales_per_hh_per_week"], 0.05)

seg_sql = {r["segment"]: r for r in run("06_rfm_segments.sql")}
for row in R["rfm"]["segments"]:
    s = seg_sql[row["segment"]]
    # NTILE tie handling may move a few households vs pandas rank-first qcut.
    check(f"segment households: {row['segment'][:28]}", s["households"],
          row["households"], 5)
    check(f"segment % sales: {row['segment'][:28]}", s["pct_sales"],
          row["pct_sales"], 0.5)

out = {"engine": f"duckdb {duckdb.__version__}", "checks": checks,
       "all_match": all(c["match"] for c in checks)}
(ROOT / "results/sql_verification.json").write_text(json.dumps(out, indent=2))
print("ALL MATCH" if out["all_match"] else "SOME DIFFERENCES — see above")
