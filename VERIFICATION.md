# Verification log

Every factual claim in this README was checked on December 9, 2026 against the 2024 paper, the original do file, the data or a primary source.

## Data

| Check | Result |
|---|---|
| `data/bds_retail_44-45_by_state_year.csv` against the Census BDS 2021 release ([file](https://www2.census.gov/programs-surveys/bds/tables/time-series/2021/bds2021_st_sec.csv)) | 10 of 10 sampled state-years match exactly |
| Exit rate = 100 × exits ÷ average of current and prior-year establishments ([Census FAQ](https://www.census.gov/programs-surveys/bds/about/faq.html)) | Holds for all 1,020 state-years, 2000–2019 (max difference 0.0005) |
| BDS 2022 release | Revises the same figures slightly, e.g. California 2018: 8.674% here, 8.842% in 2022 |
| BDS years run March to March ([methodology](https://www.census.gov/programs-surveys/bds/documentation/methodology.html)) | Confirmed |
| Population and consumption (California 2010, 2015) | Equal to FRED [CAPOP](https://fred.stlouisfed.org/data/CAPOP) and [CAPCE](https://fred.stlouisfed.org/data/CAPCE) |
| GDP and unemployment | Close to current BEA and BLS figures but not exact (older releases); exact source release not identified |

## Donor-state theft laws, 2000–2019

| State | Change | Source |
|---|---|---|
| Massachusetts | $250 → $1,200, April 13, 2018 | [MA Trial Court memo](https://www.mass.gov/doc/2018-criminal-justice-reform-laws/download) |
| Virginia | $200 → $500, July 1, 2018 | [VA DCJS](https://www.dcjs.virginia.gov/sites/dcjs.virginia.gov/files/publications/research/retail-larceny-incidents-and-arrests-july-2017-june-2021.pdf) |
| Iowa | Felony line $1,000 → $1,500, July 1, 2019 | [SF 589 (2019 Iowa Acts ch. 140)](https://www.legis.iowa.gov/docs/publications/iactc/88.1/CH0140.pdf) |
| Florida | $300 → $750, October 1, 2019 | [OPPAGA Report 24-05](https://oppaga.fl.gov/Documents/Reports/24-05.pdf) |
| Wisconsin | $1,000 → $2,500, September 1, 2001 | [Wis JI-Criminal 1455](https://wilawlibrary.gov/jury/files/criminal/1455.pdf) |
| Maine | Class C theft line $2,000 → $1,000, September 21, 2001 | [PL 2001, c. 389](https://legislature.maine.gov/ros/LOM/LOM120th/8Pub351-400/Pub351-400-76.htm) |
| Michigan | No change found; $1,000 line set by 1998 PA 311, effective Jan 1, 1999. The 2008 PA 431 amendment was not read directly; a secondary source says the value tiers were unchanged. | [MCL 750.356](https://www.legislature.mi.gov/Laws/MCL?objectName=mcl-750-356) |
| Idaho, New Jersey, New York, North Carolina, Pennsylvania, West Virginia | No change found 2000–2019 | [Pew 2017](https://www.pew.org/-/media/assets/2017/04/pspp_the_effects_of_changing_felony_theft_thresholds.pdf) (2000–2016); [OPPAGA 24-05](https://oppaga.fl.gov/Documents/Reports/24-05.pdf) (most recent update year: ID 1998, NJ 1978, NC 1991, PA 1972, WV 1994, NY 2024); [Prison Policy Initiative 2020](https://www.prisonpolicy.org/blog/2020/06/10/felony-thresholds) (NY last changed before 2000) |
| Texas (in the 2024 code, not the paper) | $1,500 → $2,500, September 1, 2015 | [HB 1396](https://capitol.texas.gov/tlodocs/84R/billtext/html/hb01396f.Htm) |

## Paper and original code

| Check | Result |
|---|---|
| Balance table (paper Table 2) | Reproduced exactly: 48.70 vs 42.06; 22.12% vs 19.66%; 32.00 vs 32.37; 0.9% vs 1.0%; 7.76% vs 6.12% |
| Gap path (paper Figure 1) | Does not match with the Table 1 weights. Reproduced by R Synth on the do-file specification (FL 0.478, MI 0.401, NC 0.100, ID 0.017), within 0.023 pp per year of the published line; see `R/replicate_2024_figure1.R` |
| Paper-weight gaps 2015–2019 | −0.32, +0.47, +0.25, −0.11, +0.49 (mean +0.16), from two separate builds |
| Do file donor list | 14 states including Texas (FIPS 48) |
| Do file predictors | Total `pce` and `pop_change` (levels) |
| Do file optimization | California fit with `nested` (line 62); placebo loop without it (line 71). Stata's default V is regression-based ([synth help](http://fmwww.bc.edu/repec/bocode/s/synth.html)). |

## Results

| Check | Result |
|---|---|
| Single-start fits | Can stop at local optima: the default run gave spec B a pre-period RMSPE of 0.263 and a gap of +0.31; the best of six starts gives 0.220 and +0.18 |
| Independent implementation (`verify_independent.py`: raw CSVs, SciPy NNLS, 200 random starts) | Same conclusion in every specification. P-values match exactly in A and B; elsewhere ranks differ by at most two places, because the independent search sometimes finds a slightly better fit (spec D: 0.229 vs 0.236). |
| Best possible pre-period fit (donor weights fit directly to 2000–2013 exit rates) | 13 states: FL 0.57, MI 0.19, MA 0.16, VA 0.06, NC 0.01, RMSPE 0.212, nearly the paper's Stata weights (RMSPE 0.213). 11 states: FL 0.54, MI 0.29, NC 0.15, ME 0.02, RMSPE 0.229. |
| Timing of law changes relative to the data | BDS year t counts exits from March 12 of t−1 to March 12 of t. Massachusetts (Apr 2018) and Virginia (Jul 2018) fall in BDS year 2019; Iowa (Jul 2019) and Florida (Oct 2019) fall in BDS year 2020, after the study window. |
