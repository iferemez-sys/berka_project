# Stage 9 - R and RStudio: vectors, data frames, functions, descriptive statistics.
# Open the repository as an RStudio project (working directory = repository root) and run: source("r/stage9_descriptive.R")
# Uses only base R.  NOTE: written for R >= 4.0; run it once in RStudio to confirm the output matches the Python table.

acc <- read.csv("data/clean/account_summary.csv", stringsAsFactors = FALSE)
str(acc)

# --- vectors ---
amount   <- acc$amount
payments <- acc$payments
balance  <- acc$avg_balance            # NA for accounts without 1994 transactions
bad      <- acc$bad_loan == 1

# --- custom function (returns a named vector) ---
describe <- function(x) {
  x <- x[!is.na(x)]
  c(n = length(x), mean = mean(x), median = median(x), sd = sd(x),
    q1 = unname(quantile(x, 0.25)), q3 = unname(quantile(x, 0.75)), min = min(x), max = max(x))
}

stats <- data.frame(
  amount      = describe(amount),
  payments    = describe(payments),
  avg_balance = describe(balance)
)
print(round(stats, 2))
cat("\nsummary(amount):\n"); print(summary(amount))

# --- good vs bad loans ---
cmp <- data.frame(
  group = c("good loans (A, C)", "bad loans (B, D)"),
  n_accounts_with_balance = c(sum(!bad & !is.na(balance)), sum(bad & !is.na(balance))),
  mean_balance   = c(mean(balance[!bad], na.rm = TRUE), mean(balance[bad], na.rm = TRUE)),
  median_balance = c(median(balance[!bad], na.rm = TRUE), median(balance[bad], na.rm = TRUE)),
  mean_amount    = c(mean(amount[!bad]), mean(amount[bad]))
)
print(cmp)

# --- R vs Python in one table (python_reference_stats.csv is produced by python/export_reference_stats.py) ---
py <- read.csv("docs/results/python_reference_stats.csv", stringsAsFactors = FALSE)
r_long <- do.call(rbind, lapply(c("amount", "payments", "avg_balance"), function(v)
  data.frame(variable = v, statistic = rownames(stats), r = unname(stats[[v]]))))
extra <- data.frame(
  variable  = c("avg_balance_good", "avg_balance_good", "avg_balance_good", "avg_balance_bad", "avg_balance_bad", "avg_balance_bad"),
  statistic = c("n", "mean", "median", "n", "mean", "median"),
  r = c(cmp$n_accounts_with_balance[1], cmp$mean_balance[1], cmp$median_balance[1],
        cmp$n_accounts_with_balance[2], cmp$mean_balance[2], cmp$median_balance[2]))
r_long <- rbind(r_long, extra)
both <- merge(py, r_long, by = c("variable", "statistic"))
both$difference <- round(both$r - both$python, 4)
print(both[order(both$variable, both$statistic), ])
dir.create("docs/results", showWarnings = FALSE)
write.csv(both, "docs/results/r_vs_python_table.csv", row.names = FALSE)
cat("\nMax absolute difference R vs Python:", max(abs(both$difference)), "\n")
