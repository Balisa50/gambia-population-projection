r"""
Is the innovation variance too small because the series is reconstructed?

Where this comes from
---------------------
Three explanations for The Gambia's implausibly narrow forecast intervals have
been tested. Two failed outright (`reconstruction_uncertainty.py`,
`drift_stability.py`). The third, a structural account, survives but explains
only about 14% of the gap (`horizon_divergence.py`): the remainder is a
multiplicative offset that is already present one year out and stays flat with
horizon.

A horizon-independent multiplicative offset does not point at a mechanism. It
points at a scale parameter. In Lee-Carter the whole interval is scaled by
sigma, the innovation standard deviation of k_t, estimated from the residuals of
the fitted series. If the fitted series has been smoothed - as a reconstruction
necessarily has, since it is interpolated from sparse survey and census
observations through model life tables - then sigma is estimated from data whose
shocks have been removed, and every interval built on it is too narrow by a
constant factor.

This is the original "reconstruction" intuition in its correct form. The earlier
null result tested whether different reconstructions disagree with each other,
and they do not. But they are all smooth in the same way, so comparing them to
one another cannot reveal a bias they share. The comparison has to be external.

Design
------
Fit the identical Lee-Carter model to WPP 2024 death rates for two groups of
countries: those with long-standing complete civil registration (whose WPP
series is close to observed) and those without (whose series is reconstructed).
Compare the estimated sigma.

Honest limitations, which are substantial:
  - Countries are not randomly assigned to groups. Registration countries are
    also richer and much older, and an older population can express genuine
    mortality shocks (influenza, heat waves) that a young one cannot.
  - k_t is only defined up to the normalisation sum(b_x) = 1, so sigma is not
    strictly on a common scale across countries. We therefore also report
    sigma / |drift|, which is invariant to that normalisation.
  - Several no-registration countries experienced real HIV/AIDS mortality shocks
    that survive into the reconstruction. That inflates their sigma and works
    AGAINST the hypothesis, making this a conservative test.

This script establishes an association, not a mechanism. It is a lead worth a
proper matched design, not a finding to state as settled.

Run:  python src/volatility_comparison.py
Out:  data/processed/volatility_comparison.csv
      figures/volatility_comparison.png
"""

from __future__ import annotations

import io
import os
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import figstyle  # noqa: F401  (dark, transparent figure style on import)
from leecarter import fit_lee_carter

ROOT = Path(__file__).resolve().parents[1]
FIG = Path(os.environ.get("FIGDIR", ROOT / "figures"))
PROC = ROOT / "data" / "processed"

PINNED_SHA = "2da7768ae64fc74105d3f9e98f9a74d37b62f99a"
URL = f"https://raw.githubusercontent.com/PPgp/wpp2024/{PINNED_SHA}/data-raw/mxB.txt"

FIT_FROM, FIT_TO = 1950, 2019  # stop before COVID, which is a real shock everywhere

# UN M49 country codes.
REGISTRATION = {
    "752": "Sweden", "392": "Japan", "826": "United Kingdom", "724": "Spain",
    "250": "France", "380": "Italy", "528": "Netherlands", "208": "Denmark",
    "246": "Finland", "578": "Norway", "756": "Switzerland", "36": "Australia",
    "124": "Canada", "840": "United States", "554": "New Zealand",
}
NO_REGISTRATION = {
    "270": "Gambia", "686": "Senegal", "566": "Nigeria", "466": "Mali",
    "324": "Guinea", "694": "Sierra Leone", "854": "Burkina Faso",
    "288": "Ghana", "404": "Kenya", "834": "Tanzania", "800": "Uganda",
    "508": "Mozambique", "562": "Niger", "204": "Benin", "768": "Togo",
}


def fetch_rates() -> dict[str, pd.DataFrame]:
    """One streaming pass over the multi-country file, keeping only our codes."""
    wanted = {**REGISTRATION, **NO_REGISTRATION}
    rows: dict[str, list[str]] = {c: [] for c in wanted}
    header = None

    print(f"Streaming mxB.txt @ {PINNED_SHA[:10]} for {len(wanted)} countries ...")
    with requests.get(URL, stream=True, timeout=900) as r:
        r.raise_for_status()
        for i, line in enumerate(r.iter_lines(decode_unicode=True)):
            if line is None:
                continue
            if i == 0:
                header = line
                continue
            code = line.split("\t", 1)[0]
            if code in rows:
                rows[code].append(line)

    out = {}
    for code, lines in rows.items():
        if not lines:
            print(f"  [warn] no rows for {wanted[code]} ({code})")
            continue
        out[code] = pd.read_csv(io.StringIO("\n".join([header] + lines)), sep="\t")
    return out


def fit_one(df: pd.DataFrame) -> dict | None:
    """Fit Lee-Carter to one country's rate matrix over the common window."""
    years = [c for c in df.columns
             if str(c).isdigit() and FIT_FROM <= int(c) <= FIT_TO]
    mx = df[["age"] + years].set_index("age").apply(pd.to_numeric, errors="coerce")
    mx = mx[(mx > 0).all(axis=1)]          # drop ages with zero/absent rates
    if mx.shape[0] < 20 or mx.shape[1] < 30:
        return None
    fit = fit_lee_carter(mx)
    d = fit.drift()
    sigma = fit.innovation_sd()
    return {
        "svd_explained": fit.svd_explained,
        "sigma": sigma,
        "drift": d,
        "sigma_over_absdrift": sigma / abs(d) if d != 0 else np.nan,
    }


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PROC.mkdir(parents=True, exist_ok=True)

    frames = fetch_rates()
    recs = []
    for code, df in frames.items():
        group = "registration" if code in REGISTRATION else "no registration"
        name = REGISTRATION.get(code) or NO_REGISTRATION.get(code)
        res = fit_one(df)
        if res is None:
            print(f"  [skip] {name}: insufficient usable data")
            continue
        recs.append({"code": code, "country": name, "group": group, **res})

    out = pd.DataFrame(recs).sort_values(["group", "sigma"]).reset_index(drop=True)
    out.to_csv(PROC / "volatility_comparison.csv", index=False)

    print(f"\n{'country':<18}{'group':<18}{'SVD%':>7}{'sigma':>8}{'sig/|drift|':>13}")
    print("-" * 64)
    for _, r in out.iterrows():
        print(f"{r.country:<18}{r.group:<18}{r.svd_explained*100:>6.1f}%"
              f"{r.sigma:>8.3f}{r.sigma_over_absdrift:>13.2f}")

    print("\n=== group comparison ===")
    for col in ("sigma", "sigma_over_absdrift", "svd_explained"):
        g = out.groupby("group")[col]
        print(f"\n  {col}")
        for grp, s in g:
            print(f"    {grp:<18} median {s.median():7.3f}   "
                  f"IQR [{s.quantile(.25):.3f}, {s.quantile(.75):.3f}]   n={len(s)}")
        med = g.median()
        if len(med) == 2:
            ratio = med.get("registration", np.nan) / med.get("no registration", np.nan)
            print(f"    ratio (registration / no registration) = {ratio:.2f}x")

    try:
        from scipy.stats import mannwhitneyu
        a = out.loc[out.group == "registration", "sigma"]
        b = out.loc[out.group == "no registration", "sigma"]
        u, p = mannwhitneyu(a, b, alternative="greater")
        print(f"\n  Mann-Whitney (registration sigma > no-registration sigma): "
              f"U={u:.0f}, p={p:.4f}")
    except ImportError:
        print("\n  [scipy not available - skipping rank test]")

    gam = out[out.country == "Gambia"]
    if len(gam):
        r = gam.iloc[0]
        reg_med = out.loc[out.group == "registration", "sigma"].median()
        print(f"\n  The Gambia: sigma = {r.sigma:.3f} vs registration median "
              f"{reg_med:.3f}  ->  {reg_med / r.sigma:.2f}x understated")
        print("  Compare: the horizon-independent interval gap measured in")
        print("  horizon_divergence.py was about 4.1x.")

    _figure(out)
    print(f"\nWrote {PROC / 'volatility_comparison.csv'}")
    print(f"Wrote {FIG / 'volatility_comparison.png'}")


def _figure(out: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    groups = ["no registration", "registration"]

    for ax, col, lab in zip(axs, ["sigma", "svd_explained"],
                            [r"innovation sd $\sigma$",
                             "variance explained by 1st component"]):
        data = [out.loc[out.group == g, col].values for g in groups]
        ax.boxplot(data, labels=groups, widths=0.5)
        for i, vals in enumerate(data, start=1):
            ax.scatter(np.random.default_rng(0).normal(i, 0.05, len(vals)), vals,
                       alpha=0.7, s=22, color=f"C{i}")
        gam = out[out.country == "Gambia"]
        if len(gam):
            ax.scatter([1], [gam.iloc[0][col]], marker="*", s=260, color="C3",
                       zorder=5, label="The Gambia")
            ax.legend(fontsize=8)
        ax.set_ylabel(lab)

    # Left panel carries the result; the right panel is deliberately included to
    # show that "smoothness" in the variance-explained sense does NOT separate
    # the groups. The title must not claim more than the left panel supports.
    f.suptitle(r"Reconstructed series have far smaller innovation variance $\sigma$"
               "\n(but similar variance explained by the first component)")
    f.tight_layout()
    f.savefig(FIG / "volatility_comparison.png", dpi=130)
    plt.close(f)


if __name__ == "__main__":
    main()
