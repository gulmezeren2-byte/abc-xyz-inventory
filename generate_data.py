"""Synthetic monthly demand generator for forecast-accuracy experiments.

Builds 36 months of demand for 48 SKUs across the four classic demand
patterns planners meet in practice:

- smooth       : stable base + annual seasonality + mild trend
- erratic      : high variance, no reliable season
- intermittent : many zero months, small order sizes
- lumpy        : many zero months, large irregular order sizes

Seeded for reproducibility. Output: data/demand.csv (sku, month, qty, unit_price, pattern)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RNG = np.random.default_rng(7)
MONTHS = pd.date_range("2023-07-01", periods=36, freq="MS")


def smooth_sku(i: int) -> np.ndarray:
    base = RNG.uniform(200, 1500)
    trend = RNG.uniform(-0.02, 0.04) / 12
    amp = RNG.uniform(0.10, 0.25)
    phase = RNG.uniform(0, 2 * np.pi)
    t = np.arange(36)
    season = 1 + amp * np.sin(2 * np.pi * t / 12 + phase)
    noise = RNG.normal(1, RNG.uniform(0.06, 0.14), 36)
    return np.maximum(0, base * (1 + trend * t) * season * noise).round()


def erratic_sku(i: int) -> np.ndarray:
    base = RNG.uniform(100, 600)
    noise = RNG.normal(1, RNG.uniform(0.35, 0.60), 36)
    return np.maximum(0, base * noise).round()


def intermittent_sku(i: int) -> np.ndarray:
    p = RNG.uniform(0.40, 0.70)
    hit = RNG.random(36) < p
    size = RNG.lognormal(mean=np.log(RNG.uniform(10, 60)), sigma=0.4, size=36)
    return np.where(hit, size, 0).round()


def lumpy_sku(i: int) -> np.ndarray:
    p = RNG.uniform(0.30, 0.50)
    hit = RNG.random(36) < p
    size = RNG.lognormal(mean=np.log(RNG.uniform(40, 200)), sigma=0.9, size=36)
    return np.where(hit, size, 0).round()


def main() -> None:
    rows = []
    makers = (
        [("smooth", smooth_sku)] * 16
        + [("erratic", erratic_sku)] * 12
        + [("intermittent", intermittent_sku)] * 12
        + [("lumpy", lumpy_sku)] * 8
    )
    for i, (pattern, maker) in enumerate(makers):
        qty = maker(i)
        price = round(float(RNG.uniform(5, 500)), 2)
        for m, q in zip(MONTHS, qty):
            rows.append((f"SKU-{i+1:03d}", m.date().isoformat(), int(q), price, pattern))

    df = pd.DataFrame(rows, columns=["sku", "month", "qty", "unit_price", "pattern"])
    df.to_csv("data/demand.csv", index=False)
    zero_share = (df.qty == 0).mean() * 100
    print(f"Wrote data/demand.csv: {df.sku.nunique()} SKUs x {df.month.nunique()} months")
    print(f"Zero-demand months overall: {zero_share:.1f}%")


if __name__ == "__main__":
    main()
