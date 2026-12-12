# Results

## 1. Reproduction with the paper's weights (FL 56.8%, MI 18.6%, MA 17.3%, VA 7.2%)

### Balance, 2000-2013 averages

| Predictor | California | Synthetic |
|---|---|---|
| GDP per capita ($ thousands) | 48.70 | 42.06 |
| Share aged 15-29 (%) | 22.12 | 19.66 |
| PCE per capita ($ thousands) | 32.00 | 32.37 |
| Population growth (%/yr) | 0.91 | 1.02 |
| Unemployment rate (%) | 7.76 | 6.12 |
| PCE total ($ billions), as coded in 2024 | 1,163.92 | 441.59 |
| Population change (thousands/yr), as coded in 2024 | 328.14 | 163.65 |

### Gap, California minus synthetic (pp)

| Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 |
|---|---|---|---|---|---|---|
| Gap | -0.18 | -0.32 | +0.47 | +0.25 | -0.11 | +0.49 |

Mean gap 2015-2019: +0.16 pp. Pre-period RMSPE: 0.213.

## 2. Re-analysis (best of 6 optimizer starts for every unit)

| Specification | CA donor weights | Pre-period RMSPE | Mean post gap (pp) | Rank, RMSPE ratio | p | Rank, mean gap | p (one-sided) |
|---|---|---|---|---|---|---|---|
| A. Original predictors, 13-state pool, 2015-2019 | 12: 0.54, 26: 0.28, 37: 0.19 | 0.229 | +0.29 | 4 of 14 | 0.29 | 3 of 14 | 0.21 |
| B. Corrected predictors, 13-state pool, 2015-2019 | 12: 0.55, 26: 0.28, 25: 0.17, 37: 0.01 | 0.220 | +0.18 | 5 of 14 | 0.36 | 4 of 14 | 0.29 |
| C. Corrected predictors, 13-state pool, 2015-2018 | 12: 0.55, 26: 0.28, 25: 0.17, 37: 0.01 | 0.220 | +0.10 | 6 of 14 | 0.43 | 4 of 14 | 0.29 |
| D. Corrected predictors, 11 states with no law change in the window, 2015-2019 | 12: 0.51, 26: 0.38, 37: 0.08, 34: 0.02 | 0.236 | +0.26 | 6 of 12 | 0.50 | 4 of 12 | 0.33 |
| E. Corrected predictors, 9 states with no change 2000 to March 2019, 2015-2019 | 12: 0.51, 26: 0.38, 37: 0.08, 34: 0.03 | 0.236 | +0.26 | 5 of 10 | 0.50 | 4 of 10 | 0.40 |
| F. Corrected predictors, 7 states with no change in any calendar year 2000-2019, 2015-2019 | 36: 0.40, 34: 0.34, 16: 0.27 | 0.655 | -0.04 | 7 of 8 | 0.88 | 4 of 8 | 0.50 |

State codes are FIPS (6 = California). A p-value is California's rank divided by the number of units; the smallest possible value is 1/n.
