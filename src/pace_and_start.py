"""
Two checks on the Lee-Carter forecasts.

1. Did the pace of mortality decline change in The Gambia?
   drift_stability.py compares the drift across windows with the AVERAGE standard
   error of a window. The jump of 1981-82 inflates that average. Here the first and
   last windows of the same design, which do not overlap, are compared directly.
   One age pattern b_x is used for the whole series so that k_t has one scale. The
   spread of the drift across windows is then added to the forecast, to see how much
   it would widen the interval.

2. Does the 29-year backtest depend on where the forecast starts?
   Classical Lee-Carter starts from the fitted rates of the last year, not the
   observed ones. The backtest in width_test.py is repeated from the observed rates
   (Lee and Miller 2001), and the direction of the misses is recorded.

Life expectancy falls as k_t rises, so interval ends come directly from the normal
quantiles of k_t and no simulation is needed.

Run:  python src/width_test.py   (first, it downloads the rates)
      python src/pace_and_start.py
Out:  data/processed/pace_change.json, data/processed/backtest_start.csv
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import wpp_data as w
from drift_stability import STRIDE, WINDOW
from leecarter import LeeCarterFit, e0_from_mx, fit_lee_carter
from volatility_comparison import NO_REGISTRATION, REGISTRATION
from width_test import NOREG, PROC, REG, load, rates

Z = 1.959964
HORIZONS = (1, 10, 25, 50)


def band(fit: LeeCarterFit, horizon: int, extra_sd: float = 0.0,
         start: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Lower end, centre and upper end of the 95% interval for e0, years 1..horizon.

    extra_sd  added standard deviation of the yearly drift
    start     observed death rates to start from; the fitted ones if None
    """
    h = np.arange(1, horizon + 1)
    s, t = fit.innovation_sd(), len(fit.kt)
    sd = np.sqrt(s**2 * h + (s**2 / (t - 1) + extra_sd**2) * h**2)
    base = fit.ax + fit.bx * fit.kt[-1] if start is None else np.log(start)

    def e0(k):
        return e0_from_mx(fit.ages, np.exp(base[:, None] + np.outer(fit.bx, k)))

    centre = fit.drift() * h
    return e0(centre + Z * sd), e0(centre), e0(centre - Z * sd)


def pace() -> dict:
    fit = fit_lee_carter(w.mx_matrix("both", year_max=2023))
    k = pd.Series(fit.kt, index=fit.years.astype(int))

    def window(a: int) -> dict:
        d = np.diff(k.loc[a:a + WINDOW - 1])
        return {"start": a, "end": a + WINDOW - 1, "drift": d.mean(),
                "se": d.std(ddof=1) / np.sqrt(len(d))}

    rows = [window(a) for a in range(1950, 2023 - WINDOW + 2, STRIDE)]
    first, last = rows[0], rows[-1]
    spread = float(np.std([r["drift"] for r in rows], ddof=1))
    un = [w.load_series(f"e0Bproj95{s}_GMB.tsv", "e0").set_index("year")["e0"] for s in "lu"]

    def table(extra: float) -> dict:
        lo, _, hi = band(fit, max(HORIZONS), extra)
        return {h: {"width": hi[h - 1] - lo[h - 1],
                    "un_ratio": (un[1][2023 + h] - un[0][2023 + h]) / (hi[h - 1] - lo[h - 1])}
                for h in HORIZONS}

    return {"windows": rows, "first": first, "last": last,
            "last_over_first": last["drift"] / first["drift"],
            "difference_in_standard_errors":
                abs(last["drift"] - first["drift"]) / np.hypot(first["se"], last["se"]),
            "drift_sd_across_windows": spread,
            "constant_drift": table(0.0), "with_drift_spread": table(spread)}


def backtest_start() -> pd.DataFrame:
    mx = load("mxB.txt")
    rows = []
    for group, members in ((REG, REGISTRATION), (NOREG, NO_REGISTRATION)):
        for code, name in members.items():
            m = rates(mx, int(code), 2019)
            train, test = m.loc[:, :1990], m.loc[:, 1991:]
            seen = e0_from_mx(m.index.to_numpy(float), test.to_numpy())
            fit = fit_lee_carter(train)
            row = {"country": name, "group": group}
            for label, start in (("fitted", None), ("observed", train[1990].to_numpy())):
                lo, _, hi = band(fit, test.shape[1], start=start)
                row |= {f"covered_{label}": np.mean((seen >= lo) & (seen <= hi)),
                        f"above_{label}": np.mean(seen > hi),
                        f"below_{label}": np.mean(seen < lo)}
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    p = pace()
    (PROC / "pace_change.json").write_text(json.dumps(p, indent=2, default=float), encoding="utf-8")
    print(json.dumps(p, indent=1, default=lambda v: round(float(v), 3)))
    b = backtest_start()
    b.round(4).to_csv(PROC / "backtest_start.csv", index=False)
    print(b.round(2).to_string(index=False))
    print(b.groupby("group").mean(numeric_only=True).round(3).to_string())


if __name__ == "__main__":
    main()
