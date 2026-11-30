"""Stage 13 - Integrated workflow: Excel/Sheets -> Power Query -> SQL -> Python/Pandas -> (R) -> Power BI.
Question: WHICH CUSTOMER SEGMENT HAS THE HIGHEST BAD-LOAN RISK?
Here the question is answered with SQL (SQLite) and with Pandas and the two answers are compared.
Run from the repository root (after stage8 and sql/run_sql.py):  python python/stage13_integrated_analysis.py"""
import sqlite3, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency

acc = pd.read_csv("data/clean/account_summary.csv")
acc["amount_band"] = pd.cut(acc.amount, [0, 66732, 116928, 210654, 1e9], labels=["Q1 <=66.7k", "Q2 66.7-116.9k", "Q3 116.9-210.7k", "Q4 >210.7k"])
acc["salary_band"] = pd.qcut(acc.avg_salary, 3, labels=["low salary district", "mid salary district", "high salary district"])
acc["duration_label"] = acc.duration.astype(str) + " months"
overall = acc.bad_loan.mean(); N = len(acc)
print(f"Overall: {acc.bad_loan.sum()} bad of {N} loans = {overall:.1%}")

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d
dims = {"region": "region", "duration_label": "duration", "age_band": "age band", "gender": "gender", "amount_band": "loan amount", "salary_band": "district salary"}
rows = []
for col, label in dims.items():
    g = acc.groupby(col, observed=True).bad_loan.agg(["count", "sum"]).reset_index()
    p = chi2_contingency(pd.crosstab(acc[col], acc.bad_loan))[1]
    for _, r in g.iterrows():
        lo, hi = wilson(r["sum"], r["count"]); rows.append((label, str(r[col]), int(r["count"]), int(r["sum"]), r["sum"] / r["count"], lo, hi, p))
seg = pd.DataFrame(rows, columns=["dimension", "segment", "loans", "bad_loans", "bad_rate", "ci95_low", "ci95_high", "dimension_chi2_p"])
seg["lift_vs_overall"] = seg.bad_rate / overall
seg = seg.sort_values("bad_rate", ascending=False)
seg.round(4).to_csv("docs/results/segment_risk_pandas.csv", index=False)
big = seg[seg.loans >= 60]                      # ignore tiny segments
print("\nHighest-risk segments (>= 60 loans):"); print(big.head(8).round(3).to_string(index=False))
print("\nDimensions where differences are statistically significant (chi-square p < 0.05):")
print(seg.groupby("dimension").dimension_chi2_p.first().round(4).sort_values().to_string())

# ---- cross-check region / amount band with SQL ----
con = sqlite3.connect("data/berka.db")
sql_reg = pd.read_sql_query("""SELECT c.region AS segment, COUNT(*) AS loans, SUM(l.bad_loan) AS bad_loans FROM loans l
                               JOIN clients c ON c.client_id = l.client_id GROUP BY c.region""", con).set_index("segment")
pd_reg = acc.groupby("region").bad_loan.agg(loans="count", bad_loans="sum")
print("\nSQL vs Pandas identical for region:", sql_reg.sort_index().equals(pd_reg.sort_index().astype("int64")))
sql_amt = pd.read_sql_query("SELECT CASE WHEN amount>210654 THEN 'Q4' ELSE 'other' END b, COUNT(*) n, SUM(bad_loan) bad FROM loans GROUP BY b", con)
print("SQL Q4 amount band:", sql_amt.to_dict("records"))

# ---- combined segment: big loans in high-risk region? (min 30 loans) ----
acc["big_loan"] = np.where(acc.amount > 210654, "big (>210.7k)", "not big")
x = acc.groupby(["big_loan", "duration_label"], observed=True).bad_loan.agg(["count", "mean"]).reset_index()
print("\nBig loan x duration:"); print(x.round(3).to_string(index=False))

# ---- loan year effect (censoring) ----
yr = acc.assign(year=pd.to_datetime(acc.loan_date).dt.year).groupby("year").bad_loan.agg(["count", "mean"]).round(3)
print("\nBad-loan rate by loan year (recent loans have had less time to go bad):"); print(yr.to_string())
yr.to_csv("docs/results/bad_rate_by_loan_year.csv")

# ---- figure: segment bad rates with CI ----
plot = big.sort_values("bad_rate").tail(12)
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(plot.dimension + ": " + plot.segment, plot.bad_rate, xerr=[plot.bad_rate - plot.ci95_low, plot.ci95_high - plot.bad_rate], color="#C55A11", ecolor="#555", capsize=3)
ax.axvline(overall, color="#1F3864", ls="--"); ax.text(overall, -0.9, f" overall {overall:.1%}", color="#1F3864", fontsize=9)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}"); ax.set_xlabel("Bad-loan rate (status B or D), 95% interval"); ax.set_title("Highest-risk customer segments (segments with >= 60 loans)")
plt.tight_layout(); plt.savefig("docs/figures/py_segment_risk.png", dpi=150)
