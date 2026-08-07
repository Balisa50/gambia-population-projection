r"""
How much forecast uncertainty is hidden by treating a reconstruction as data?

The claim under test
--------------------
Standard mortality forecasts for countries without death registration report
prediction intervals that are conditional on one reconstructed input series
being correct. The reconstruction's own uncertainty is never propagated. If that
matters, then fitting an *identical* model to *different reconstructions of the
same history* should produce disagreement comparable to, or larger than, any
single model's stated interval.

Design
------
Each WPP revision independently re-estimates the same past. We fit the same
Lee-Carter model to each and decompose the variance of forecast e0 by the law of
total variance:

    Var(e0) = E_r[ Var(e0 | r) ]   +   Var_r[ E(e0 | r) ]
              \_________________/       \_________________/
               within-reconstruction     between-reconstruction
               (what is reported today)  (what is discarded today)

Arm A (primary)   wpp2024 vs wpp2022, both sexes, single age x single year.
                  Identical native grid, so no harmonisation is applied and the
                  spread is attributable purely to the reconstruction.

Arm B (secondary) wpp2024 vs wpp2022 vs wpp2019, males, abridged age x 5-year
                  period. Adds a third, more distant revision at the cost of
                  aggregating the two modern revisions onto the 2019 grid
                  (exposure-weighted, so the aggregation is exact in the
                  deaths/exposure sense).

Important caveat, stated in the output and to be stated in the paper: successive
WPP revisions are NOT independent. They share source data, methodology, and
analysts. The between-revision variance measured here is therefore a *lower
bound* on true reconstruction uncertainty, not an estimate of it. With only two
or three revisions it also carries very few degrees of freedom. Both facts cut
in the same direction: the real hidden uncertainty is larger than what we
measure.

Run:  python src/reconstruction_uncertainty.py
Out:  data/processed/reconstruction_uncertainty.csv
      figures/reconstruction_uncertainty.png
"""

from __future__ import annotations

import re
import os
from pathlib import Path

import numpy as np
import pandas as pd

import figstyle  # noqa: F401  (dark, transparent figure style on import)
from leecarter import e0_from_mx, fit_lee_carter, forecast_kt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FIG = Path(os.environ.get("FIGDIR", ROOT / "figures"))
PROC = ROOT / "data" / "processed"

N_SIMS = 4000
SEED = 42

# Last year that is an ESTIMATE (not a projection) in every revision compared.
# wpp2019 estimates end 2020, wpp2022 end 2021, wpp2024 end 2023. We fit on a
# common window so that no revision is given a longer or fresher series than
# another - otherwise we would be measuring data vintage, not reconstruction.
FIT_LAST = 2015

# Abridged grid used by wpp2019: 0, 1, 5, 10, ..., 100.
ABRIDGED = np.array([0, 1] + list(range(5, 101, 5)), dtype=int)

# The Gambia's recorded population at ages 95+ is zero in the early estimate
# years, so an exposure-weighted rate there is 0/0. We therefore close the
# abridged life table at an open interval, as is standard for populations this
# small. 85+ is the conventional choice and retains essentially all of e0.
OPEN_AGE = 85

_YEAR_RE = re.compile(r"^\d{4}$")
_PERIOD_RE = re.compile(r"^(\d{4})-\d{4}$")


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def _load_wide(rev: str, stem: str) -> pd.DataFrame:
    """Load a Gambia extract as a wide matrix: index=age, columns=year (int).

    Period columns such as "1950-1955" are keyed by their START year, which is
    how a 5-year rate is conventionally dated.
    """
    path = RAW / rev / f"{stem}_GMB.tsv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} missing - run `python src/fetch_wpp.py` and "
            f"`python src/fetch_revisions.py` first."
        )
    df = pd.read_csv(path, sep="\t")

    cols: dict[str, int] = {}
    for c in df.columns:
        s = str(c)
        if _YEAR_RE.match(s):
            cols[c] = int(s)
        elif (m := _PERIOD_RE.match(s)):
            cols[c] = int(m.group(1))

    out = df[["age"] + list(cols)].copy()
    out["age"] = pd.to_numeric(out["age"], errors="coerce")
    out = out.dropna(subset=["age"]).set_index("age")
    out.index = out.index.astype(int)
    out.columns = [cols[c] for c in out.columns]
    return out.sort_index().apply(pd.to_numeric, errors="coerce")


def _abridge(mx: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    """Aggregate single-age annual m(x,t) onto the abridged x 5-year grid.

    Exact in the deaths/exposure sense: we form D = m * P, then take
    sum(D) / sum(P) within each (age group, 5-year period) cell.
    """
    years = [y for y in mx.columns if y in set(pop.columns)]
    mx, pop = mx[years], pop[years]

    grp = pd.cut(mx.index, bins=list(ABRIDGED) + [200], right=False,
                 labels=ABRIDGED).astype(int)

    deaths = mx.values * pop.values
    d = pd.DataFrame(deaths, index=grp, columns=years).groupby(level=0).sum()
    p = pd.DataFrame(pop.values, index=grp, columns=years).groupby(level=0).sum()

    # annual -> 5-year periods, keyed by start year
    period = {y: (y // 5) * 5 for y in years}
    d = d.T.groupby(period).sum().T
    p = p.T.groupby(period).sum().T
    return (d / p).sort_index(), p.sort_index()


def _open_rate_from_rates(ages: np.ndarray, m: np.ndarray) -> float:
    """Central death rate for an open interval, from the rates alone.

    Runs a synthetic cohort from the first age with the given rates. Since
    everyone in the cohort eventually dies, sum(d) = 1 and the open-interval
    central rate is 1 / T(x). Uses no data outside the revision itself.
    """
    n = np.append(np.diff(ages).astype(float), np.inf)
    l, T = 1.0, 0.0
    for i, mi in enumerate(m):
        if not np.isfinite(n[i]):
            T += l / mi
            break
        a = n[i] / 2.0
        q = min(max(n[i] * mi / (1.0 + (n[i] - a) * mi), 0.0), 1.0)
        d = l * q
        l -= d
        T += n[i] * l + a * d
    return 1.0 / T


def _close_open_age(mx: pd.DataFrame, pop: pd.DataFrame | None = None,
                    open_age: int = OPEN_AGE) -> pd.DataFrame:
    """Collapse ages >= ``open_age`` into one open interval.

    With exposure this is exact, sum(m*P)/sum(P). Without it (wpp2019 publishes
    rates but no matching population grid) we fall back to life-table weights.
    """
    tail = mx.index[mx.index >= open_age]
    if len(tail) <= 1:
        return mx

    if pop is not None:
        m_t, p_t = mx.loc[tail].values, pop.loc[tail].values
        # Ages with zero recorded exposure carry an undefined rate (0/0). They
        # contribute no deaths and no exposure, so mask them out rather than
        # letting the NaN propagate through the sum.
        ok = np.isfinite(m_t) & np.isfinite(p_t)
        d = np.where(ok, m_t * p_t, 0.0).sum(axis=0)
        rate = d / np.where(ok, p_t, 0.0).sum(axis=0)
    else:
        rate = np.array([_open_rate_from_rates(tail.to_numpy(float),
                                               mx.loc[tail, c].to_numpy(float))
                         for c in mx.columns])

    out = mx.loc[mx.index < open_age].copy()
    out.loc[open_age] = rate
    return out.sort_index()


# --------------------------------------------------------------------------- #
# Forecast draws
# --------------------------------------------------------------------------- #
def e0_draws(mx_wide: pd.DataFrame, target: int, sex: str,
             n_sims: int = N_SIMS, seed: int = SEED) -> tuple[np.ndarray, int]:
    """Simulated e0 draws at ``target`` from a Lee-Carter fit to ``mx_wide``.

    Works on both grids: the step size is inferred from the fitted year index,
    so a 5-year-period series advances k_t in 5-year steps. Returns the draws
    and the year actually reached (may differ from ``target`` on a coarse grid).
    """
    fit = fit_lee_carter(mx_wide)
    yrs = fit.years.astype(int)
    step = int(np.median(np.diff(yrs))) if len(yrs) > 1 else 1
    last = int(yrs[-1])

    horizon = max(1, int(np.ceil((target - last) / step)))
    _, kt_paths = forecast_kt(fit, horizon=horizon, n_sims=n_sims, seed=seed)

    kt = kt_paths[:, -1]
    logm = fit.ax[:, None] + np.outer(fit.bx, kt)
    return e0_from_mx(fit.ages, np.exp(logm), sex), last + horizon * step


def decompose(draws: dict[str, np.ndarray]) -> dict:
    """Law-of-total-variance split into within- and between-reconstruction parts."""
    means = np.array([d.mean() for d in draws.values()])
    within = float(np.mean([d.var(ddof=1) for d in draws.values()]))
    between = float(means.var(ddof=1))  # ddof=1: R-1 degrees of freedom only
    total = within + between
    pooled = np.concatenate(list(draws.values()))
    return {
        "n_reconstructions": len(draws),
        "sd_within": np.sqrt(within),
        "sd_between": np.sqrt(between),
        "sd_total": np.sqrt(total),
        "inflation": np.sqrt(total) / np.sqrt(within) if within > 0 else np.nan,
        "pooled_lo95": float(np.percentile(pooled, 2.5)),
        "pooled_hi95": float(np.percentile(pooled, 97.5)),
        "pooled_median": float(np.median(pooled)),
    }


# --------------------------------------------------------------------------- #
# Arms
# --------------------------------------------------------------------------- #
def arm_a() -> tuple[dict[str, np.ndarray], int]:
    """wpp2024 vs wpp2022, both sexes, native single-age annual grid."""
    draws, reached = {}, None
    for rev in ("wpp2024", "wpp2022"):
        mx = _load_wide(rev, "mxB")
        mx = mx.loc[:, [c for c in mx.columns if c <= FIT_LAST]]
        draws[rev], reached = e0_draws(mx, 2074, sex="both")
    return draws, reached


def arm_b() -> tuple[dict[str, np.ndarray], int]:
    """wpp2024 vs wpp2022 vs wpp2019, males, abridged x 5-year grid."""
    draws, reached = {}, None
    for rev in ("wpp2024", "wpp2022"):
        mx_abr, pop_abr = _abridge(_load_wide(rev, "mxM"), _load_wide(rev, "popM"))
        mx = _close_open_age(mx_abr, pop_abr)
        mx = mx.loc[:, [c for c in mx.columns if c <= FIT_LAST]]
        draws[rev], reached = e0_draws(mx, 2074, sex="male")

    mx19 = _close_open_age(_load_wide("wpp2019", "mxM"), None)
    mx19 = mx19.loc[:, [c for c in mx19.columns if c <= FIT_LAST]]
    draws["wpp2019"], reached = e0_draws(mx19, 2074, sex="male")
    return draws, reached


# --------------------------------------------------------------------------- #
def _report(name: str, draws: dict[str, np.ndarray], reached: int) -> pd.DataFrame:
    print(f"\n=== {name} (target 2074, reached {reached}) ===")
    rows = []
    for rev, d in draws.items():
        lo, hi = np.percentile(d, [2.5, 97.5])
        print(f"  {rev:<9} e0 = {np.median(d):6.2f}  [95% PI {lo:.2f}, {hi:.2f}]"
              f"   width {hi - lo:.2f}")
        rows.append({"arm": name, "source": rev, "e0_median": np.median(d),
                     "lo95": lo, "hi95": hi, "width": hi - lo})

    dec = decompose(draws)
    print(f"  {'-' * 62}")
    print(f"  within-reconstruction sd  = {dec['sd_within']:.3f} yrs "
          f"(what a single-source forecast reports)")
    print(f"  between-reconstruction sd = {dec['sd_between']:.3f} yrs "
          f"(what it discards; {dec['n_reconstructions'] - 1} df)")
    print(f"  total sd                  = {dec['sd_total']:.3f} yrs")
    print(f"  interval inflation factor = {dec['inflation']:.2f}x")
    print(f"  pooled 95% PI = [{dec['pooled_lo95']:.2f}, {dec['pooled_hi95']:.2f}]"
          f"  width {dec['pooled_hi95'] - dec['pooled_lo95']:.2f}")
    rows.append({"arm": name, "source": "POOLED", "e0_median": dec["pooled_median"],
                 "lo95": dec["pooled_lo95"], "hi95": dec["pooled_hi95"],
                 "width": dec["pooled_hi95"] - dec["pooled_lo95"],
                 "sd_within": dec["sd_within"], "sd_between": dec["sd_between"],
                 "sd_total": dec["sd_total"], "inflation": dec["inflation"]})
    return pd.DataFrame(rows)


def _figure(a: dict[str, np.ndarray], b: dict[str, np.ndarray]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, (draws, title) in zip(axs, [(a, "Arm A: both sexes, single-age annual"),
                                        (b, "Arm B: males, abridged 5-year")]):
        for i, (rev, d) in enumerate(draws.items()):
            ax.hist(d, bins=60, alpha=0.45, label=rev, color=f"C{i}", density=True)
            ax.axvline(np.median(d), color=f"C{i}", lw=1.4)
        ax.set_title(title)
        ax.set_xlabel("forecast $e_0$ in 2074 (years)")
        ax.set_ylabel("density")
        ax.legend(fontsize=8)

    f.suptitle("Same model, same country, different reconstruction of the same past")
    f.tight_layout()
    f.savefig(FIG / "reconstruction_uncertainty.png", dpi=130)
    plt.close(f)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PROC.mkdir(parents=True, exist_ok=True)

    a, ra = arm_a()
    b, rb = arm_b()

    out = pd.concat([_report("Arm A", a, ra), _report("Arm B", b, rb)],
                    ignore_index=True)
    out.to_csv(PROC / "reconstruction_uncertainty.csv", index=False)

    _figure(a, b)

    print("\n" + "=" * 68)
    print("CAVEAT (carry this into the paper): successive WPP revisions share")
    print("data, methods and analysts, so they are not independent draws from")
    print("the space of plausible reconstructions. The between-revision spread")
    print("above is a LOWER BOUND on reconstruction uncertainty, estimated on")
    print("very few degrees of freedom. The true hidden uncertainty is larger.")
    print("=" * 68)
    print(f"\nWrote {PROC / 'reconstruction_uncertainty.csv'}")
    print(f"Wrote {FIG / 'reconstruction_uncertainty.png'}")


if __name__ == "__main__":
    main()
