#!/usr/bin/env bash
# Re-creates everything from data/prepared (Python 3.10+, pandas, numpy, scipy, matplotlib). Run from the repository root.
set -e
python python/01_make_raw.py            # Stage 0  : deliberately dirty data/raw
python python/stage8_cleaning.py        # Stage 8  : raw -> data/clean
python sql/run_sql.py                   # Stage 4-5: SQLite database + query results in sql/output
python python/stage6_pure_python.py     # Stage 6
python python/stage7_numpy_pandas.py    # Stage 7
python python/export_reference_stats.py # reference numbers for the R script
python python/stage13_integrated_analysis.py
python python/stage14_rule_evaluation.py
# R (RStudio): source("r/stage9_descriptive.R"); source("r/stage10_visualisation.R")
