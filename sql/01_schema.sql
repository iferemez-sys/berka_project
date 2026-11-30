-- Stage 4: tables, primary keys and foreign keys (SQLite). Loaded from data/clean/*.csv by sql/run_sql.py
PRAGMA foreign_keys = ON;
DROP TABLE IF EXISTS transactions; DROP TABLE IF EXISTS loans; DROP TABLE IF EXISTS clients; DROP TABLE IF EXISTS accounts;

CREATE TABLE accounts (
    account_id   INTEGER PRIMARY KEY
);
CREATE TABLE clients (
    client_id    INTEGER PRIMARY KEY,
    birth_number INTEGER NOT NULL,
    birth_date   TEXT    NOT NULL,          -- ISO yyyy-mm-dd
    gender       TEXT    NOT NULL CHECK (gender IN ('M','F')),
    district_id  INTEGER NOT NULL,
    district_name TEXT   NOT NULL,
    region       TEXT    NOT NULL,
    avg_salary   INTEGER NOT NULL,
    account_id   INTEGER NOT NULL UNIQUE REFERENCES accounts(account_id)
);
CREATE TABLE loans (
    loan_id      INTEGER PRIMARY KEY,
    account_id   INTEGER NOT NULL REFERENCES accounts(account_id),
    client_id    INTEGER NOT NULL REFERENCES clients(client_id),
    loan_date    TEXT    NOT NULL,
    amount       INTEGER NOT NULL CHECK (amount > 0),
    duration     INTEGER NOT NULL CHECK (duration IN (12,24,36,48,60)),
    payments     REAL    NOT NULL,
    status       TEXT    NOT NULL CHECK (status IN ('A','B','C','D')),
    status_label TEXT,
    bad_loan     INTEGER NOT NULL CHECK (bad_loan IN (0,1))
);
CREATE TABLE transactions (
    trans_id     INTEGER PRIMARY KEY,
    account_id   INTEGER NOT NULL REFERENCES accounts(account_id),
    trans_date   TEXT    NOT NULL,
    type         TEXT    NOT NULL,          -- PRIJEM credit, VYDAJ withdrawal, VYBER cash withdrawal
    type_en      TEXT,
    operation    TEXT,
    operation_en TEXT,
    amount       REAL    NOT NULL,
    balance      REAL    NOT NULL,
    k_symbol     TEXT,
    k_symbol_en  TEXT
);
CREATE INDEX idx_tx_account ON transactions(account_id);
CREATE INDEX idx_tx_date    ON transactions(trans_date);
CREATE INDEX idx_loans_acc  ON loans(account_id);
