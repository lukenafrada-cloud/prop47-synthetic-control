"""Synthetic control fit (Abadie, Diamond & Hainmueller 2010) via pysyncon."""
import warnings
import numpy as np
import pandas as pd
from pysyncon import Dataprep, Synth

warnings.filterwarnings("ignore")

PRE = list(range(2000, 2014))       # Prop 47 passed Nov 2014
YEARS = list(range(2000, 2020))


def fit(df, treated, donors, predictors, outcome="estabs_exit_rate", special_years=(2013, 2006, 2000)):
    """Return (weights Series, gap Series indexed by year)."""
    d = df[df["statenum"].isin(list(donors) + [treated])].copy()
    d["statenum"] = d["statenum"].astype(str)
    dp = Dataprep(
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
    s = Synth()
    s.fit(dataprep=dp, optim_method="Nelder-Mead", optim_initial="equal")
    Z0, Z1 = dp.make_outcome_mats(time_period=YEARS)
    return s.weights(round=3), Z1 - Z0 @ s.W


def placebo_test(df, pool, predictors, post_years, treated=6):
    """In-space placebo: refit with each unit as 'treated'. Returns per-unit results and p-values."""
    units = [treated] + list(pool)
    res = {}
    for u in units:
        w, gap = fit(df, u, [x for x in units if x != u], predictors)
        pre, post = gap.loc[PRE], gap.loc[post_years]
        res[u] = {"weights": w[w > 0].to_dict(), "gap": gap,
                  "pre_rmspe": float(np.sqrt((pre ** 2).mean())),
                  "post_rmspe": float(np.sqrt((post ** 2).mean())),
                  "post_mean": float(post.mean())}
    ratio = {u: r["post_rmspe"] / r["pre_rmspe"] for u, r in res.items()}
    mean = {u: r["post_mean"] for u, r in res.items()}
    n = len(units)
    p_ratio = (sorted(ratio, key=ratio.get, reverse=True).index(treated) + 1) / n
    p_mean = (sorted(mean, key=mean.get, reverse=True).index(treated) + 1) / n
    return res, p_ratio, p_mean
