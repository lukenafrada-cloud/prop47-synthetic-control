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

## How this re-analysis relates to the 2024 paper

The re-analysis keeps the paper's research design and formalizes the paper's own caveats. In one place it corrects the paper's headline number.

### What the 2024 paper already got right

- **Screening donors for contamination.** The paper dropped every state that the Pew report listed as having raised its felony theft threshold since 2000. It explicitly accepted a smaller donor pool to avoid confounding. The re-analysis uses the same rule and only updates the list (see below).
- **The intended predictors.** The paper specifies GDP per capita, personal consumption per capita, population growth, unemployment and the 15–29 age share. Its Table 2 reports them that way. These are the predictors the re-analysis uses.
- **Weak GDP fit.** The paper flagged that synthetic California could not match California's GDP per capita ($48.7K vs $42.1K) given the donor pool.
- **A small effect.** The paper concluded that any effect was minuscule relative to roughly 100,000 California retail establishments. It also concluded that the media coverage was sensationalized.
- **A placebo test that didn't single California out.** The paper ran placebo tests for every donor state. It noted that California was on the high end but not the most extreme, and that one comparable state had a poor pre-period fit. It read this as at most a "minute" effect.
- **A one-year lag before any effect.** The paper noted that the gaps only open after 2014 and attributed this to the time shoplifters and store owners need to respond.
- **Data limitations.** The paper noted that exit rates cannot separate theft-driven closures from moves to online sales, and that no public data on theft losses exists.

### What the re-analysis changes or adds

1. **The size and consistency of the gap.** The paper states that California rose "consistently above" its synthetic, by 0.5–0.75 percentage points every year from 2015 to 2019. With the paper's own donor weights, the yearly gaps are −0.32, +0.47, +0.25, −0.11 and +0.49, an average of +0.16 pp. California is below its synthetic in 2015 and 2018, as the paper's Figure 1 also shows.
2. **Donors that changed their laws after the Pew report.** The Pew report used for screening was published in 2017. After it, Massachusetts ($250 → $1,200, 2018), Virginia ($200 → $500, 2018) and Florida ($300 → $750, October 2019) raised their thresholds. Together they made up 81% of the paper's synthetic California. The re-analysis tests a post-period that ends in 2017, and a pool of only the 10 states that never changed their laws.
3. **Texas in the final code.** The paper's donor pool is 13 states. The final do file adds back Texas, which changed its theft value ladder in 2015, so the code runs with 14. The re-analysis uses the paper's 13.
4. **Predictors in the code.** The final do file used total consumption, which California exceeds every donor on by a wide margin, and the level change in population. These differ from the per-capita and growth measures the paper describes. The re-analysis implements the paper's stated definitions.
5. **Formal inference.** The paper read the placebo chart visually. The re-analysis computes permutation p-values from post/pre RMSPE ratios and mean post-period gaps. They range from 0.21 to 1.0 across specifications.
6. **An additional explanation for the lag.** BDS years run March to March, so 2015 is the first year that could reflect a November 2014 change. That timing alone would produce a one-year lag. It complements the paper's behavioral explanation rather than replacing it.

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
- As the 2024 paper noted, exit rates do not separate theft-driven closures from closures driven by e-commerce or other causes, and there is no public data on theft losses.
- The donor pool is small: 10–13 states.

## References

- Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *JASA*, 105(490), 493–505.
- The Pew Charitable Trusts (2017). *The Effects of Changing Felony Theft Thresholds.*
- U.S. Census Bureau. Business Dynamics Statistics.
