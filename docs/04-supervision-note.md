# Request for research supervision

**Abdoulie Balisa**, BSc Statistics, Level 300, KNUST
Repository: `Balisa50/gambia-population-projection` (private; I will add you)

---

## The question

Standard mortality models applied to The Gambia produce prediction intervals
that look implausibly narrow. Classical Lee-Carter, a Bayesian Poisson
Lee-Carter and the Li-Lee coherent extension all place life expectancy in 2074
inside a band three to five years wide, while the UN hierarchical Bayesian
method used for World Population Prospects puts it inside a band about twenty
years wide. All four methods agree on the central estimate to within about two
years, so the disagreement is entirely about how much confidence the estimate
deserves.

For a country where death registration is incomplete, the difference between those two
answers has practical consequences for anyone planning schools, clinics or
pensions. My question is where the discrepancy comes from.

## What I have built

The pipeline is complete and runs end to end on public data.

- Period life tables constructed from first principles, reproducing the UN
  published life expectancy for 2023 (65.86 years) to within 0.001.
- Three mortality models: Lee-Carter by singular value decomposition, a Bayesian
  Poisson Lee-Carter in PyMC (converged, maximum $\hat{R}$ = 1.010), and the
  Li-Lee coherent model fitted against a West African reference group.
- A single-age, two-sex cohort-component projection engine, validated by
  reproducing the UN published projection from the UN's own inputs to within
  0.9% out to 2074.
- An out-of-sample backtest fitting to 1950-2010 and predicting 2011-2023. Mean
  absolute error in life expectancy is 0.65 years and the observed value falls
  inside the 95% interval in all thirteen held-out years.

## What I have found

**Re-basing on the 2024 census changes the projection substantially.** The UN
places The Gambia at 2.73 million in 2023 while the census counted 2.42 million,
about 13% lower. Re-based on the census, the 2074 projection falls from the UN's
5.35 million to 4.66 million, with a 95% interval of 4.35 to 4.98 million. Plans
calibrated to the figures currently in circulation are working from a base that
is above the census count.

**The obvious explanation for the narrow intervals is wrong.** The Gambian
mortality series is a reconstruction rather than a record, so the natural
hypothesis is that the reconstruction's own uncertainty is never propagated into
the forecast. I tested this by fitting the identical model to three successive
WPP revisions, which are independent re-estimates of the same history, and
decomposing the variance. Between-reconstruction standard deviation is 0.30 to
0.58 years against a within-model standard deviation of 1.54 to 1.62.
Propagating it widens the interval by at most 6%, which cannot account for a gap
of 400 to 600%.

**The second explanation is also wrong.** Lee-Carter treats the drift as
constant. Estimated on rolling equal-length windows it moves from -1.06 to -1.61
per year, which appears to be instability, but that variation has a standard
deviation of 0.185 against a within-window standard error of 0.214. The ratio is
0.9, which is what a constant drift plus sampling noise would produce.

**There is a tension worth naming.** The three revisions agree closely with one
another while all sitting 13% above the census. Agreement between reconstructions
is therefore not evidence that any of them is accurate.

**The third explanation is real but small.** A random walk has no asymptote,
whereas the UN method carries uncertainty about a long-run ceiling, which
predicts that the gap should widen with the forecast horizon. It does widen, but
only by a factor of 1.27 over fifty years, while the gap is already 4.1-fold one
year out, where no ceiling can yet be operating. Horizon accounts for roughly
14% of the discrepancy.

**What appears to explain the rest.** A gap that is largely independent of
horizon points to a scale parameter rather than a mechanism. In Lee-Carter the
whole interval is scaled by $\sigma$, the innovation standard deviation,
estimated from the residuals of the fitted series. A reconstruction is built by
interpolating sparse observations through model life tables, which suppresses
the short-term variation that $\sigma$ is meant to measure. Fitting the same
model to thirty countries, median $\sigma$ is 2.95 where civil registration is
long-standing and 1.02 where it is absent (Mann-Whitney, p < 0.0001). The Gambia
sits at 1.02.

This supports the intuition I began with, but it also shows why my own first
test of that intuition failed. Comparing reconstructions against each other can
only detect the ways in which they differ, and smoothing is something all of
them do, so a bias common to every member of the comparison set cannot be seen
from inside it.

## Where I need supervision

1. **Whether the $\sigma$ result is solid enough to carry a paper.** The raw
   ratio is 2.90, but the normalisation-invariant version, $\sigma / |drift|$,
   is 1.57, and the two groups of countries differ in income and age structure
   as well as in data regime. I currently report the effect as bounded between
   1.6 and 2.9. I think this needs a matched design and I would like help
   specifying one.
2. **Framing and choice of venue.** I am aiming at *Demographic Research*, which
   is open access and charges no publication fee. I would like to know whether
   that is realistic for work of this kind.
3. **Co-authorship and institutional standing.** A single-authored undergraduate
   submission is at a considerable disadvantage in review, and I would benefit
   from a reader who knows this literature better than I do.
4. **Validation data I cannot obtain alone.** The Farafenni and Basse
   surveillance sites hold directly observed Gambian mortality, which would let
   me estimate $\sigma$ for this population instead of borrowing it from
   countries such as Sweden. I have drafted an approach to MRCG but would rather
   send it with institutional backing than on my own.

## What I am asking for

Supervision of this work towards a journal submission. A draft manuscript is in
the repository at `paper/gambia-mortality-uncertainty.tex`. Every number above is
produced by a named script in `src/`, from data fetched at a pinned commit, so
anything here can be checked directly. The repository is private for now and I
will add you to it.

I should be straightforward about how the project went. My first two hypotheses
were wrong and my third explains about a seventh of the effect. The answer came
from following the shape of what was left over rather than from the idea I
started with. My own view is that the paper is stronger for reporting that
sequence than it would be if it presented only the final result, but that is
exactly the sort of judgement I would like an experienced reader to challenge.
