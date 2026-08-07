# Research supervision request — one page

**Abdoulie Balisa** · BSc Statistics, Level 300 · KNUST
Repository: <https://github.com/Balisa50/gambia-population-projection>

---

## The question

Standard mortality models applied to The Gambia produce prediction intervals
that look implausibly narrow. Classical Lee-Carter, a Bayesian Poisson
Lee-Carter, and the Li-Lee coherent extension all place life expectancy in 2074
inside a band three to five years wide. The UN's own hierarchical Bayesian
method puts it inside a band about twenty years wide.

All four methods agree on the central estimate to within about two years. They
disagree by a factor of four to six on how confident anyone should be.

For a country with no death registration, which figure a planner should trust is
not an academic question. So: **where does that discrepancy come from?**

## What I have built

A complete, reproducible pipeline, all on public data:

- period life tables from first principles, reproducing the UN's published 2023
  life expectancy (65.86) to within 0.001;
- three mortality models — Lee-Carter by SVD, Bayesian Poisson Lee-Carter in
  PyMC (converged, max $\hat{R}$ = 1.010), and Li-Lee coherent against a West
  African reference group;
- a single-age two-sex cohort-component projection engine, validated by
  reproducing the UN's published projection from the UN's own inputs to within
  0.9% out to 2074;
- an out-of-sample backtest (fit to 1950-2010, predict 2011-2023): mean absolute
  error 0.65 years, with the truth inside the 95% interval in all 13 held-out
  years.

## What I have found so far

**1. Re-basing on the 2024 census matters a great deal.** The UN puts The Gambia
at 2.73M in 2023; the census counted 2.42M, about 13% lower. Re-based, the 2074
projection falls from the UN's 5.35M to 4.66M (95% interval 4.35-4.98M). Plans
calibrated to the circulating figures are working from a base that is too high.

**2. I tested the obvious explanation for the narrow intervals, and it is
wrong.** The Gambia's mortality series is a reconstruction, not a record, so the
natural hypothesis is that reconstruction uncertainty is never propagated. I
tested it by fitting the identical model to three successive WPP revisions —
independent re-estimates of the same history — and decomposing the variance.
Between-reconstruction SD is 0.30-0.58 years against a within-model SD of
1.54-1.62. Propagating it widens the interval by at most 6%. It cannot explain a
gap of 400-600%.

**3. I tested the next explanation, and it is also wrong.** Lee-Carter treats
the drift as constant. Estimated on rolling equal-length windows it moves from
-1.06 to -1.61 per year, which looks like instability — but that variation
(SD 0.185) is no larger than the standard error within a single window (0.214).
Ratio 0.9. Consistent with a constant plus noise.

**4. A tension worth naming.** The three revisions agree closely with each other
while all sitting 13% above the census. Mutual consistency between
reconstructions is not evidence that they are accurate.

**5. The third explanation is real but small.** A random walk has no asymptote,
while the UN's method carries uncertainty about a long-run ceiling. That
predicts the gap should *grow* with horizon. It does — but only 1.27-fold over
fifty years, while the gap is already 4.1-fold at one year out, where no ceiling
can matter yet. Horizon explains about 14% of the discrepancy.

**6. What actually explains it.** A horizon-independent multiplicative gap is
the signature of a scale parameter, not a mechanism. In Lee-Carter the whole
interval is scaled by sigma, the innovation SD, estimated from the residuals of
the fitted series. A reconstruction is built by interpolating sparse
observations through model life tables, which removes exactly the shocks sigma
is meant to measure. Fitting the same model to 30 countries: those with
long-standing civil registration have median sigma 2.95, those without 1.02
(Mann-Whitney p < 0.0001). The Gambia sits at 1.02.

This vindicates the intuition I started with while showing why my own first test
of it failed. Comparing reconstructions to each other detects only where they
differ — and smoothing is something they all do. A bias shared by every member
of a comparison set is invisible from inside it.

## Where I need supervision

1. **Is the sigma result solid enough to carry a paper?** The raw ratio is
   2.90x, but the normalisation-invariant version (sigma / |drift|) is 1.57x,
   and the groups differ in income and age structure as well as data regime. I
   think this needs a matched design and I would like help specifying one.
2. **Framing and venue.** I am targeting *Demographic Research* (open access, no
   publication fee). Is that realistic for this?
3. **Co-authorship and institutional standing.** A single-authored undergraduate
   submission is at a considerable disadvantage in review.
4. **Validation data I cannot reach alone.** The Farafenni and Basse
   surveillance sites would give directly observed Gambian mortality — the ideal
   external check on sigma, and far better than borrowing from Sweden.

## What I am asking for

Supervision of this work toward a journal submission. A draft manuscript is in
the repository at `paper/gambia-mortality-uncertainty.tex`. Every number above is
reproduced by a script in `src/`, from data fetched by pinned commit, so anything
here can be checked directly.

I should be straightforward about how this went. My first two hypotheses were
both wrong, and my third explains only a seventh of the effect. The answer came
from following the shape of the residual discrepancy rather than from the idea I
started with. I think the paper is stronger for containing that sequence than it
would be if it reported only the final result — but that judgement is exactly
the kind of thing I would like an experienced reader to challenge.
