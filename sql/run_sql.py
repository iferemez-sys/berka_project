"""Build data/berka.db (SQLite) from data/clean/*.csv and run every named query; results -> sql/output/*.csv.
Run from the repository root:  python sql/run_sql.py     (or open data/berka.db in DB Browser for SQLite)"""
import sqlite3, re, pandas as pd, pathlib
db = pathlib.Path("data/berka.db"); db.unlink(missing_ok=True)
con = sqlite3.connect(db); con.executescript(open("sql/01_schema.sql").read())
c = pd.read_csv("data/clean/clients.csv"); l = pd.read_csv("data/clean/loans.csv"); t = pd.read_csv("data/clean/transactions.csv")
accounts = pd.DataFrame({"account_id": sorted(set(c.account_id) | set(l.account_id) | set(t.account_id))})
for name, df in [("accounts", accounts), ("clients", c.drop(columns=[])), ("loans", l), ("transactions", t)]:
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({name})")]
    df[cols].to_sql(name, con, if_exists="append", index=False)
con.commit()
print({n: con.execute(f"SELECT COUNT(*) FROM {n}").fetchone()[0] for n in ["accounts", "clients", "loans", "transactions"]})
print("foreign key violations:", con.execute("PRAGMA foreign_key_check").fetchall())
for f in ["sql/02_basic_queries.sql", "sql/03_analytical_queries.sql"]:
    for name, body in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name:|\Z)", open(f).read(), flags=re.S):
        df = pd.read_sql_query(body.strip().rstrip(";"), con); df.to_csv(f"sql/output/{name}.csv", index=False)
        print(f"\n== {name} ({len(df)} rows)"); print(df.head(6).to_string(index=False))
con.close()
