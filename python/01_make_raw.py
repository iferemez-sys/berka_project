"""Stage 0 (create): inject deliberate data-quality problems into the prepared tables -> data/raw/.
Problems (documented in data/raw/README.md):
  * ~2% duplicated rows in every table
  * 3% blank values: loans.payments, clients.avg_salary, transactions.operation
  * 30% of dates in loans and transactions rewritten from YYMMDD to dd.mm.yyyy text
  * 8 misspelled district names in clients
"""
import pandas as pd, numpy as np
rng = np.random.default_rng(42)
P, R = "data/prepared/", "data/raw/"
log = {}
def dup(df, name, frac=0.02):
    extra = df.sample(frac=frac, random_state=1)
    out = pd.concat([df, extra]).sample(frac=1, random_state=2).reset_index(drop=True)
    log[f"{name}: duplicated rows added"] = len(extra); return out
def blank(df, col, name, frac=0.03):
    idx = df.index[df[col].notna()]; pick = rng.choice(idx, size=int(round(frac * len(idx))), replace=False)
    df.loc[pick, col] = np.nan; log[f"{name}.{col}: blanked values"] = len(pick); return df
def redate(df, col, name, frac=0.30):
    s = df[col].astype("object"); pick = rng.choice(df.index, size=int(round(frac * len(df))), replace=False)
    def conv(v):
        v = int(v); return f"{v % 100:02d}.{(v // 100) % 100:02d}.{1900 + v // 10000}"
    s.loc[pick] = [conv(v) for v in df.loc[pick, col]]
    df[col] = s; log[f"{name}.{col}: dates rewritten as dd.mm.yyyy"] = len(pick); return df
def typo(name):
    if len(name) < 5: return name
    i = int(rng.integers(1, len(name) - 2)); k = rng.integers(0, 3)
    if k == 0: return name[:i] + name[i + 1:]                       # deleted letter
    if k == 1: return name[:i] + name[i] + name[i:]                  # doubled letter
    return name[:i] + name[i + 1] + name[i] + name[i + 2:]          # swapped letters

c = pd.read_csv(P + "clients.csv"); l = pd.read_csv(P + "loans.csv"); t = pd.read_csv(P + "transactions.csv")
c = blank(c, "avg_salary", "clients"); idx = rng.choice(c.index, 8, replace=False)
before = c.loc[idx, "district_name"].tolist(); c.loc[idx, "district_name"] = [typo(x) for x in before]
log["clients.district_name: misspelled"] = 8; c = dup(c, "clients")
l = blank(l, "payments", "loans"); l = redate(l, "date", "loans"); l = dup(l, "loans")
t = blank(t, "operation", "transactions"); t = redate(t, "date", "transactions"); t = dup(t, "transactions")
c.to_csv(R + "clients.csv", index=False); l.to_csv(R + "loans.csv", index=False); t.to_csv(R + "transactions.csv", index=False)
pd.Series(log).to_csv("data/raw/problem_log.csv", header=["count"])
print(pd.Series(log).to_string()); print({n: len(x) for n, x in [("clients", c), ("loans", l), ("transactions", t)]})
