# The Gambia 2074: a population projection built on the new census

An independent projection of The Gambia's population to 2074. It is built on
the 2024 census, uses the Lee-Carter family of mortality models, and reports
uncertainty ranges alongside every estimate. Everything runs from public data,
so the results can be checked and reproduced.

> An independent research project. BSc Statistics, KNUST. Abdoulie Balisa.
> Read the plain-language write-up: https://balisa50.github.io/research/gambia-2074

---

## What this is

Death registration in The Gambia is still incomplete, so there is no long
national series of recorded deaths by age, and the country is not included in
the [Human Mortality Database](https://www.mortality.org/), the usual starting
point for mortality forecasting. The main published projections come from the
UN, and those were finalised before the country's first digital census in 2024.
This project builds an independent projection from the census and compares it
with the UN's figures.

The central difficulty is the data. A mortality model fitted to a reconstructed
series inherits the assumptions of that reconstruction. So the question became:
how can a credible projection, with realistic uncertainty, be built when the data
is limited, and how much does the answer depend on the method chosen?

## What I found

1. **The UN estimate is about 13% above the census count.** The UN puts The
   Gambia at 2.73M in 2023; the 2024 census counted about 2.42M. The UN figures
   were finalised before the census and include an upward adjustment for
   under-counting. Re-basing on the census
   brings the central 2074 projection from 5.35M to **4.66M**. The 95% range is
   3.10 to 7.38M, so the UN figure is inside it. Most of that width comes from
   not knowing future birth rates.
2. **Mortality has improved substantially, and the backtest suggests the model tracks it.** Life expectancy
   rose from 31 years in 1950 to 66 in 2023. Trained only on data up to 2010, the
   model predicted 2011 to 2023 with about 0.65 years of error.
3. **All three methods give narrower ranges than the UN.** Which width is right
   is still open (see point 5), so the narrower ranges here should not be read
   as greater precision.
4. **The country is entering its demographic dividend.** The total dependency
   ratio falls from 77 to about 50, even as old-age dependency roughly triples
   (5.4 to 17.8 per 100 working-age adults).
5. **Why the ranges are narrow.** It is not that different reconstructions
   disagree (they agree closely, on both trend and level). A change of pace is part of it:
   death rates fell 1.6 times as fast in 1990 to 2019 as in 1950 to 1979, and allowing for that
   widens my 50-year range by about 43%. The UN's is still about three times as wide. The next suspect was
   **sigma, the innovation volatility that scales the whole interval.** Across 30 countries, those
   with complete death registration have median sigma 2.95; those with
   incomplete registration, 1.02. The Gambia is at 1.02. The two groups also
   differ in income and age structure, so this is an association, not a proof. A direct test then
   showed that this difference mostly does not reach the intervals: the UN-to-
   Lee-Carter gap is twice as large without registration, but 79% of that comes
   from the UN's intervals being wider there. In a 29-year backtest, Lee-Carter
   95% ranges covered 73% of years in countries with registration, and 84% when the forecast
   started from observed rates. Every miss there was people living longer than the range allowed.
6. **Agreement between reconstructions is not evidence that they are right.**
   The revisions agree closely with each other, but a property they share, smoothness, cannot be seen by comparing
   them only with each other. That is why the first experiment found no effect.

## The data

- UN WPP 2024 single-age series, plus the UN's official projection to compare against.
- The 2024 census (about 2.42M, the first fully digital one) for the base population.
- DHS surveys (2013 and 2019-20) for child and adult mortality.
- The Farafenni (running since 1981) and Basse (since 2007) surveillance sites,
  rare long-run mortality data, kept for validation.

## How it works

```
Data (census, DHS, surveillance, UN WPP)
   -> age-specific death rates m(x,t)
   -> mortality model, three ways:
        classical Lee-Carter (SVD baseline)
        Bayesian Lee-Carter (PyMC, with uncertainty)
        Li-Lee coherent (forecast alongside West-African neighbours)
   -> probabilistic life tables and life expectancy
   -> cohort-component (Leslie) projection, re-based on the 2024 census
   -> population by age and sex to 2074, with credible ranges
   -> dependency ratios, working-age and school-age populations
Checked against: a held-out backtest, and the UN's own projection (matched to 1%).
```

## Reproduce it

```bash
python src/fetch_wpp.py              # UN data for The Gambia
python src/fetch_refgroup.py         # West-African reference group
python src/eda.py                    # mortality surface
python src/leecarter.py              # classical model + backtest
python src/bayes_leecarter.py        # Bayesian model (PyMC)
python src/coherent.py               # Li-Lee coherent model
python src/projection.py             # engine, validated against the UN
python src/independent_projection.py # the headline: census-based projection
python src/interval_check.py         # is the population range sensible? (against the UN's)
python src/validation.py             # validation summary

python src/fetch_revisions.py            # earlier WPP revisions (2022, 2019)
python src/reconstruction_uncertainty.py # does the reconstruction explain it? (no)
python src/drift_stability.py            # drift in rolling windows
python src/horizon_divergence.py         # does long-run pace uncertainty? (14% of it)
python src/volatility_comparison.py      # sigma, across 30 countries
python src/width_test.py                 # does sigma explain the gap? (mostly not)
python src/pace_and_start.py             # did the pace change? (yes, part of the gap)
```

Figures land in `figures/`, processed tables in `data/processed/`.

## Repository

```
docs/    research protocol, data sources, literature, validation notes
src/     Python modules: data, life tables, the three models, the projection
data/    raw downloads (Gambia extracts committed), processed tables
figures/ generated charts
reports/ the full technical report and a plain-language policy brief
```

## Running it

System Python 3.12 or 3.13 with numpy, pandas, scipy, matplotlib, plus
`pip install pymc arviz` for the Bayesian model. PyMC samples fine without a C
compiler (just slower). The data fetch is pinned to a specific commit of the UN
team's data package, so re-running gives the exact same inputs.

## What is still open

I have not yet compared the model against the published life tables from the
Farafenni and Basse sites, or against the Global Burden of Disease estimates.
Both need data extracted by hand, so they are listed here as next steps. See [`docs/03-validation.md`](docs/03-validation.md).

## Licence and data

Code is MIT. Each data source keeps its own licence (see
[`docs/01-data-sources.md`](docs/01-data-sources.md)). No restricted microdata is
in this repository.
