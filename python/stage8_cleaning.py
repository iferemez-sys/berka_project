"""Stage 8 - Data cleaning and aggregation (Pandas): data/raw -> data/clean.
nulls, duplicates, formats, groupby, merge, pivot; produces a data dictionary.
Run from the repository root:  python python/stage8_cleaning.py
"""
import pandas as pd, numpy as np
RAW, OUT, PREP = "data/raw/", "data/clean/", "data/prepared/"
report = []
def log(msg): print(msg); report.append(msg)

# ---------- helpers ----------
def parse_date(s):
    """YYMMDD numbers (1900+YY) or 'dd.mm.yyyy' text -> datetime64"""
    s = s.astype(str).str.strip()
    dotted = s.str.contains(r"\.", regex=True)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    out[dotted] = pd.to_datetime(s[dotted], format="%d.%m.%Y")
    num = s[~dotted].str.replace(r"\.0$", "", regex=True).str.zfill(6)
    out[~dotted] = pd.to_datetime("19" + num, format="%Y%m%d")
    return out

dist = pd.read_csv(RAW + "districts.csv")
# ---------- clients ----------
c = pd.read_csv(RAW + "clients.csv"); n = len(c)
c = c.drop_duplicates(); log(f"clients: dropped {n - len(c)} duplicate rows")
bad_names = (~c.district_name.isin(dist.district_name)).sum()
c = c.drop(columns=["district_name", "region"]).merge(dist[["district_id", "district_name", "region"]], on="district_id", how="left")
log(f"clients: fixed {bad_names} misspelled district names via merge with districts.csv")
miss = c.avg_salary.isna().sum()
c["avg_salary"] = c.avg_salary.fillna(c.district_id.map(dist.set_index("district_id").avg_salary))
log(f"clients: filled {miss} missing avg_salary from the district table (fillna + map)")
bn = c.birth_number.astype(int).astype(str).str.zfill(6)
yy, mm, dd = bn.str[:2].astype(int), bn.str[2:4].astype(int), bn.str[4:].astype(int)
c["gender"] = np.where(mm > 12, "F", "M")                      # women: month + 50
c["birth_date"] = pd.to_datetime(dict(year=1900 + yy, month=np.where(mm > 12, mm - 50, mm), day=dd))
c = c[["client_id", "birth_number", "birth_date", "gender", "district_id", "district_name", "region", "avg_salary", "account_id"]]

# ---------- loans ----------
l = pd.read_csv(RAW + "loans.csv"); n = len(l)
l = l.drop_duplicates(); log(f"loans: dropped {n - len(l)} duplicate rows")
l["loan_date"] = parse_date(l["date"]); l = l.drop(columns="date")
ok = l.payments.notna(); gap = (l.loc[ok, "payments"] - l.loc[ok, "amount"] / l.loc[ok, "duration"]).abs().max()
log(f"loans: payments == amount/duration on all known rows (max gap {gap:.2f} CZK) -> the data implies 0% interest")
miss = l.payments.isna().sum(); l["payments"] = l.payments.fillna((l.amount / l.duration).round(0)); log(f"loans: filled {miss} missing payments with amount/duration")
l["bad_loan"] = l.status.isin(["B", "D"]).astype(int)
l["status_label"] = l.status.map({"A": "finished_paid", "B": "finished_not_paid", "C": "running_ok", "D": "running_in_debt"})
l = l[["loan_id", "account_id", "client_id", "loan_date", "amount", "duration", "payments", "status", "status_label", "bad_loan"]]

# ---------- transactions ----------
t = pd.read_csv(RAW + "transactions.csv"); n = len(t)
t = t.drop_duplicates(); log(f"transactions: dropped {n - len(t)} duplicate rows (trans_id unique: {t.trans_id.is_unique})")
t["trans_date"] = parse_date(t["date"]); t = t.drop(columns="date")
miss = t.operation.isna().sum(); t["operation"] = t.operation.fillna("UNKNOWN"); t["k_symbol"] = t.k_symbol.fillna("NONE")
log(f"transactions: {miss} blank operation values set to UNKNOWN (most are interest rows that are blank in the original data; 3% of the others were blanked on purpose and cannot be recovered); blank k_symbol set to NONE")
t["type_en"] = t.type.map({"PRIJEM": "credit", "VYDAJ": "withdrawal", "VYBER": "cash_withdrawal"})
t["operation_en"] = t.operation.map({"VKLAD": "cash_deposit", "VYBER": "cash_withdrawal", "PREVOD Z UCTU": "collection_from_other_bank",
                                     "PREVOD NA UCET": "remittance_to_other_bank", "VYBER KARTOU": "credit_card_withdrawal", "UNKNOWN": "unknown"})
t["k_symbol_en"] = t.k_symbol.map({"UROK": "interest_credited", "SLUZBY": "statement_fee", "SIPO": "household_payment", "UVER": "loan_payment",
                                   "POJISTNE": "insurance_payment", "SANKC. UROK": "sanction_interest", "NONE": "none"}).fillna("other")
t = t[["trans_id", "account_id", "trans_date", "type", "type_en", "operation", "operation_en", "amount", "balance", "k_symbol", "k_symbol_en"]]
assert t.type_en.notna().all() and (t.amount > 0).all(), "unexpected type or non-positive amount"

# ---------- validation against the prepared (clean) tables ----------
for name, df, key in [("clients", c, "client_id"), ("loans", l, "loan_id"), ("transactions", t, "trans_id")]:
    ref = pd.read_csv(PREP + f"{name}.csv"); log(f"check {name}: {len(df)} rows after cleaning vs {len(ref)} prepared rows -> {'OK' if len(df) == len(ref) else 'MISMATCH'}")
ref = pd.read_csv(PREP + "loans.csv").set_index("loan_id").payments
log(f"check loans.payments recovered exactly for {(l.set_index('loan_id').payments.sub(ref).abs() < 1).sum()} of {len(l)} loans")
ref = pd.read_csv(PREP + "clients.csv").set_index("client_id").avg_salary
log(f"check clients.avg_salary recovered exactly for {(c.set_index('client_id').avg_salary.eq(ref)).sum()} of {len(c)} clients")

# ---------- aggregation: groupby + merge ----------
g = t.groupby("account_id").agg(n_transactions=("trans_id", "count"),
                                total_credit=("amount", lambda s: s[t.loc[s.index, "type"] == "PRIJEM"].sum()),
                                total_withdrawal=("amount", lambda s: s[t.loc[s.index, "type"] != "PRIJEM"].sum()),
                                avg_balance=("balance", "mean"), min_balance=("balance", "min")).reset_index()
acc = l.merge(c, on="client_id", how="left", suffixes=("", "_client")).merge(g, on="account_id", how="left")   # clients x loans x transactions per account
acc["age_at_loan"] = ((acc.loan_date - acc.birth_date).dt.days // 365.25).astype(int)
acc["age_band"] = pd.cut(acc.age_at_loan, [0, 29, 39, 49, 59, 120], labels=["<30", "30-39", "40-49", "50-59", "60+"])
acc["duration_band"] = acc.duration.astype(str) + "m"
# ---------- pivot: bad-loan rate by age band and duration ----------
piv = acc.pivot_table(index="age_band", columns="duration", values="bad_loan", aggfunc="mean", observed=True).round(3)
cnt = acc.pivot_table(index="age_band", columns="duration", values="bad_loan", aggfunc="count", observed=True)
log("\nBad-loan rate by age band (rows) and duration in months (columns):\n" + piv.to_string())
log("\nNumber of loans in the same cells:\n" + cnt.to_string())

# ---------- save ----------
for name, df in [("clients", c), ("loans", l), ("transactions", t), ("account_summary", acc)]:
    out = df.copy()
    for col in out.select_dtypes("datetime64[ns]"): out[col] = out[col].dt.strftime("%Y-%m-%d")
    out.to_csv(OUT + f"{name}.csv", index=False)
piv.to_csv(OUT + "bad_rate_by_age_duration.csv")
dictionary = pd.DataFrame([
 ("clients","client_id","int","Client identifier (PK)","unique"),("clients","birth_number","int","Original YYMMDD birth number (women: month+50)","6 digits"),
 ("clients","birth_date","date","Real birth date derived from birth_number","1900-1980"),("clients","gender","text","M/F derived from birth_number","M, F"),
 ("clients","district_id","int","District of client (FK to districts)","1-77"),("clients","district_name","text","District name (cleaned)","77 names"),
 ("clients","region","text","Region of the district","8 regions"),("clients","avg_salary","int","Average salary in the district (CZK)",">0"),
 ("clients","account_id","int","Account owned by the client","unique"),
 ("loans","loan_id","int","Loan identifier (PK)","unique"),("loans","account_id","int","Account of the loan (FK)","unique per loan"),
 ("loans","client_id","int","Owner of the account (FK)",""),("loans","loan_date","date","Date the loan was granted","1993-1998"),
 ("loans","amount","int","Loan amount (CZK)","4,980-590,820"),("loans","duration","int","Loan duration in months","12,24,36,48,60"),
 ("loans","payments","float","Monthly payment (CZK)",">0"),("loans","status","text","A finished-paid, B finished-not paid, C running-OK, D running-in debt","A,B,C,D"),
 ("loans","status_label","text","English label of status",""),("loans","bad_loan","int","1 if status is B or D, else 0","0,1"),
 ("transactions","trans_id","int","Transaction identifier (PK)","unique"),("transactions","account_id","int","Account (FK)",""),
 ("transactions","trans_date","date","Transaction date","1994"),("transactions","type","text","PRIJEM credit / VYDAJ withdrawal / VYBER cash withdrawal","PRIJEM,VYDAJ,VYBER"),
 ("transactions","type_en","text","English label of type",""),("transactions","operation","text","Czech operation code (UNKNOWN when blank)",""),
 ("transactions","operation_en","text","English label of operation",""),("transactions","amount","float","Transaction amount (CZK, always positive)",">0"),
 ("transactions","balance","float","Account balance after the transaction (CZK)","can be negative"),
 ("transactions","k_symbol","text","Czech characterisation code (NONE when blank)",""),("transactions","k_symbol_en","text","English label of k_symbol",""),
 ("account_summary","*","","One row per loan = loans x clients x per-account transaction summary (n_transactions, total_credit, total_withdrawal, avg_balance, min_balance) + age_at_loan, age_band","")],
 columns=["table","column","type","meaning","allowed_values"])
dictionary.to_csv(OUT + "data_dictionary.csv", index=False)
open(OUT + "cleaning_report.txt", "w").write("\n".join(report))
