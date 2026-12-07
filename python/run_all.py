"""Reproduce the 2024 paper, then run the corrected specifications.

    python python/run_all.py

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

# Donor pool described in the paper: states that did not raise felony theft thresholds 2000-2016 (Pew, 2017)
ORIG13 = [12, 16, 19, 23, 25, 26, 34, 36, 37, 42, 51, 54, 55]
# Florida (2019), Massachusetts (2018) and Virginia (2018) raised their thresholds after the Pew report
CLEAN10 = [s for s in ORIG13 if s not in (12, 25, 51)]
ORIG_PRED = ("gdppc", "pct_age15_29", "pce", "pop_change", "unemp")   # as coded in 2024
FIXED_PRED = ("gdppc", "pct_age15_29", "pce_pc", "pop_growth", "unemp")  # as described in the paper

lines = ["# Results\n"]

# 1. Reproduce the paper using its reported weights
paper_w = {12: 0.568, 26: 0.186, 25: 0.173, 51: 0.072}
p = df.pivot(index="year", columns="statenum", values="estabs_exit_rate")
synth_paper = sum(p[k] * v for k, v in paper_w.items())
gap_paper = p[6] - synth_paper
lines.append("## 1. Paper weights (FL 56.8%, MI 18.6%, MA 17.3%, VA 7.2%)\n")
lines.append("| Year | " + " | ".join(str(y) for y in range(2014, 2020)) + " |")
lines.append("|---" * 7 + "|")
lines.append("| CA minus synthetic (pp) | " + " | ".join(f"{gap_paper[y]:+.2f}" for y in range(2014, 2020)) + " |")
lines.append(f"\nMean gap 2015-2019: {gap_paper.loc[2015:2019].mean():+.2f} pp "
             f"(paper text reported a consistent 0.5-0.75 pp). "
             f"Pre-period RMSPE: {np.sqrt((gap_paper.loc[PRE] ** 2).mean()):.3f}.\n")

# 2. Corrected specifications with permutation inference
specs = {
    "A. Original predictors, 13-state pool, 2015-2019": (ORIG13, ORIG_PRED, list(range(2015, 2020))),
    "B. Corrected predictors, 13-state pool, 2015-2019": (ORIG13, FIXED_PRED, list(range(2015, 2020))),
    "C. Corrected predictors, 13-state pool, 2015-2017": (ORIG13, FIXED_PRED, list(range(2015, 2018))),
    "D. Corrected predictors, 10 never-changed states, 2015-2019": (CLEAN10, FIXED_PRED, list(range(2015, 2020))),
}
lines.append("## 2. Corrected specifications\n")
lines.append("| Specification | CA donor weights | Pre-period RMSPE | Mean post gap (pp) | p (RMSPE ratio) | p (mean gap, one-sided) |")
lines.append("|---|---|---|---|---|---|")
store = {}
for name, (pool, pred, post) in specs.items():
    res, p_ratio, p_mean = placebo_test(df, pool, pred, post)
    ca = res[6]
    wtxt = ", ".join(f"{k}: {v:.2f}" for k, v in ca["weights"].items())
    lines.append(f"| {name} | {wtxt} | {ca['pre_rmspe']:.3f} | {ca['post_mean']:+.2f} | {p_ratio:.2f} | {p_mean:.2f} |")
    store[name] = {"p_ratio": p_ratio, "p_mean": p_mean,
                   "units": {int(u): {"weights": r["weights"], "pre_rmspe": r["pre_rmspe"],
                                      "post_mean": r["post_mean"],
                                      "gap": {int(y): float(g) for y, g in r["gap"].items()}}
                             for u, r in res.items()}}
    print(name, f"p_ratio={p_ratio:.2f}", flush=True)

lines.append("\nState codes are FIPS (6 = California). p-values are ranks among the treated unit and all placebos.")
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
