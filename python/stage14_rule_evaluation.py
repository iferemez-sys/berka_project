"""Stage 14 - Which lending rules would reduce bad loans WITHOUT losing too many good clients?
Each rule = "decline the loan". Rules are evaluated on a held-out test half (random 50/50 split, seed 7) so that
thresholds chosen on the training half are not just fitted to the same data.
  prevented_bad_%  = share of all bad loans that the rule would have declined
  lost_good_%      = share of all good loans (status A or C) that would have been declined too
  bad_rate_declined= bad-loan rate among declined loans   |  bad_rate_accepted = bad-loan rate among accepted loans
Run from the repository root:  python python/stage14_rule_evaluation.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
acc = pd.read_csv("data/clean/account_summary.csv")
rng = np.random.default_rng(7); acc["train"] = rng.random(len(acc)) < 0.5
train, test = acc[acc.train], acc[~acc.train]
print(f"train {len(train)} loans ({train.bad_loan.mean():.1%} bad) | test {len(test)} loans ({test.bad_loan.mean():.1%} bad)")

q75 = train.amount.quantile(.75)                                    # threshold learnt on the training half only
reg = train.groupby("region").bad_loan.agg(["count", "mean"]); risky = reg[reg["count"] >= 30].nlargest(3, "mean").index.tolist()
print(f"Amount threshold from training Q3: {q75:,.0f} CZK | highest-risk regions in training: {risky}")
rules = {
 "R0 no rule (approve all)":                       lambda d: pd.Series(False, index=d.index),
 f"R1 amount > {q75:,.0f}":                       lambda d: d.amount > q75,
 "R2 amount > 300,000":                            lambda d: d.amount > 300_000,
 f"R3 amount > {q75:,.0f} AND duration >= 36":    lambda d: (d.amount > q75) & (d.duration >= 36),
 "R4 region in training top-3 risk regions":       lambda d: d.region.isin(risky),
 f"R5 R1 OR R4":                                  lambda d: (d.amount > q75) | d.region.isin(risky),
 "R6 age at loan >= 60":                           lambda d: d.age_at_loan >= 60,
}
def evaluate(d, name, mask):
    bad = d.bad_loan == 1; good = ~bad; dec = mask
    return dict(rule=name, declined_loans=int(dec.sum()), declined_share=dec.mean(), prevented_bad_pct=(dec & bad).sum() / max(bad.sum(), 1),
                lost_good_pct=(dec & good).sum() / good.sum(), bad_rate_declined=(dec & bad).sum() / max(dec.sum(), 1),
                bad_rate_accepted=(~dec & bad).sum() / max((~dec).sum(), 1))
out = []
for part, d in [("test", test), ("all loans", acc)]:
    for n, f in rules.items(): out.append({"sample": part, **evaluate(d, n, f(d))})
res = pd.DataFrame(out)
res["ratio_prevented_to_lost"] = (res.prevented_bad_pct / res.lost_good_pct.replace(0, np.nan)).round(2)
res.round(4).to_csv("docs/results/rules_evaluation.csv", index=False)
pd.set_option("display.width", 200)
print("\nTEST sample:"); print(res[res["sample"] == "test"].drop(columns="sample").round(3).to_string(index=False))
print("\nALL loans:"); print(res[res["sample"] == "all loans"].drop(columns="sample").round(3).to_string(index=False))

# ---- trade-off curve for the amount threshold (all loans) ----
th = np.arange(50_000, 450_001, 10_000); pts = []
for t in th:
    m = acc.amount > t; bad = acc.bad_loan == 1
    pts.append((t, (m & bad).sum() / bad.sum(), (m & ~bad).sum() / (~bad).sum()))
curve = pd.DataFrame(pts, columns=["threshold", "prevented_bad_pct", "lost_good_pct"]); curve.round(4).to_csv("docs/results/amount_threshold_curve.csv", index=False)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
ax[0].plot(curve.lost_good_pct, curve.prevented_bad_pct, color="#1F3864"); ax[0].plot([0, 1], [0, 1], "--", color="#999")
for t in (150_000, 210_000, 300_000):
    r = curve[curve.threshold == t].iloc[0]; ax[0].scatter(r.lost_good_pct, r.prevented_bad_pct, color="#C55A11", zorder=3); ax[0].annotate(f"{t // 1000}k", (r.lost_good_pct, r.prevented_bad_pct), textcoords="offset points", xytext=(6, -10))
ax[0].set_xlabel("Good loans declined"); ax[0].set_ylabel("Bad loans prevented"); ax[0].set_title("Decline loans above a threshold: trade-off")
for a in (ax[0].xaxis, ax[0].yaxis): a.set_major_formatter(lambda v, _: f"{v:.0%}")
t_ = res[res["sample"] == "test"].iloc[1:]
ax[1].scatter(t_.lost_good_pct, t_.prevented_bad_pct, color="#2E75B6")
for _, r in t_.iterrows(): ax[1].annotate(r.rule.split(" ")[0], (r.lost_good_pct, r.prevented_bad_pct), textcoords="offset points", xytext=(5, 4))
ax[1].plot([0, .6], [0, .6], "--", color="#999"); ax[1].set_xlabel("Good loans declined (test)"); ax[1].set_ylabel("Bad loans prevented (test)"); ax[1].set_title("Candidate rules on the held-out test half")
for a in (ax[1].xaxis, ax[1].yaxis): a.set_major_formatter(lambda v, _: f"{v:.0%}")
plt.tight_layout(); plt.savefig("docs/figures/py_rule_tradeoff.png", dpi=150)
