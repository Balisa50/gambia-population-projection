"""Lee-Carter against UN interval widths in thirty countries.

The analysis follows docs/06-width-test-plan.md.

Run:  python src/width_test.py
Out:  data/processed/width_test.csv, width_test_summary.json
      figures/width_test.png (FIGDIR and FIGSTYLE as for the other figures)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import mannwhitneyu, spearmanr

import figstyle  # noqa: F401
from leecarter import backtest, e0_from_mx, fit_lee_carter, forecast_e0
from volatility_comparison import NO_REGISTRATION, PINNED_SHA, REGISTRATION

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "wpp2024_all"
PROC = ROOT / "data" / "processed"
FIG = Path(os.environ.get("FIGDIR", ROOT / "figures"))
BASE = f"https://raw.githubusercontent.com/PPgp/wpp2024/{PINNED_SHA}/data-raw/"
HORIZONS = (1, 10, 25, 50)
REG, NOREG = "registration", "no registration"


def load(name: str) -> pd.DataFrame:
    path = RAW / name
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        r = requests.get(BASE + name, timeout=900)
        r.raise_for_status()
        path.write_bytes(r.content)
    keep = {int(c) for c in {**REGISTRATION, **NO_REGISTRATION}}
    d = pd.read_csv(path, sep="\t")
    return d[d["country_code"].isin(keep)]


def rates(mx: pd.DataFrame, code: int, last: int) -> pd.DataFrame:
    d = mx[mx["country_code"] == code].set_index("age")
    d = d[[str(y) for y in range(1950, last + 1)]].astype(float)
    d.columns = d.columns.astype(int)
    assert (d > 0).all().all(), f"non-positive rates for {code}"
    return d


def widths(m: pd.DataFrame) -> np.ndarray:
    fc = forecast_e0(fit_lee_carter(m), horizon=max(HORIZONS))
    w = (fc["e0_hi95"] - fc["e0_lo95"]).to_numpy()
    return w[[h - 1 for h in HORIZONS]]


def contrast(d: pd.DataFrame, col: str) -> dict:
    a = d.loc[d["group"] == NOREG, col].to_numpy()
    b = d.loc[d["group"] == REG, col].to_numpy()
    rng = np.random.default_rng(42)
    boot = (np.median(rng.choice(a, (10_000, len(a))), axis=1)
            / np.median(rng.choice(b, (10_000, len(b))), axis=1))
    return {"no_registration": float(np.median(a)), "registration": float(np.median(b)),
            "contrast": float(np.median(a) / np.median(b)),
            "ci95": np.percentile(boot, [2.5, 97.5]).round(3).tolist(),
            "p_one_sided": float(mannwhitneyu(a, b, alternative="greater").pvalue)}


def main() -> None:
    mx = load("mxB.txt")
    lo, hi = (load(f"e0Bproj95{s}.txt").set_index("country_code") for s in "lu")
    rows = []
    for group, members in ((REG, REGISTRATION), (NOREG, NO_REGISTRATION)):
        for code, name in members.items():
            c = int(code)
            m = rates(mx, c, 2019)
            un = np.array([hi.at[c, str(2023 + h)] - lo.at[c, str(2023 + h)]
                           for h in HORIZONS])
            lc, lc23 = widths(m), widths(rates(mx, c, 2023))
            bt = backtest(m, cutoff=1990)
            row = {"country": name, "group": group,
                   "e0_2019": e0_from_mx(m.index.to_numpy(float), m[2019].to_numpy())[0],
                   "sigma": fit_lee_carter(m).innovation_sd(),
                   "un_width": np.exp(np.log(un).mean()),
                   "lc_width": np.exp(np.log(lc).mean()),
                   "ratio": np.exp(np.log(un / lc).mean()),
                   "ratio_fit2023": np.exp(np.log(un / lc23).mean()),
                   "backtest_coverage": bt["in_95PI"].mean()}
            for h, u, v in zip(HORIZONS, un, lc):
                row |= {f"un_{h}": u, f"lc_{h}": v, f"ratio_{h}": u / v}
            rows.append(row)
    d = pd.DataFrame(rows)
    PROC.mkdir(parents=True, exist_ok=True)
    d.round(4).to_csv(PROC / "width_test.csv", index=False)

    logs = np.log(d.set_index("group")[["un_width", "lc_width", "ratio"]])
    g = logs.groupby(level=0).mean()
    diff = g.loc[NOREG] - g.loc[REG]
    # Added after the first run, so not part of the plan: intervals for the split.
    rng = np.random.default_rng(42)
    boot = {c: rng.choice(logs.loc[NOREG, c], (10_000, 15)).mean(1)
            - rng.choice(logs.loc[REG, c], (10_000, 15)).mean(1)
            for c in ("un_width", "lc_width")}
    split_ci = {"un_part": np.percentile(boot["un_width"], [2.5, 97.5]).round(3).tolist(),
                "lee_carter_part": np.percentile(-boot["lc_width"], [2.5, 97.5]).round(3).tolist()}
    out = {"primary": contrast(d, "ratio"),
           "log_split": {"total": float(diff["ratio"]), "un_part": float(diff["un_width"]),
                         "lee_carter_part": float(-diff["lc_width"])},
           "log_split_ci95_post_hoc": split_ci,
           "by_horizon": {h: contrast(d, f"ratio_{h}") for h in HORIZONS},
           "fit_to_2023": contrast(d, "ratio_fit2023"),
           "medians": d.groupby("group")[["un_width", "lc_width", "sigma", "e0_2019",
                                           "backtest_coverage"]].median().to_dict(),
           "mean_coverage": d.groupby("group")["backtest_coverage"].mean().to_dict(),
           "spearman_sigma_ratio": {k: [float(x) for x in spearmanr(v["sigma"], v["ratio"])]
                                    for k, v in d.groupby("group")}}
    (PROC / "width_test_summary.json").write_text(json.dumps(out, indent=2))
    print(d.round(2).to_string(index=False))
    print(json.dumps(out, indent=2))
    figure(d)


def figure(d: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    f, ax = plt.subplots(figsize=(6.4, 4.8))
    for (name, v), mark in zip(d.groupby("group"), "os"):
        ax.scatter(v["lc_width"], v["un_width"], marker=mark, label=name)
    gm = d[d["country"] == "Gambia"].iloc[0]
    ax.scatter(gm["lc_width"], gm["un_width"], marker="*", s=200, color="C3",
               zorder=5, label="The Gambia")
    ax.plot([0, 12], [0, 12], "--", lw=1, color="grey", label="equal width")
    ax.set(xlim=(0, 6), ylim=(0, 12), xlabel="Lee-Carter 95% width (years)",
           ylabel="UN 95% width (years)")
    ax.legend(fontsize=8)
    f.tight_layout()
    f.savefig(FIG / "width_test.png", dpi=150)
    plt.close(f)


if __name__ == "__main__":
    main()
