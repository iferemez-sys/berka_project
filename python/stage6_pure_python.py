"""Stage 6 - Python basics WITHOUT pandas: variables, collections, conditions, loops, functions.
Reads data/clean/loans.csv and assigns a risk band to every loan, then does count / sum / avg / min / max.
Run from the repository root:  python python/stage6_pure_python.py"""
import csv

def load_loans(path="data/clean/loans.csv"):
    loans = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            loans.append({"loan_id": int(row["loan_id"]), "amount": float(row["amount"]), "duration": int(row["duration"]),
                          "payments": float(row["payments"]), "status": row["status"], "bad": int(row["bad_loan"])})
    return loans

def risk_band(amount, duration):
    """Simple rule-based score: bigger and longer loans get more risk points."""
    points = 0
    if amount >= 210_000: points += 2
    elif amount >= 117_000: points += 1
    if duration >= 48: points += 1
    if points >= 3: return "high"
    if points >= 1: return "medium"
    return "low"

def summary(values):
    """count, sum, average, min, max of a list (no libraries)."""
    n = len(values); total = 0.0; lo = hi = values[0]
    for v in values:
        total += v
        if v < lo: lo = v
        if v > hi: hi = v
    return {"count": n, "sum": total, "avg": total / n, "min": lo, "max": hi}

loans = load_loans()
bands = {"low": [], "medium": [], "high": []}          # dictionary of lists
for loan in loans:
    loan["band"] = risk_band(loan["amount"], loan["duration"])
    bands[loan["band"]].append(loan)

print(f"Loans read: {len(loans)}")
print("Overall amount:", {k: round(v, 1) for k, v in summary([l["amount"] for l in loans]).items()})
print("Overall payments:", {k: round(v, 1) for k, v in summary([l["payments"] for l in loans]).items()})
rows = []
print(f"\n{'band':8}{'loans':>7}{'share':>8}{'avg amount':>13}{'avg payment':>13}{'bad loans':>11}{'bad rate':>10}")
for name in ("low", "medium", "high"):
    group = bands[name]; a = summary([l["amount"] for l in group]); p = summary([l["payments"] for l in group])
    bad = sum(l["bad"] for l in group)
    print(f"{name:8}{a['count']:>7}{a['count'] / len(loans):>8.1%}{a['avg']:>13,.0f}{p['avg']:>13,.0f}{bad:>11}{bad / a['count']:>10.1%}")
    rows.append([name, a["count"], round(a["avg"]), round(p["avg"]), bad, round(bad / a["count"], 4)])
by_status = {}
for l in loans: by_status.setdefault(l["status"], []).append(l["amount"])
print("\nBy status:", {s: (len(v), round(sum(v) / len(v))) for s, v in sorted(by_status.items())})
with open("docs/results/python_stage6_risk_bands.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["band", "loans", "avg_amount", "avg_payment", "bad_loans", "bad_rate"]); w.writerows(rows)
