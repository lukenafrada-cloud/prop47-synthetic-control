# Did California's Prop 47 close retail stores?

**Jacob DeGraw, Luke Nafrada, Dean Shepherd** · BYU ECON 398, April 2024 · Python re-analysis by Luke Nafrada, December 2026

**Finding: there is no statistically detectable increase in California retail establishment closures after Prop 47.** The corrected estimates put California's retail exit rate 0.2–0.3 percentage points above its synthetic control in 2015–2019. In every specification, permutation p-values are 0.2 or higher.

![California's gap vs placebo states](results/placebo_corrected.png)

## Question

In November 2014, California's Proposition 47 raised the felony theft threshold from $400 to $950. A decade of headlines blamed it for retail store closures. A Pew study of 30 states found that raising felony thresholds did not raise property crime. We asked a narrower question: did Prop 47 raise the rate at which California retail establishments close?

## Method

- **Outcome:** retail trade (NAICS 44–45) establishment exit rate, by state and year. The source is the Census Bureau's Business Dynamics Statistics.
- **Design:** synthetic control (Abadie, Diamond & Hainmueller 2010). California is compared with a weighted blend of states that did not change their theft laws.
- **Predictors:** GDP per capita, personal consumption per capita, population growth, unemployment, the share of the population aged 15–29, and the exit rate in 2000, 2006 and 2013. Fit period: 2000–2013.
- **Inference:** in-space placebo tests. Each donor state is treated as if it had passed Prop 47. California's post/pre RMSPE ratio and its mean post-period gap are then ranked against the placebo states.

## What changed between the 2024 paper and this re-analysis

The 2024 paper reported that California's exit rate ran a consistent 0.5–0.75 percentage points above synthetic California in 2015–2019. Re-running the analysis from the raw data showed that this overstated the result:

1. **The yearly gaps were mixed.** With the paper's own donor weights, the gaps for 2015–2019 are −0.32, +0.47, +0.25, −0.11 and +0.49, which average +0.16 pp. The paper's Figure 1 shows the same pattern. The text misread it.
2. **Donor contamination.** Three donor states raised their own felony thresholds during the post-period: Massachusetts ($250 → $1,200, 2018), Virginia ($200 → $500, 2018) and Florida ($300 → $750, October 2019). Together they made up 81% of the paper's synthetic California. These changes came after the 2017 Pew report used to screen the donor pool.
3. **Texas re-entered the code.** Texas changed its theft value ladder in 2015. It was dropped from the donor pool in an earlier version of the do file but included again in the final version.
4. **Predictor definitions.** The paper describes per-capita consumption and population growth. The code used total consumption, which California exceeds every donor on by a wide margin, and the level change in population. The re-analysis uses the per-capita and growth versions.
5. **Inference.** The paper did not report a p-value. Permutation p-values range from 0.21 to 1.0 across specifications.
6. **Timing.** BDS years run March to March. 2015 is therefore the first year that could reflect a November 2014 change, so the apparent one-year lag is largely mechanical.

The full results are in [`results/summary.md`](results/summary.md).

| Specification | Mean gap 2015+ (pp) | p (RMSPE ratio) |
|---|---|---|
| Original predictors, 13-state pool | +0.17 | 0.43 |
| Corrected predictors, 13-state pool | +0.31 | 0.36 |
| Corrected predictors, post-period ends 2017 (before any donor changed its law) | +0.23 | 0.36 |
| Corrected predictors, only the 10 states that never changed their law | +0.23 | 1.00 (poor pre-period fit) |

## Repository

```
original/   2024 Stata do file, paper (PDF) and figures, unchanged
data/       BDS retail extract and state macro variables (FRED, BEA, BLS, Census)
python/     build_panel.py (panel), synth.py (synthetic control + placebo test), run_all.py
results/    summary.md, robustness_results.json, placebo_corrected.png
```

To reproduce:

```
pip install -r requirements.txt
cd python && python run_all.py
```

The synthetic control weights come from a nested, non-convex optimization, so exact weights can differ slightly between runs and between Stata and Python. The conclusions above hold across every run.

## Limitations

- The analysis is at the state level. Closures in specific cities, such as San Francisco, can be large while the statewide rate barely moves.
- Exit rates do not separate theft-driven closures from closures driven by e-commerce or other causes.
- The donor pool is small: 10–13 states.

## References

- Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *JASA*, 105(490), 493–505.
- The Pew Charitable Trusts (2017). *The Effects of Changing Felony Theft Thresholds.*
- U.S. Census Bureau. Business Dynamics Statistics.
