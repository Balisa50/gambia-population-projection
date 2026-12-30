"""
Does the fertility uncertainty give a sensible population interval?

The UN publishes 95% bounds for the total fertility rate in each year, but not how
long a high or low rate lasts. That choice sets the width of the population
interval. This script starts the engine from the UN's own 2023 population and
median mortality, varies only fertility, and compares the result with the 95%
interval the UN publishes for The Gambia. Three choices are compared:

  yearly      a new draw every year, so high and low years cancel out
  partial     a first-order autoregression with coefficient 0.98
  persistent  each simulated future keeps its position (used in the projection)

Migration and mortality are held at the UN median, so a small shortfall against
the UN interval is expected.

Run:  python src/interval_check.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import wpp_data as w
from independent_projection import ROOT, Lx_from_mx, tfr_draw
from projection import _series_dict, load_pasfr

BASE, END, S = 2023, 2074, 2000
AGES = np.arange(101)
CASES = {"yearly": 0.0, "partial": 0.98, "persistent": 1.0}


def simulate(rho: float, seed: int = 0) -> dict[int, np.ndarray]:
    rng = np.random.default_rng(seed)
    base = {s: w.load_pop(s).pivot(index="age", columns="year", values="pop")[BASE]
            .to_numpy(float) * 1000 for s in ("female", "male")}
    mx = {s: w.mx_matrix(s, year_max=None) for s in base}
    tfr = {k: _series_dict(f"tfrproj{k}_GMB.tsv", "v") for k in ("Med", "95l", "95u")}
    mig = _series_dict("migrationprojMed_GMB.tsv", "v")
    pasfr = load_pasfr(AGES)
    srb = _series_dict("sexRatio_GMB.tsv", "v")
    srb = srb[max(srb)] / 100 if srb[max(srb)] > 5 else srb[max(srb)]

    pop = {s: np.repeat(b[:, None], S, axis=1) for s, b in base.items()}
    z = rng.normal(size=S)
    out = {}
    for yr in range(BASE + 1, END + 1):
        if yr > BASE + 1:
            z = rho * z + np.sqrt(1 - rho**2) * rng.normal(size=S)
        new, l0 = {}, {}
        for s in pop:
            m = mx[s][yr].to_numpy(float)
            L = Lx_from_mx(AGES, m, s)
            l0[s] = L[0]
            new[s] = np.zeros((101, S))
            new[s][1:] = pop[s][:-1] * L[1:] / L[:-1]
            new[s][-1] += pop[s][-1] * np.exp(-m[-1])
        rate = tfr_draw(tfr["Med"][yr], tfr["95l"][yr], tfr["95u"][yr], z)
        births = (pasfr[:, None] * 0.5 * (pop["female"] + new["female"])).sum(0) * rate
        new["female"][0] = births / (1 + srb) * l0["female"]
        new["male"][0] = births * srb / (1 + srb) * l0["male"]
        both = pop["female"] + pop["male"]
        share = np.where((AGES <= 64)[:, None], both, 0.0)
        share = share / share.sum(0)
        ff = pop["female"].sum(0) / both.sum(0)
        net = mig[yr] * 1000
        pop = {"female": np.maximum(new["female"] + net * share * ff, 0),
               "male": np.maximum(new["male"] + net * share * (1 - ff), 0)}
        out[yr] = pop["female"].sum(0) + pop["male"].sum(0)
    return out


def main() -> None:
    un = {k: _series_dict(f"popproj{k}_GMB.tsv", "v") for k in ("95l", "95u")}
    rows = [{"fertility": "UN published", "year": y, "lo95": un["95l"][y] * 1000,
             "hi95": un["95u"][y] * 1000} for y in (2050, END)]
    for name, rho in CASES.items():
        paths = simulate(rho)
        for y in (2050, END):
            lo, hi = np.percentile(paths[y], [2.5, 97.5])
            rows.append({"fertility": name, "year": y, "lo95": lo, "hi95": hi})
    df = pd.DataFrame(rows).round(0)
    df.to_csv(ROOT / "data" / "processed" / "interval_check.csv", index=False)
    print(df.to_string(index=False, float_format=lambda v: f"{v:,.0f}"))


if __name__ == "__main__":
    main()
