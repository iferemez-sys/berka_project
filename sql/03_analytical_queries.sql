-- Stage 5: analytical SQL (COUNT, SUM, AVG, GROUP BY, HAVING, JOIN, dates)
-- name: q5_1_bad_loan_rate_by_district
SELECT c.district_name, c.region,
       COUNT(*)                              AS loans,
       SUM(l.bad_loan)                       AS bad_loans,
       ROUND(100.0 * SUM(l.bad_loan) / COUNT(*), 1) AS bad_loan_rate_pct
FROM loans l
JOIN clients c ON c.client_id = l.client_id
GROUP BY c.district_name, c.region
HAVING COUNT(*) >= 8
ORDER BY bad_loan_rate_pct DESC, loans DESC;

-- name: q5_2_bad_loan_rate_by_region_and_duration
SELECT c.region, l.duration,
       COUNT(*) AS loans,
       ROUND(100.0 * AVG(l.bad_loan), 1) AS bad_loan_rate_pct
FROM loans l JOIN clients c ON c.client_id = l.client_id
GROUP BY c.region, l.duration
ORDER BY c.region, l.duration;

-- name: q5_3_accounts_avg_balance_below_10000
SELECT t.account_id,
       COUNT(*)                   AS n_transactions,
       ROUND(AVG(t.balance), 0)   AS avg_balance
FROM transactions t
GROUP BY t.account_id
HAVING AVG(t.balance) < 10000
ORDER BY avg_balance;

-- name: q5_4_monthly_sum_by_type
SELECT strftime('%Y-%m', trans_date) AS month,
       type_en,
       COUNT(*)                AS n_transactions,
       ROUND(SUM(amount), 0)   AS total_amount
FROM transactions
GROUP BY month, type_en
ORDER BY month, type_en;

-- name: q5_5_loans_clients_and_account_activity
SELECT l.loan_id, c.gender, c.region,
       CAST((julianday(l.loan_date) - julianday(c.birth_date)) / 365.25 AS INTEGER) AS age_at_loan,
       l.amount, l.duration, l.status,
       a.n_tx, ROUND(a.avg_balance, 0) AS avg_balance
FROM loans l
JOIN clients c ON c.client_id = l.client_id
JOIN (SELECT account_id, COUNT(*) AS n_tx, AVG(balance) AS avg_balance
      FROM transactions GROUP BY account_id) a ON a.account_id = l.account_id
ORDER BY l.amount DESC
LIMIT 25;

-- name: q5_6_bad_loan_rate_by_amount_band
SELECT CASE WHEN amount <  66732 THEN '1 under 66.7k'
            WHEN amount < 116928 THEN '2 66.7k-116.9k'
            WHEN amount < 210654 THEN '3 116.9k-210.7k'
            ELSE                      '4 above 210.7k' END AS amount_band,
       COUNT(*) AS loans,
       ROUND(100.0 * AVG(bad_loan), 1) AS bad_loan_rate_pct,
       ROUND(AVG(amount), 0) AS avg_amount
FROM loans
GROUP BY amount_band
ORDER BY amount_band;
