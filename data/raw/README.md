# data/raw - deliberately "dirty" tables (created by `python/01_make_raw.py`, seed 42)
Built from `data/prepared/*.csv` (clean Stage-0 output) so that Stage 8 has realistic problems to fix. Exact counts: `problem_log.csv`.

| Table | Problem | Count |
|---|---|---|
| clients | duplicated rows | 14 |
| clients | blank `avg_salary` | 20 (3 %) |
| clients | misspelled `district_name` (deleted / doubled / swapped letter) | 8 |
| loans | duplicated rows | 14 |
| loans | blank `payments` | 20 (3 %) |
| loans | `date` rewritten as `dd.mm.yyyy` text instead of YYMMDD number | 205 (30 %) |
| transactions | duplicated rows | 294 |
| transactions | blank `operation` (extra to the blanks that already exist in the real data) | 367 (3 %) |
| transactions | `date` rewritten as `dd.mm.yyyy` | 4,417 (30 %) |

Natural problems of the real data (not injected): Czech labels (PRIJEM, VYDAJ, ...), gender hidden in `birth_number` (women: month + 50), `operation`/`k_symbol` blank for interest items.
`districts.csv` is the reference table (id, name, region, average salary) used to repair names and salaries.
