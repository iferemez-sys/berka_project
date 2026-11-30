# Stage 10 - why these charts (R, ggplot2 / plotly)
* **Boxplot of loan amount by status** (`r/stage10_visualisation.R`): the question is "how are amounts *distributed* in good vs bad loans?". A boxplot shows median, spread and
  outliers for four groups at once; a bar of averages would hide the spread. Result to look for: loans in debt (D) and finished-not-paid (B) have higher medians than paid loans (A).
* **Bar chart of bad-loan rate by region** (interactive with `ggplotly`): comparing one rate across eight categories. Horizontal bars sorted by value are easiest to read and the
  tooltip shows the number of loans, which matters because several regions have fewer than 70 loans.
* Not used: pie charts (8 regions, hard to compare), line charts for categories (implies order).
(The R scripts could not be executed in the environment where this package was prepared; the Python reference numbers in `docs/results/python_reference_stats.csv` are what the R output should match.)
