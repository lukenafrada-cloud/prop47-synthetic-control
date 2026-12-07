"""Build the state-year analysis panel (2000-2019), following the original Stata do file.

Inputs (in ../data):
  bds_retail_44-45_by_state_year.csv  Census Business Dynamics Statistics, retail trade (NAICS 44-45)
  macro-variables-by-state-v4.csv     FRED / BEA / BLS / Census state macro variables

Units: gdp and pce in $ millions, pop in thousands, age15_29 in persons.
"""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"


def build() -> pd.DataFrame:
    bds = pd.read_csv(DATA / "bds_retail_44-45_by_state_year.csv", dtype=str)
    for c in bds.columns:
        if c not in ("sector", "st"):
            bds[c] = pd.to_numeric(bds[c], errors="coerce")
    bds["statenum"] = bds["st"].astype(int)
    bds["year"] = bds["year"].astype(int)

    macro = pd.read_csv(DATA / "macro-variables-by-state-v4.csv", encoding="latin1")
    df = bds.merge(macro, on=["statenum", "year"], how="inner").sort_values(["statenum", "year"])

    df["gdppc"] = df["gdp"] / df["pop"]                       # $ thousands per person
    df["pce_pc"] = df["pce"] / df["pop"]                      # $ thousands per person
    df["pop_change"] = df.groupby("statenum")["pop"].diff()   # level change, as in the original code
    df["pop_growth"] = df.groupby("statenum")["pop"].pct_change()
    df["pct_age15_29"] = (df["age15_29"] / 1000) / df["pop"]
    return df[df["year"].between(2000, 2019)].reset_index(drop=True)


if __name__ == "__main__":
    d = build()
    print(d.shape, d["statenum"].nunique(), "states")
