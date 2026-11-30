"""Stage 0 - how data/prepared/*.csv were produced from the Berka workbook (ff_data_analitcs.xlsx).
Documentation of the logic that was used (reading the 1M-row sheet takes a few minutes).
Result: 682 loans, their 682 owner-clients, and the 1994 transactions of accounts that have a loan (14,724 rows).
"""
import pandas as pd, datetime as dt, openpyxl
SRC = "ff_data_analitcs.xlsx"          # original download converted to xlsx (keep untouched in data/original/)
wb = openpyxl.load_workbook(SRC, read_only=True)
def sheet(name):
    it = wb[name].iter_rows(values_only=True); h = next(it); return pd.DataFrame(list(it), columns=h)
loan, disp, tr, cl, d = (sheet(n) for n in ["loan", "disp", "trans", "client", "district"])
loan["payments"] = loan.payments.astype(float)
own = disp[disp.type == "OWNER"][["account_id", "client_id"]]            # loan -> account -> OWNER -> client
loan = loan.merge(own, on="account_id")
dist = d[["A1", "A2", "A3", "A11"]].rename(columns={"A1": "district_id", "A2": "district_name", "A3": "region", "A11": "avg_salary"})
clients = cl[cl.client_id.isin(loan.client_id)].merge(dist, on="district_id").merge(own, on="client_id")
t = tr[tr.account_id.isin(loan.account_id) & (tr.date // 10000 == 94)].copy()   # one year -> 14,724 rows
# Excel turned small interest amounts into dates on import (e.g. 11.10 -> 11 Oct 2026): recover them
def fix(v):
    if isinstance(v, dt.datetime):
        return round(v.day + 0.10, 2) if v.year == 2026 else round(v.month + (v.year % 100) / 100, 2)
    return float(v)
t["amount"] = t.amount.map(fix); t["balance"] = t.balance.astype(float)
t = t[["trans_id","account_id","date","type","operation","amount","balance","k_symbol"]]
loan = loan[["loan_id","account_id","client_id","date","amount","duration","payments","status"]]
clients = clients[["client_id","birth_number","district_id","district_name","region","avg_salary","account_id"]]
# clients.to_csv("data/prepared/clients.csv", index=False)  etc.
