"""Synthetic control fit (Abadie, Diamond & Hainmueller 2010) via pysyncon.

The outer optimization over predictor weights (V) is non-convex, so a single optimizer run
can stop at a local optimum. `fit` therefore runs several optimizer/start combinations and
keeps the one with the lowest pre-period error, the same idea as Stata synth's `allopt`.
"""
import warnings
import numpy as np
import pandas as pd
from pysyncon import Dataprep, Synth

warnings.filterwarnings("ignore")

PRE = list(range(2000, 2014))       # Prop 47 passed Nov 2014
YEARS = list(range(2000, 2020))
CONFIGS = [(m, i) for m in ("Nelder-Mead", "Powell", "COBYLA") for i in ("equal", "ols")]


def _dataprep(df, treated, donors, predictors, outcome, special_years):
    d = df[df["statenum"].isin(list(donors) + [treated])].copy()
    d["statenum"] = d["statenum"].astype(str)
    return Dataprep(
        foo=d,
        predictors=list(predictors),
        predictors_op="mean",
        time_predictors_prior=PRE,
        special_predictors=[(outcome, [y], "mean") for y in special_years],
        dependent=outcome,
        unit_variable="statenum",
        time_variable="year",
        treatment_identifier=str(treated),
        controls_identifier=[str(x) for x in donors],
        time_optimize_ssr=PRE,
    )


def fit(df, treated, donors, predictors, outcome="estabs_exit_rate", special_years=(2013, 2006, 2000)):
    """Best-of-N fit. Returns (weights Series, gap Series indexed by year, config used)."""
    dp = _dataprep(df, treated, donors, predictors, outcome, special_years)
    Z0, Z1 = dp.make_outcome_mats(time_period=YEARS)
    best = None
    for method, init in CONFIGS:
        try:
            s = Synth()
            s.fit(dataprep=dp, optim_method=method, optim_initial=init)
        except Exception:
            continue          # e.g. 'ols' start fails on collinear predictors
        gap = Z1 - Z0 @ s.W
        pre_mspe = float((gap.loc[PRE] ** 2).mean())
        if best is None or pre_mspe < best[0]:
            best = (pre_mspe, s.weights(round=3), gap, f"{method}/{init}")
    return best[1], best[2], best[3]


def placebo_test(df, pool, predictors, post_years, treated=6):
    """In-space placebo: refit with each unit as 'treated'. Returns per-unit results and p-values."""
    units = [treated] + list(pool)
    res = {}
    for u in units:
        w, gap, cfg = fit(df, u, [x for x in units if x != u], predictors)
        pre, post = gap.loc[PRE], gap.loc[post_years]
        res[u] = {"weights": w[w > 0].to_dict(), "gap": gap, "config": cfg,
                  "pre_rmspe": float(np.sqrt((pre ** 2).mean())),
                  "post_rmspe": float(np.sqrt((post ** 2).mean())),
                  "post_mean": float(post.mean())}
    ratio = {u: r["post_rmspe"] / r["pre_rmspe"] for u, r in res.items()}
    mean = {u: r["post_mean"] for u, r in res.items()}
    n = len(units)
    p_ratio = (sorted(ratio, key=ratio.get, reverse=True).index(treated) + 1) / n
    p_mean = (sorted(mean, key=mean.get, reverse=True).index(treated) + 1) / n
    return res, p_ratio, p_mean
