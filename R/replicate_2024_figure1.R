# Replicates Figure 1 of DeGraw, Nafrada & Shepherd (2024) with R's Synth package
# (Abadie, Diamond & Hainmueller), following original/398_finalproject.do, line 62:
#   synth estabs_exit_rate gdppc perecnt_age15_29 pce pop_change unemp
#         estabs_exit_rate(2013) estabs_exit_rate(2006) estabs_exit_rate(2000),
#         trunit(6) trperiod(2014) xperiod(2000(1)2013) nested fig
# Same 14-state donor pool as the do file (Texas included), predictors coded as in 2024
# (total PCE, population change in levels). Synth's default optimizers (Nelder-Mead, BFGS).
# Stata is not used here; R's Synth implements the same estimator.
#
#   cd R && Rscript replicate_2024_figure1.R
# Writes ../results/r_replication_2024_weights.csv and ../results/r_replication_2024_path.csv
suppressMessages(library(Synth))

bds <- read.csv("../data/bds_retail_44-45_by_state_year.csv", colClasses = c(st = "character"))
bds <- subset(bds, sector == "44-45")
bds$statenum <- as.integer(bds$st)
macro <- read.csv("../data/macro-variables-by-state-v4.csv", fileEncoding = "latin1")
d <- merge(bds[, c("statenum", "year", "estabs_exit_rate")],
           macro[, c("statenum", "year", "gdp", "pop", "pce", "unemp", "age15_29")],
           by = c("statenum", "year"))
d <- d[order(d$statenum, d$year), ]
d$gdppc <- d$gdp / d$pop
d$pop_change <- ave(d$pop, d$statenum, FUN = function(x) c(NA, diff(x)))
d$perecnt_age15_29 <- (d$age15_29 / 1000) / d$pop
d <- subset(d, year < 2020 & statenum %in% c(16, 48, 55, 19, 26, 12, 23, 25, 36, 34, 42, 54, 51, 37, 6))
d$name <- as.character(d$statenum)

dp <- dataprep(foo = d,
  predictors = c("gdppc", "perecnt_age15_29", "pce", "pop_change", "unemp"),
  predictors.op = "mean", time.predictors.prior = 2000:2013,
  special.predictors = list(list("estabs_exit_rate", 2013, "mean"),
                            list("estabs_exit_rate", 2006, "mean"),
                            list("estabs_exit_rate", 2000, "mean")),
  dependent = "estabs_exit_rate", unit.variable = "statenum", unit.names.variable = "name",
  time.variable = "year", treatment.identifier = 6,
  controls.identifier = setdiff(unique(d$statenum), 6),
  time.optimize.ssr = 2000:2013, time.plot = 2000:2019)
s <- synth(dp, verbose = FALSE)

w <- s$solution.w[, 1]
syn <- as.numeric(dp$Y0plot %*% s$solution.w)
ca <- as.numeric(dp$Y1plot)
write.csv(data.frame(statenum = as.integer(names(w)), weight = round(w, 4)),
          "../results/r_replication_2024_weights.csv", row.names = FALSE)
write.csv(data.frame(year = 2000:2019, california = ca, synthetic = round(syn, 4), gap = round(ca - syn, 4)),
          "../results/r_replication_2024_path.csv", row.names = FALSE)
cat("Weights > 0.01:\n"); print(round(w[w > 0.01], 3))
cat("Mean gap 2015-2019:", round(mean((ca - syn)[16:20]), 2), "pp\n")
