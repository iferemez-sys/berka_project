# 10-minute presentation outline (8 slides)
1. **Problem & question** (1 min) - bad loans cost money; which rules reduce them without losing good clients?
2. **Data** (1 min) - Berka bank, 682 loans, 14.7k transactions of 1994; what was cleaned (dates, duplicates, blanks, Excel damage).
3. **Workflow** (1 min) - the tool-per-step diagram from `docs/stage13_integrated_workflow.md`.
4. **Descriptive picture** (1.5 min) - KPIs, distribution of amounts (Excel / Power BI dashboard screenshot).
5. **Main finding** (2 min) - amount quartiles chart: 19.9 % vs 7.6 %; region differences are not significant (confidence-interval chart `py_segment_risk.png`).
6. **Rules and trade-off** (2 min) - `py_rule_tradeoff.png`; what each rule costs in good clients.
7. **Recommendation & limitations** (1 min) - scrutiny instead of rejection for > ~200k CZK; censoring of young loans.
8. **Reflection** (0.5 min) - what I learned; Q&A. (Peer review: ask a classmate to run `run_all.sh` / open the README and note what was unclear.)
