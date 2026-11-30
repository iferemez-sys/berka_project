# Stages 11-12 - Power BI (build guide) and tool comparison

> A `.pbix` file can only be created in Power BI Desktop (Windows). This guide + `power_query.m` + `measures.dax` contain everything needed;
> building it takes about 45-60 minutes.

## Stage 11 - Import, Power Query, data model, DAX

1. **Get data** -> Text/CSV: `data/clean/clients.csv`, `loans.csv`, `transactions.csv` (optional: `account_summary.csv`). Excel alternative: `excel/berka_excel_project.xlsx`
   (sheets `clients`, `loans`, `transactions`; the *formula* columns are loaded as values).
2. **Power Query** (Transform data): promote headers, set column types (dates = Date, amount/balance = Decimal number), remove duplicates on the key
   columns, add `amount_band`. Ready-made M code: [`power_query.m`](power_query.m). Keep `BasePath` as a parameter so the file moves between computers.
3. **Model view - relationships**
   | From (one) | To (many) | Cardinality |
   |---|---|---|
   | `clients[client_id]` | `loans[client_id]` | 1 : 1 (single direction) |
   | `loans[account_id]` | `transactions[account_id]` | 1 : * (loans filter transactions) |
   | `Calendar[Date]` | `transactions[trans_date]` | 1 : * |
   Mark `Calendar` as a date table.
4. **DAX measures**: [`measures.dax`](measures.dax) - at least **Bad Loan %**, **Portfolio**, **Avg Balance** as the brief requires.
   Check: Bad Loan % = **11.1 %** (76 / 682), Portfolio = **103,261,740 CZK**, Avg Balance (good vs bad loans) = **41,286 vs 35,175 CZK**.

## Stage 12 - Dashboard design (single page 16:9)

| Zone | Content |
|---|---|
| Top-left | Title + 4 KPI **cards**: Loans, Portfolio (CZK), Bad Loan %, Avg Balance |
| Left column | **Slicers**: Region (list), Loan duration (buttons 12/24/36/48/60), Loan status (A/B/C/D), Loan year |
| Centre-top | **Clustered bar**: Bad Loan % by region (sorted), reference line = overall rate |
| Centre-bottom | **Column chart**: Bad Loan % by `amount_band` (shows the strongest effect: Q4 = 19.9 %) |
| Right | **Line chart**: Monthly Volume 1994 (Calendar[Month]) with trend line (Analytics pane) |
| Bottom | **Matrix**: region x duration, Bad Loan %, conditional-format background colour scale |
Design rules: one colour for "bad" (orange `#C55A11`), one for neutral (navy `#1F3864`); sort bars; no 3-D; titles say what the reader should see
("Largest loans go bad twice as often").  Add **Bookmarks** (All loans / Big loans only) and **drill-through** from region to a loan table.
Publish: Home > Publish > My workspace > Share (or "Publish to web" only for non-confidential data).

### Re-build the main page in Tableau Public / Looker Studio and compare
Fill the table after you have tried both - the "typical" column is general knowledge, the last two columns are YOUR measurements.

| Criterion | Power BI Desktop | Tableau Public | Looker Studio | Typical difference | Your time (min) / rating 1-5 |
|---|---|---|---|---|---|
| Data import of 3 CSV + relationships | Power Query + model view | Data source tab, drag tables into relationships | CSV needs upload to Google Sheets / BigQuery; blending is limited | Power BI strongest for modelling | |
| Calculations | DAX (powerful, steeper learning curve) | Calculated fields / LOD | Calculated fields (basic) | | |
| Interactivity (slicers, cross-filter) | Excellent, cross-highlighting by default | Excellent, filters + actions | Good, filter controls | | |
| Sharing | Power BI Service (licence for sharing) | Tableau Public = fully public | Free link sharing, Google accounts | Looker Studio easiest to share | |
| Cost | Desktop free | Public free (data is public!) | Free | | |
| Ease for a beginner | medium | medium-high (very visual) | easy | | |
Write 3-4 sentences about your own experience under the table (what was faster, what was impossible, which you would use for a real bank).
