"""Python reference numbers for Stage 9 (R must reproduce them). Output: docs/results/python_reference_stats.csv"""
import pandas as pd
a = pd.read_csv("data/clean/account_summary.csv")
rows = []
for col in ["amount", "payments", "avg_balance"]:
    s = a[col].dropna()
    rows += [(col, "n", s.size), (col, "mean", s.mean()), (col, "median", s.median()), (col, "sd", s.std()),
             (col, "q1", s.quantile(.25)), (col, "q3", s.quantile(.75)), (col, "min", s.min()), (col, "max", s.max())]
for flag, name in [(0, "good"), (1, "bad")]:
    s = a.loc[a.bad_loan == flag, "avg_balance"].dropna()
    rows += [(f"avg_balance_{name}", "n", s.size), (f"avg_balance_{name}", "mean", s.mean()), (f"avg_balance_{name}", "median", s.median())]
out = pd.DataFrame(rows, columns=["variable", "statistic", "python"]); out["python"] = out.python.round(4)
out.to_csv("docs/results/python_reference_stats.csv", index=False); print(out.to_string(index=False))
