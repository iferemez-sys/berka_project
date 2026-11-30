"""Stage 7 - NumPy and Pandas: import CSV, head/info/describe, selection (loc/iloc/column lists),
new columns (dates, age, gender, bad_loan) and one vectorised NumPy calculation.
Run from the repository root:  python python/stage7_numpy_pandas.py"""
import numpy as np, pandas as pd
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 30)

loans = pd.read_csv("data/clean/loans.csv", parse_dates=["loan_date"])
clients = pd.read_csv("data/clean/clients.csv", parse_dates=["birth_date"])
trans = pd.read_csv("data/clean/transactions.csv", parse_dates=["trans_date"])

print("=== loans.head()"); print(loans.head())
print("\n=== loans.info()"); loans.info()
print("\n=== loans.describe()"); print(loans[["amount", "duration", "payments"]].describe().round(1))

# --- selection ---
print("\n=== loc: big bad loans (amount > 300000 and bad_loan == 1), selected columns")
print(loans.loc[(loans.amount > 300_000) & (loans.bad_loan == 1), ["loan_id", "amount", "duration", "status"]].head())
print("\n=== iloc: first 3 rows, first 4 columns"); print(loans.iloc[:3, :4])
cols = ["client_id", "gender", "region", "avg_salary"]; print("\n=== column list"); print(clients[cols].head(3))

# --- new columns ---
df = loans.merge(clients[["client_id", "birth_date", "gender", "region", "avg_salary"]], on="client_id")
df["loan_year"] = df.loan_date.dt.year
df["age"] = ((df.loan_date - df.birth_date).dt.days // 365.25).astype(int)
df["amount_per_month_salary"] = df.amount / df.avg_salary                      # loan expressed in months of average district salary

# --- NumPy vectorised calculation (no loop): annuity payment at an assumed 6% rate, compared with the real payment ---
r = 0.06 / 12; n = df.duration.to_numpy(); a = df.amount.to_numpy()
pmt = a * r / (1 - (1 + r) ** (-n))
df["pmt_6pct"] = pmt.round(2); df["extra_cost_vs_actual_pct"] = ((pmt / df.payments.to_numpy() - 1) * 100).round(1)
print("\n=== NumPy: share of loans where a 6% annuity would cost more than the actual payment:", float(np.mean(pmt > df.payments.to_numpy())))
print("percentiles of amount (25/50/75):", np.percentile(a, [25, 50, 75]))
print("\n=== new columns"); print(df[["loan_id", "loan_year", "age", "gender", "amount_per_month_salary", "pmt_6pct", "extra_cost_vs_actual_pct"]].head())

print("\n=== bad-loan rate by gender and by loan year")
print(df.groupby("gender").bad_loan.agg(["count", "mean"]).round(3))
print(df.groupby("loan_year").bad_loan.agg(["count", "mean"]).round(3))
print("\nAverage balance of accounts per loan group (1994 transactions only):")
bal = trans.groupby("account_id").balance.mean().rename("avg_balance")
print(df.merge(bal, left_on="account_id", right_index=True).groupby("bad_loan").avg_balance.agg(["count", "mean", "median"]).round(0))
df.to_csv("docs/results/python_stage7_loans_enriched.csv", index=False)
