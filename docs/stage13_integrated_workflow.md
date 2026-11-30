# Stage 13 - Integrated analytical workflow
**Question: which customer segment has the highest bad-loan risk?**  Bad loan = status B or D.  682 loans, 76 bad (11.1 %).

## Flow
`Excel (clean + formulas, Stage 1-3)  ->  Power Query / Pandas cleaning (Stage 8)  ->  SQL aggregation (Stage 5)  ->  Python statistics (Stage 7, 13)  ->  R cross-check (Stage 9)  ->  Power BI dashboard (Stage 11-12)`

## Answer (same in Excel, SQL and Python)
| Tool | Result |
|---|---|
| Excel (`Analysis` sheet, amount quartiles) | Q4 (> 210,654 CZK): **19.9 %**, Q1-Q3: 7.6 / 7.6 / 9.4 % |
| SQL (`sql/output/q5_6_bad_loan_rate_by_amount_band.csv`) | 4th amount band: **19.9 %** (34 of 171) |
| Python (`docs/results/segment_risk_pandas.csv`) | Q4: **19.9 %**, 95 % interval 14.6-26.5 %, chi-square p = 0.0004 |

**Highest-risk segment: loans above about 210,000 CZK (top quartile by amount).** It is the only dimension where differences are statistically significant.
Other candidates: north Moravia 16.2 % (19/117) and south Bohemia 14.8 % (9/61) - higher than 11.1 %, but with region as a whole chi-square p = 0.12, so this may be chance.
Duration, age band, gender and district salary show no significant differences (p = 0.68-0.99). Big loans with 36 months: 29 % bad (31 loans) - interesting, too small to trust.
SQL and Pandas give identical counts for regions (checked in the script).

## Which tool suits each step best
| Step | Best tool | Why |
|---|---|---|
| Look at the data, quick formulas, ad-hoc check | **Excel** | immediate, visual, everyone can audit a formula |
| Repeatable import & type fixing | **Power Query** (or Pandas) | steps are recorded and re-run on refresh |
| Joins and group-by on larger tables, sharing logic with a database team | **SQL** | declarative, fast, set-based, reproducible query files |
| Cleaning with many rules, statistics, tests, modelling | **Python / Pandas** | loops, functions, scipy (chi-square, confidence intervals) |
| Statistical cross-check, publication-quality static plots | **R** | built-in stats, ggplot2 |
| Interactive reporting for managers | **Power BI** | slicers, cross-filtering, scheduled refresh, sharing |
For *this* question the deciding step is Python (significance test and confidence intervals); SQL and Excel confirm it quickly; Power BI is for communicating it.

## Caveats found on the way
* **Right-censoring:** loans granted in 1998 show only 2.5 % bad vs 13-14 % for 1994-1997 (`docs/results/bad_rate_by_loan_year.csv`) because they have had little time to go wrong. "Good" (status A or C) includes running loans that may still fail.
* Balance information exists only for the 215 accounts with transactions in 1994 (good loans 41,286 vs bad loans 35,175 CZK average balance) - treat as indicative.
* The data imply 0 % interest (payments x duration = amount for every loan).
