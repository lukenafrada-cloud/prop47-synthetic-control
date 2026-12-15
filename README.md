# Did California's Prop 47 close retail stores?

**Jacob DeGraw, Luke Nafrada, Dean Shepherd** · BYU ECON 398, April 2024 · Python re-analysis by Luke Nafrada, December 2026

**Finding: there is no statistically detectable increase in California retail establishment closures after Prop 47.** In the five well-fitting specifications, California's retail exit rate is 0.10 to 0.29 percentage points above its synthetic control in 2015–2019. Every permutation p-value is 0.21 or higher, and a second, independent implementation reaches the same conclusion.

![California's gap vs placebo states](results/placebo_corrected.png)

## Question

In November 2014, California's Proposition 47 made $950 the effective felony line for retail theft by requiring that theft and shoplifting of $950 or less be charged as misdemeanors. A decade of headlines blamed it for retail store closures. A Pew study of 30 states found that raising felony thresholds did not raise property crime. We asked a narrower question: did Prop 47 raise the rate at which California retail establishments close?

## Method

- **Outcome:** retail trade (NAICS 44–45) establishment exit rate, by state and year. The source is the Census Bureau's Business Dynamics Statistics.
- **Design:** synthetic control (Abadie, Diamond & Hainmueller 2010). California is compared with a weighted blend of states that did not change their theft laws.
- **Predictors:** GDP per capita, personal consumption per capita, population growth, unemployment, the share of the population aged 15–29, and the exit rate in 2000, 2006 and 2013. Fit period: 2000–2013.
- **Inference:** in-space placebo tests. Each donor state is treated as if it had passed Prop 47. California's post/pre RMSPE ratio and its mean post-period gap are then ranked against the placebo states.
- **Optimization:** the search over predictor weights is non-convex, so every state, California and placebos alike, is fit from six optimizer starts and the best pre-period fit is kept.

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

1. **The size and consistency of the gap.** The paper states that California rose "consistently above" its synthetic, by ".5% to .75%" every year from 2015 to 2019. With the paper's own donor weights, the yearly gaps are −0.32, +0.47, +0.25, −0.11 and +0.49, an average of +0.16 pp. These weights reproduce the paper's balance table but not its Figure 1. Rerunning the do file's specification in R's Synth package (`R/replicate_2024_figure1.R`) reproduces the figure with weights FL 0.48, MI 0.40, NC 0.10, ID 0.02, giving gaps of −0.15, +0.66, +0.36, +0.26 and +0.66 (mean +0.36 pp). Neither version is "consistently above" its synthetic by 0.5–0.75 pp.
2. **Donors that changed their laws.** The Pew report used for screening covers changes through 2016. Checking each donor's statutes found six more. Because BDS year t counts closures from March of t−1 to March of t, the 2015–2019 window ends in March 2019. Massachusetts ($250 → $1,200, April 2018) and Virginia ($200 → $500, July 2018) changed inside the window, affecting only BDS year 2019. Iowa ($1,000 → $1,500, July 2019) and Florida ($300 → $750, October 2019) changed after it. Wisconsin raised its line from $1,000 to $2,500 and Maine lowered its Class C theft line from $2,000 to $1,000, both in September 2001, early in the pre-period; Pew's list missed both. The re-analysis tests a window ending in 2018, an 11-state pool without Massachusetts and Virginia, and a 9-state pool that also drops Wisconsin and Maine. Sources are in [`VERIFICATION.md`](VERIFICATION.md).
3. **Texas in the final code.** The paper's donor pool is 13 states. The final do file adds back Texas, which changed its theft value ladder in 2015, so the code runs with 14. The re-analysis uses the paper's 13.
4. **Predictors in the code.** The final do file used total consumption, which California exceeds every donor on by a wide margin, and the level change in population. These differ from the per-capita and growth measures the paper describes. The re-analysis implements the paper's stated definitions.
5. **Formal inference.** The paper read the placebo chart visually. The re-analysis computes permutation p-values from post/pre RMSPE ratios and mean post-period gaps. They range from 0.21 to 1.00 across specifications.
6. **Placebos fit the same way as California.** The 2024 do file fits California with Stata's `nested` option but runs the placebo loop without it, so the placebo states got Stata's quicker regression-based fit. The re-analysis fits every state with the same procedure.
7. **An additional explanation for the lag.** BDS years run March to March, so 2015 is the first year that could reflect a November 2014 change. That timing alone would produce a one-year lag. It complements the paper's behavioral explanation rather than replacing it.

The full results are in [`results/summary.md`](results/summary.md).

| Specification | Pre-period RMSPE | Mean gap (pp) | p (RMSPE ratio) | p (mean gap) |
|---|---|---|---|---|
| A. Original predictors, 13-state pool, 2015–2019 | 0.229 | +0.29 | 0.29 | 0.21 |
| B. Corrected predictors, 13-state pool, 2015–2019 | 0.220 | +0.18 | 0.36 | 0.29 |
| C. Corrected predictors, 13-state pool, 2015–2018 (ends before Massachusetts and Virginia changed theirs) | 0.220 | +0.10 | 0.43 | 0.29 |
| D. Corrected predictors, 11 states with no change in the window | 0.236 | +0.26 | 0.50 | 0.33 |
| E. Corrected predictors, 9 states with no change from 2000 to March 2019 | 0.236 | +0.26 | 0.50 | 0.40 |
| F. Corrected predictors, 7 states with no change in any calendar year 2000–2019 | 0.655 | −0.04 | 0.88 | 0.50 |

Spec F drops Florida and Iowa even though their changes fall after the window. Without Florida no donor blend tracks California, so F's pre-period error is three times spec B's and it is a weak test.

## Repository

```
original/   2024 Stata do file, paper (PDF) and figures, unchanged
data/       BDS retail extract and state macro variables (FRED, BEA, BLS, Census)
python/     build_panel.py (panel), synth.py (synthetic control + placebo test), run_all.py,
            verify_independent.py (independent cross-check without pysyncon)
results/    summary.md, robustness_results.json, placebo_corrected.png, independent_check.json
```

To reproduce:

```
pip install -r requirements.txt
cd python && python run_all.py            # about 13 minutes
python verify_independent.py              # optional cross-check
```

The search over predictor weights is non-convex, and a single optimizer run can stop at a local optimum (Becker & Klößner 2018). The code therefore fits California and every placebo state from six starting points and keeps the best pre-period fit. This is why the Python weights differ from the 2024 Stata weights (`results/summary.md`: section 1 for Stata, section 2 for Python). `verify_independent.py` re-estimates everything with a separately written solver. It reproduces the permutation p-values exactly in specifications A and B. In C–F, California's placebo rank moves by at most two places (out of 8 to 14 states, California included), and no p-value in either implementation is below 0.21. Package versions are pinned in `requirements.txt`.

## Limitations

- The analysis is at the state level. Closures in specific cities, such as San Francisco, can be large while the statewide rate barely moves.
- As the 2024 paper noted, exit rates do not separate theft-driven closures from closures driven by e-commerce or other causes, and there is no public data on theft losses.
- The donor pool is small: 7–13 states, and Florida carries about half the weight in every well-fitting specification.
- The retail data are the Census BDS 2021 release. Later releases revise these figures slightly (California's 2018 exit rate is 8.67% here and 8.84% in the 2022 release).

## References

- Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *JASA*, 105(490), 493–505.
- Becker, M., & Klößner, S. (2018). Fast and reliable computation of generalized synthetic controls. *Econometrics and Statistics*, 5, 1–19.
- The Pew Charitable Trusts (2017). *The Effects of Changing Felony Theft Thresholds.*
- U.S. Census Bureau. Business Dynamics Statistics.
