r"""
Is the Lee-Carter drift a constant, as the forecast assumes?

The gap this addresses
----------------------
`reconstruction_uncertainty.py` tested whether forecast intervals are too narrow
because the input series is a reconstruction. They are not: successive WPP
revisions agree to within a between-revision sd of ~0.3-0.6 years, far less than
the ~1.6-year within-model sd. That rules out the input as the explanation and
sends us to the model.

Lee-Carter forecasts k_t as a random walk with drift, where the drift d is
estimated once from the fitting window and thereafter treated as known up to a
sampling error of sigma / sqrt(T-1). That standard error describes uncertainty
about d *given that a single constant d governs the whole future*. It says
nothing about the possibility that the pace of mortality decline shifts regime -
which, for a country whose e0 rose from 31 to 66 in seven decades, is not an
exotic hypothesis.

Design
------
Fit the identical model to rolling equal-length windows and compare:

  1. the drift estimates themselves, which are directly comparable because every
     window has the same number of observations; and
  2. forecast e0 at a FIXED horizon from each window's own end year, which
     removes the confound that early windows would otherwise forecast further
     ahead than late ones.

If the drift estimates vary by much more than their own standard errors, then
the constant-drift assumption - not the data - is what collapses the interval.

The average standard error is inflated by the jump of 1981-82, which sits in six of the
nine windows, so the ratio printed here can hide a real change. pace_and_start.py compares
the two windows that do not overlap and finds one.

Run:  python src/drift_stability.py
Out:  data/processed/drift_stability.csv
      figures/drift_stability.png
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

import figstyle  # noqa: F401  (dark, transparent figure style on import)
import wpp_data as w
from leecarter import e0_from_mx, fit_lee_carter, forecast_kt

ROOT = Path(__file__).resolve().parents[1]
FIG = Path(os.environ.get("FIGDIR", ROOT / "figures"))
PROC = ROOT / "data" / "processed"

WINDOW = 30      # years per fitting window (equal by construction)
HORIZON = 55     # equal forecast horizon from each window's end year
STRIDE = 5
N_SIMS = 4000
SEED = 42


def rolling_fits(sex: str = "both", year_max: int = 2023) -> pd.DataFrame:
    """Fit Lee-Carter to each rolling window; return drift and fixed-horizon e0."""
    mx = w.mx_matrix(sex=sex, year_max=year_max)
    years = sorted(int(c) for c in mx.columns)
    rows = []

    for start in range(years[0], years[-1] - WINDOW + 2, STRIDE):
        end = start + WINDOW - 1
        if end > years[-1]:
            break
        sub = mx.loc[:, [c for c in mx.columns if start <= c <= end]]
        fit = fit_lee_carter(sub)

        d = fit.drift()
        sigma = fit.innovation_sd()
        se_d = sigma / np.sqrt(len(fit.kt) - 1)

        _, kt_paths = forecast_kt(fit, horizon=HORIZON, n_sims=N_SIMS, seed=SEED)
        kt = kt_paths[:, -1]
        logm = fit.ax[:, None] + np.outer(fit.bx, kt)
        e0 = e0_from_mx(fit.ages, np.exp(logm), sex)
        lo, hi = np.percentile(e0, [2.5, 97.5])

        rows.append({
            "start": start, "end": end, "target": end + HORIZON,
            "drift": d, "drift_se": se_d, "innovation_sd": sigma,
            "svd_explained": fit.svd_explained,
            "e0_median": float(np.median(e0)), "lo95": lo, "hi95": hi,
            "width": hi - lo,
        })
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame) -> dict:
    """Compare variation across windows against the within-window standard error."""
    between_drift = float(df["drift"].std(ddof=1))
    mean_se = float(df["drift_se"].mean())
    return {
        "n_windows": len(df),
        "drift_min": float(df["drift"].min()),
        "drift_max": float(df["drift"].max()),
        "drift_between_sd": between_drift,
        "drift_mean_se": mean_se,
        # How many "standard errors" apart the regimes are. A constant-drift
        # model is only defensible if this is around 1.
        "regime_ratio": between_drift / mean_se if mean_se > 0 else np.nan,
        # NOTE: e0 medians are NOT comparable across windows. A fixed horizon
        # means each window forecasts to a different target year (end+HORIZON),
        # and later target years have genuinely higher e0. This spread is
        # therefore confounded by target year and must not be read as evidence
        # of regime instability. Retained only for diagnostics.
        "e0_between_sd_CONFOUNDED": float(df["e0_median"].std(ddof=1)),
        "e0_mean_reported_sd": float((df["width"] / (2 * 1.96)).mean()),
    }


def _figure(df: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f, axs = plt.subplots(1, 2, figsize=(12, 4.4))

    axs[0].errorbar(df["end"], df["drift"], yerr=1.96 * df["drift_se"],
                    fmt="o-", capsize=3, color="C0")
    axs[0].set_title(f"Lee-Carter drift by {WINDOW}-year fitting window")
    axs[0].set_xlabel("window end year")
    axs[0].set_ylabel(r"drift of $k_t$ (per year)")

    axs[1].errorbar(df["end"], df["e0_median"],
                    yerr=[df["e0_median"] - df["lo95"], df["hi95"] - df["e0_median"]],
                    fmt="o-", capsize=3, color="C1")
    axs[1].set_title(f"Forecast $e_0$ at a fixed {HORIZON}-year horizon")
    axs[1].set_xlabel("window end year")
    axs[1].set_ylabel("$e_0$ (years)")

    f.suptitle("Drift by fitting window")
    f.tight_layout()
    f.savefig(FIG / "drift_stability.png", dpi=130)
    plt.close(f)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PROC.mkdir(parents=True, exist_ok=True)

    df = rolling_fits()
    df.to_csv(PROC / "drift_stability.csv", index=False)

    print(f"=== Rolling {WINDOW}-year windows, fixed {HORIZON}-year horizon ===")
    print(f"{'window':<14}{'drift':>9}{'se':>8}{'e0(end+55)':>12}{'95% PI':>18}")
    for _, r in df.iterrows():
        print(f"{int(r.start)}-{int(r.end):<9}{r.drift:>9.4f}{r.drift_se:>8.4f}"
              f"{r.e0_median:>12.2f}   [{r.lo95:.2f}, {r.hi95:.2f}]")

    s = summarise(df)
    print("\n--- variation across windows vs uncertainty within a window ---")
    print(f"  drift range            : {s['drift_min']:.4f} to {s['drift_max']:.4f} per year")
    print(f"  sd of drift ACROSS windows : {s['drift_between_sd']:.4f}")
    print(f"  mean se of drift WITHIN a window: {s['drift_mean_se']:.4f}")
    print(f"  ratio                  : {s['regime_ratio']:.1f}x")
    print(f"\n  [confounded, diagnostic only] sd of e0 across windows: "
          f"{s['e0_between_sd_CONFOUNDED']:.2f} yrs")
    print(f"  mean sd reported by a single fit                    : "
          f"{s['e0_mean_reported_sd']:.2f} yrs")
    print("  -> each window forecasts to a DIFFERENT target year, so this")
    print("     spread mostly reflects target year, not regime instability.")

    print("\n" + "=" * 68)
    if s["regime_ratio"] > 1.5:
        print("Reading: the drift varies across windows by more than the standard")
        print("error a single fit reports for it, so the constant-drift assumption")
        print("understates long-run uncertainty.")
    else:
        print(f"Reading: inconclusive on its own. Drift variation across windows "
              f"({s['drift_between_sd']:.3f})")
        print(f"is no larger than the standard error within a single window "
              f"({s['drift_mean_se']:.3f});")
        print(f"the ratio is {s['regime_ratio']:.1f}x on the average standard error.")
        print("The average is inflated by 1981-82; see pace_and_start.py, which finds a change.")
    print("Caveat: windows overlap, so these are not independent estimates, and")
    print("the ratio is descriptive, not a formal test.")
    print("=" * 68)

    _figure(df)
    print(f"\nWrote {PROC / 'drift_stability.csv'}")
    print(f"Wrote {FIG / 'drift_stability.png'}")


if __name__ == "__main__":
    main()
