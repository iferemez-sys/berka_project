-- Stage 4: single-table queries (SELECT, WHERE, ORDER BY, LIMIT). "-- name:" lines are used by run_sql.py
-- name: q4_1_loans_above_300000
SELECT loan_id, account_id, loan_date, amount, duration, status
FROM loans
WHERE amount > 300000
ORDER BY amount DESC;

-- name: q4_2_female_clients_sample
SELECT client_id, birth_date, district_name, region
FROM clients
WHERE gender = 'F'
ORDER BY client_id
LIMIT 20;

-- name: q4_3_ten_largest_loans
SELECT loan_id, account_id, amount, duration, payments, status
FROM loans
ORDER BY amount DESC
LIMIT 10;

-- name: q4_4_transactions_above_50000
SELECT trans_id, account_id, trans_date, type_en, amount, balance
FROM transactions
WHERE amount > 50000
ORDER BY amount DESC
LIMIT 25;

-- name: q4_5_bad_loans_status_b_or_d
SELECT status, COUNT(*) AS loans
FROM loans
WHERE status IN ('B','D')
GROUP BY status;
