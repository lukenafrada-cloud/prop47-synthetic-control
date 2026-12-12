"""Reproduce the 2024 paper, then run the corrected specifications.

    cd python && python run_all.py

Writes results/summary.md, results/robustness_results.json and results/placebo_corrected.png.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from build_panel import build
from synth import placebo_test, PRE

OUT = Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)
df = build()

# Donor pool described in the 2024 paper: states not on Pew's (2017) list of threshold changes 2000-2016
ORIG13 = [12, 16, 19, 23, 25, 26, 34, 36, 37, 42, 51, 54, 55]
# Law changes among the 13 donors, 2000-2019 (sources in VERIFICATION.md). BDS year t counts exits between
# March 12 of t-1 and March 12 of t, so the 2015-2019 window covers March 2014 to March 2019.
#   Inside the window (BDS year 2019 only): Massachusetts (25) Apr 2018, Virginia (51) Jul 2018
#   After the window (BDS year 2020):       Iowa (19) Jul 2019, Florida (12) Oct 2019
#   Early pre-period, missed by Pew:        Wisconsin (55) raised Sep 2001; Maine (23) lowered Sep 2001
NO_WINDOW = [s for s in ORIG13 if s not in (25, 51)]                       # 11 states
NO_2000_2019_MAR = [s for s in NO_WINDOW if s not in (23, 55)]             # 9 states
NO_CALENDAR = [s for s in NO_2000_2019_MAR if s not in (12, 19)]           # 7 states: ID MI NJ NY NC PA WV
ORIG_PRED = ("gdppc", "pct_age15_29", "pce", "pop_change", "unemp")      # as coded in 2024
FIXED_PRED = ("gdppc", "pct_age15_29", "pce_pc", "pop_growth", "unemp")  # as described in the paper
POST = list(range(2015, 2020))

lines = ["# Results\n"]

# 1. Reproduce the paper using its reported weights
paper_w = {12: 0.568, 26: 0.186, 25: 0.173, 51: 0.072}
pre = df[df["year"].isin(PRE)].groupby("statenum")
bal = pd.DataFrame({
    "GDP per capita ($ thousands)": pre["gdppc"].mean(),
    "Share aged 15-29 (%)": pre["pct_age15_29"].mean() * 100,
    "PCE per capita ($ thousands)": pre["pce_pc"].mean(),
    "Population growth (%/yr)": pre["pop_growth"].mean() * 100,
    "Unemployment rate (%)": pre["unemp"].mean(),
    "PCE total ($ billions), as coded in 2024": pre["pce"].mean() / 1000,
    "Population change (thousands/yr), as coded in 2024": pre["pop_change"].mean(),
})
synth_bal = sum(bal.loc[k] * v for k, v in paper_w.items())
lines.append("## 1. Reproduction with the paper's weights (FL 56.8%, MI 18.6%, MA 17.3%, VA 7.2%)\n")
lines.append("### Balance, 2000-2013 averages\n")
lines.append("| Predictor | California | Synthetic |")
lines.append("|---|---|---|")
for col in bal.columns:
    lines.append(f"| {col} | {bal.loc[6, col]:,.2f} | {synth_bal[col]:,.2f} |")
p = df.pivot(index="year", columns="statenum", values="estabs_exit_rate")
gap_paper = p[6] - sum(p[k] * v for k, v in paper_w.items())
lines.append("\n### Gap, California minus synthetic (pp)\n")
lines.append("| Year | " + " | ".join(str(y) for y in range(2014, 2020)) + " |")
lines.append("|---" * 7 + "|")
lines.append("| Gap | " + " | ".join(f"{gap_paper[y]:+.2f}" for y in range(2014, 2020)) + " |")
lines.append(f"\nMean gap 2015-2019: {gap_paper.loc[2015:2019].mean():+.2f} pp. "
             f"Pre-period RMSPE: {np.sqrt((gap_paper.loc[PRE] ** 2).mean()):.3f}.\n")

# 2. Re-analysis with permutation inference (best of 6 optimizer starts per unit)
specs = {
    "A. Original predictors, 13-state pool, 2015-2019": (ORIG13, ORIG_PRED, POST),
    "B. Corrected predictors, 13-state pool, 2015-2019": (ORIG13, FIXED_PRED, POST),
    "C. Corrected predictors, 13-state pool, 2015-2018": (ORIG13, FIXED_PRED, list(range(2015, 2019))),
    "D. Corrected predictors, 11 states with no law change in the window, 2015-2019": (NO_WINDOW, FIXED_PRED, POST),
    "E. Corrected predictors, 9 states with no change 2000 to March 2019, 2015-2019": (NO_2000_2019_MAR, FIXED_PRED, POST),
    "F. Corrected predictors, 7 states with no change in any calendar year 2000-2019, 2015-2019": (NO_CALENDAR, FIXED_PRED, POST),
}
lines.append("## 2. Re-analysis (best of 6 optimizer starts for every unit)\n")
lines.append("| Specification | CA donor weights | Pre-period RMSPE | Mean post gap (pp) | Rank, RMSPE ratio | p | Rank, mean gap | p (one-sided) |")
lines.append("|---|---|---|---|---|---|---|---|")
store = {}
for name, (pool, pred, post) in specs.items():
    res, p_ratio, p_mean = placebo_test(df, pool, pred, post)
    ca, n = res[6], len(pool) + 1
    wtxt = ", ".join(f"{k}: {v:.2f}" for k, v in sorted(ca["weights"].items(), key=lambda kv: -kv[1]))
    lines.append(f"| {name} | {wtxt} | {ca['pre_rmspe']:.3f} | {ca['post_mean']:+.2f} | "
                 f"{round(p_ratio * n)} of {n} | {p_ratio:.2f} | {round(p_mean * n)} of {n} | {p_mean:.2f} |")
    store[name] = {"p_ratio": p_ratio, "p_mean": p_mean, "n_units": n,
                   "units": {int(u): {"weights": r["weights"], "config": r["config"],
                                      "pre_rmspe": r["pre_rmspe"], "post_mean": r["post_mean"],
                                      "gap": {int(y): float(g) for y, g in r["gap"].items()}}
                             for u, r in res.items()}}
    print(name, f"p_ratio={p_ratio:.2f} p_mean={p_mean:.2f}", flush=True)

lines.append("\nState codes are FIPS (6 = California). A p-value is California's rank divided by the number "
             "of units; the smallest possible value is 1/n.")
(OUT / "summary.md").write_text("\n".join(lines) + "\n")
json.dump(store, open(OUT / "robustness_results.json", "w"), indent=1)

# 3. Figure for specification B
b = store["B. Corrected predictors, 13-state pool, 2015-2019"]["units"]
ca_pre = b[6]["pre_rmspe"]
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
for u, r in b.items():
    if u == 6 or r["pre_rmspe"] > 2 * ca_pre:
        continue
    s = pd.Series(r["gap"]).sort_index()
    ax.plot(s.index, s.values, color="#c9c7c0", lw=1)
s = pd.Series(b[6]["gap"]).sort_index()
ax.plot(s.index, s.values, color="#1f5f8b", lw=2.2, label="California")
ax.axvline(2014, ls="--", color="#888", lw=1)
ax.axhline(0, color="#888", lw=0.8)
ax.set_xticks(range(2000, 2020, 2))
ax.set_title("California's gap is inside the range of placebo states", loc="left", fontsize=12, fontweight="bold")
ax.set_ylabel("Retail exit rate gap vs. synthetic (pp)")
ax.legend(frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Spec B. Grey: placebo states with pre-period fit at most 2x California's.", fontsize=7, color="#555")
plt.tight_layout(rect=(0, 0.03, 1, 1))
plt.savefig(OUT / "placebo_corrected.png")
