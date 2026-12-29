# Interval widths in registered and unregistered countries: analysis plan

Written 2026-12-16, after downloading the files and before computing any width
for a country other than The Gambia. Already known at this point: the Gambian
widths in Table 4 of the paper, and sigma for all thirty countries. This is a
plan in a local file, not a registered protocol.

## Question

The paper suggests that Lee-Carter intervals for The Gambia are narrower than the
UN's because sigma is too small when estimated from a reconstructed series. If
so, the gap should be clearly smaller where deaths are registered.

## Data and model

- The same thirty countries and groups as `src/volatility_comparison.py`.
- WPP 2024, both sexes, pinned commit: `mxB`, `e0Bproj`, `e0Bproj95l`, `e0Bproj95u`.
- Classical Lee-Carter as in `src/leecarter.py`, fitted to 1950-2019, 4,000 paths.
- Widths are matched by horizon length: h years after 2019 for Lee-Carter and
  h years after 2023 for the UN.

## Primary measure

For each country, the ratio of UN width to Lee-Carter width, averaged
geometrically over h = 1, 10, 25 and 50. The contrast is the median ratio without
registration divided by the median ratio with registration, with a 95% bootstrap
interval (10,000 resamples of countries within group), and a one-sided
Mann-Whitney test.

## How it will be read

1. Gap smaller with registration: the contrast interval lies above 1.
2. The explanation also needs Lee-Carter widths to be narrower without
   registration. The UN model gives wider intervals at low life expectancy, so
   condition 1 could hold for that reason alone. The log contrast is therefore
   split exactly, using group means of logs, into a UN-width part and a
   Lee-Carter-width part.
3. Supported: 1 holds and the Lee-Carter part is the larger. Partly supported: 1
   holds and the Lee-Carter part is positive but smaller. Not supported:
   otherwise.

## Secondary

- The ratio at each horizon separately.
- The fit extended to 2023.
- Spearman correlation between sigma and the ratio, within each group.
- Backtest: fit to 1950-1990, predict 1991-2019, share of years inside the 95%
  interval. In the unregistered group the target is itself a reconstruction, so
  coverage there does not show calibration against real mortality.

The groups differ in income, age structure and life expectancy. No outcome here
can separate registration from those.
