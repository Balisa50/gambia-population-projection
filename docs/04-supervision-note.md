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

## What I want to do next, and where I need supervision

The remaining explanation is structural. A random walk with drift has no
asymptote — it holds no view about how far mortality decline can ultimately go,
and its variance grows linearly in the horizon regardless. The UN's method
models the pace of decline as diminishing toward a ceiling and carries
uncertainty about where that ceiling is. At a fifty-year horizon that term
should dominate.

That is a testable claim: the two intervals should diverge systematically **as a
function of horizon**, rather than differing by a constant factor. That is the
next experiment.

Where I would benefit most from supervision:

1. **Is the structural argument the right one, or am I missing a candidate?**
   This is the question I most want a second opinion on.
2. **Framing and venue.** I am targeting *Demographic Research* (open access, no
   publication fee). Is that realistic, and is the null-result framing publishable
   as I have set it up?
3. **Co-authorship and institutional standing.** A single-authored undergraduate
   submission is at a considerable disadvantage in review.
4. **Validation data I cannot reach alone.** Comparison against the Farafenni and
   Basse surveillance life tables, and against IHME GBD, both require access and
   manual extraction.

## What I am asking for

Supervision of this work toward a journal submission. A draft manuscript is in
the repository at `paper/gambia-mortality-uncertainty.tex`. Every number above is
reproduced by a script in `src/`, from data fetched by pinned commit, so anything
here can be checked directly.

I should be straightforward about the state of it: the two experiments I have
run are both null results. I think that is the honest and more interesting
version of the paper — two plausible explanations eliminated narrows the field
for the one that remains — but that judgement is exactly the kind of thing I
would like an experienced reader to challenge.
