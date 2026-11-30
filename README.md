# Project 8 - Bank clients, loans and transactions (Czech bank, Berka)
**Google Sheets:** https://docs.google.com/spreadsheets/d/1PYipRQ8aK4XhEH1ouQqd4hBuIPOicVNQF9k1jnJD9GU/edit?usp=sharing

**Goal:** find which loans go bad - and which lending rules would reduce bad loans without losing too many good clients.
Data: Berka dataset (Kaggle). Sample used: 682 loans, their 682 owner-clients, 14,724 transactions (1994) of those accounts.

## Where each stage lives (work is kept in one folder per tool)
| Stage | Topic | Location |
|---|---|---|
| 0 | Dataset, prepared tables, deliberately dirty raw tables | `data/prepared`, `data/raw`, `data/original`, `python/00_prepare_stage0.py`, `python/01_make_raw.py` |
| 1-3 | Excel: formulas, validation, conditional formatting, KPIs, dashboard | `excel/berka_excel_project.xlsx` (sheet `README` inside) |
| 4-5 | SQL (SQLite): schema + basic and analytical queries | `sql/` (results in `sql/output/`, database `data/berka.db`) |
| 6 | Pure Python | `python/stage6_pure_python.py` |
| 7 | NumPy and Pandas | `python/stage7_numpy_pandas.py` |
| 8 | Cleaning and aggregation, data dictionary | `python/stage8_cleaning.py`, `data/clean/` |
| 9-10 | R and RStudio, ggplot2 / plotly | `r/` (not executed when this package was made) |
| 11-12 | Power BI: Power Query, DAX, dashboard guide, tool comparison | `powerbi/` |
| 13 | Integrated workflow (Excel -> SQL -> Python -> R -> Power BI) | `docs/stage13_integrated_workflow.md`, `python/stage13_integrated_analysis.py` |
| 14 | Final report, presentation outline | `docs/stage14_report.md`, `docs/presentation_outline.md` |
The Colab notebook for Stages 6-8 and 13 is `notebooks/berka_colab.ipynb`.

## How the data moves
`data/prepared` (clean Stage-0 output, = Excel sheets) -> `python/01_make_raw.py` -> `data/raw` (dirty) -> `python/stage8_cleaning.py` -> `data/clean` -> SQL / Python / R / Power BI.
The cleaning script reproduces the prepared tables exactly, which proves the cleaning is correct.

## Re-run
`./run_all.sh` (Python 3.10+, pandas, numpy, scipy, matplotlib). R scripts: open the folder as an RStudio project and `source()` them.

## Main results
* Bad-loan rate 11.1 % (76 of 682); portfolio 103.3 million CZK.
* The only statistically significant driver is **loan size**: loans above ~210k CZK go bad 19.9 % of the time vs 7.6 % for the smaller half (p = 0.0004).
* Regional differences are not significant (p = 0.12). Declining all large loans would lose about 3 good loans for every 4-5 bad ones prevented - use it as a trigger for extra review instead.
* Loans from 1998 look safe (2.5 % bad) only because they are young.
Full report: `docs/stage14_report.md`.

## Known limits
Excel damaged some decimal values on import (36 recovered), the workbook's transaction sheet is cut at 1,048,575 rows, balances exist for 215 accounts only, data imply 0 % interest.
