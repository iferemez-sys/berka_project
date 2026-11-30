# Stage 14 - Final mini-project report
## Problem
Which lending rules would reduce bad loans without losing too many good clients?

## Data source
Berka dataset (anonymised Czech bank, Kaggle), supplied as `ff_data_analitcs.xlsx`. Prepared sample: 682 loans (one per account), their owner-clients, and all 1994 transactions of those accounts (14,724 rows).

## Method (every step is a file in this repository)
| # | Step | Tool | File |
|---|---|---|---|
| 0-3 | Dataset prep, formulas, validation, conditional formatting, KPIs, dashboard | Excel | `excel/berka_excel_project.xlsx` |
| 4-5 | Schema, keys, single-table and analytical queries | SQL (SQLite) | `sql/` |
| 6 | Risk bands without libraries | Python | `python/stage6_pure_python.py` |
| 7 | Pandas / NumPy exploration | Python | `python/stage7_numpy_pandas.py` |
| 8 | Cleaning of the deliberately dirty raw data | Python | `python/stage8_cleaning.py` |
| 9-10 | Descriptive statistics and charts | R | `r/` |
| 11-12 | Power Query, DAX, dashboard | Power BI | `powerbi/` |
| 13 | Segment analysis, tool comparison | Python/SQL | `python/stage13_integrated_analysis.py` |
| 14 | Rule evaluation | Python | `python/stage14_rule_evaluation.py` |

## Data problems found and how they were handled
* Excel import turned small interest amounts into dates (e.g. 11.10 -> 11 Oct 2026); 36 values in the 1994 subset were recovered, the damaged district unemployment columns A12/A13 were not used.
* Workbook transaction sheet truncated at 1,048,575 rows.
* Dates as YYMMDD numbers, Czech labels, gender hidden in `birth_number`; in the raw test data also duplicates, blanks, two date formats and misspelled districts (`data/raw/README.md`). The cleaning script reproduced the prepared tables exactly (row counts, `payments`, `avg_salary`).

## Findings
1. Bad-loan rate **11.1 %** (76/682). Portfolio 103.3 million CZK.
2. **Loan size is the strongest signal**: top quartile (> ~210k CZK) **19.9 %** vs 7.6 % for the smaller half (p = 0.0004).
3. Regional gaps (north Moravia 16.2 %, south Bohemia 14.8 %, north Bohemia 1.6 % with 62 loans) are **not statistically significant** (p = 0.12); duration, age, gender, district salary show no significant effect.
4. Accounts of bad loans have a lower average balance in 1994 (35,175 vs 41,286 CZK; 215 accounts only).

## Rules tested (held-out test half; "decline" = rule would have rejected the loan)  - `docs/results/rules_evaluation.csv`
| Rule | Declined | Bad loans prevented | Good loans lost | Bad rate declined / accepted |
|---|---|---|---|---|
| R1 amount > 194k (Q3 of training half) | 32 % | 44.7 % | 30.4 % | 15.2 % / 8.8 % |
| R2 amount > 300k | 11.7 % | 15.8 % | 11.2 % | 14.6 % / 10.4 % |
| R4 three risky regions | 41 % | 50.0 % | 40.1 % | 13.2 % / 9.2 % |
| R5 R1 or R4 | 61 % | 73.7 % | 59.0 % | 13.2 % / 7.2 % |
On all 682 loans R1 prevents 47.4 % of bad loans and loses 26.2 % of good loans; R2 prevents 22.4 % and loses 10.7 %.

## Recommendation
* **Do not use a hard decline rule on amount alone**: to stop about half of the bad loans R1 also rejects roughly 3 of 10 good loans - a weak trade-off (ratio about 1.5-1.8).
* **Use loan size as a trigger for extra scrutiny** for loans above about 200,000 CZK (manual review, proof of income, collateral or a lower limit for long terms), where the bad rate is about 18-20 %.
* **Do not build region rules**: they cost 40 % of good loans and the regional differences are not significant.
* Re-test with a longer observation window: young loans (1998) cannot yet show their final status.

## Limitations
One year of transactions, 682 loans (76 bad), "good" includes still-running loans, a single random split (the ranking of rules is stable but the exact percentages move with the split), no income, collateral or credit-history variables. Interest rate is not modelled because the data imply 0 %.

## Reflection
The hardest step was the Power BI dashboard, because every slicer and every click on a chart changes all the other visuals: filtering to 1998 emptied Avg Balance and Monthly Volume (transactions only cover 1994), and one clicked month silently changed the Avg Balance card until I cleared the selection. The biggest surprise was Excel: it quietly damaged some decimal values on import, and I only found it by checking the cleaned tables against the prepared ones. The data issue that could change the conclusion most is the age of the loans - 1998 loans look safe (2.5 % bad) only because they have not had time to go bad, and "good" still includes running loans, so the real bad rate is probably higher. With more time I would re-test the rules on a longer observation window, add a real date axis with a trend line in Power BI, and rebuild the dashboard in Tableau or Looker Studio to compare the tools.
