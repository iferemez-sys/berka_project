# Stage 10 - tidyverse (dplyr) + ggplot2 + plotly.
# install.packages(c("dplyr", "ggplot2", "plotly", "htmlwidgets"))   # once
library(dplyr); library(ggplot2); library(plotly); library(htmlwidgets)

acc <- read.csv("data/clean/account_summary.csv", stringsAsFactors = FALSE)
acc$status_label <- factor(acc$status_label, levels = c("finished_paid", "running_ok", "finished_not_paid", "running_in_debt"))
dir.create("docs/figures", showWarnings = FALSE)

# --- dplyr: filter / group_by / summarise ---
by_region <- acc %>%
  group_by(region) %>%
  summarise(loans = n(), bad_loans = sum(bad_loan), bad_rate = mean(bad_loan), .groups = "drop") %>%
  arrange(desc(bad_rate))
print(by_region)
by_status <- acc %>% group_by(status_label) %>% summarise(loans = n(), avg_amount = mean(amount), .groups = "drop")
print(by_status)

# --- Chart 1: ggplot2 boxplot - distribution of loan amount by loan status (shows spread, median, outliers) ---
p1 <- ggplot(acc, aes(x = status_label, y = amount, fill = status_label)) +
  geom_boxplot(show.legend = FALSE) +
  scale_y_continuous(labels = scales::comma) +
  labs(title = "Loan amount by loan status", x = NULL, y = "Loan amount (CZK)") +
  theme_minimal(base_size = 12)
ggsave("docs/figures/r_boxplot_amount_by_status.png", p1, width = 8, height = 5, dpi = 150)

# --- Chart 2: bar chart - bad-loan rate by region (comparison of categories); interactive via plotly ---
p2 <- ggplot(by_region, aes(x = reorder(region, bad_rate), y = bad_rate, text = paste0(region, ": ", round(100 * bad_rate, 1), "% of ", loans, " loans"))) +
  geom_col(fill = "#C55A11") + coord_flip() +
  scale_y_continuous(labels = scales::percent) +
  labs(title = "Bad-loan rate by region", x = NULL, y = "Share of loans with status B or D") +
  theme_minimal(base_size = 12)
ggsave("docs/figures/r_bar_bad_rate_by_region.png", p2, width = 8, height = 5, dpi = 150)
w <- ggplotly(p2, tooltip = "text")
saveWidget(w, "docs/figures/r_interactive_bad_rate_by_region.html", selfcontained = FALSE)
w   # shows the interactive chart in RStudio's Viewer
