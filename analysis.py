"""ABC-XYZ segmentation and an honest look at the safety-stock formula.

Reads data/demand.csv (sku, month, qty, unit_price, pattern), classifies every
SKU by value (ABC) and by demand variability (XYZ), then stress-tests the
textbook safety-stock formula: what service does z * sigma actually deliver
on volatile items?

Outputs: charts/*.svg + headline numbers as JSON on stdout.
"""

from __future__ import annotations

import json

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------- palette ---
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
BLUE = "#2a78d6"     # slot 1
AQUA = "#1baf7a"     # slot 2
YELLOW = "#eda100"   # slot 3

mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": INK,
        "axes.edgecolor": BASELINE,
        "axes.labelcolor": INK_2,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "svg.fonttype": "none",
    }
)

Z95 = 1.6449  # z-score for a 95% cycle-service target
XYZ_THRESHOLDS = (0.5, 1.0)  # CV boundaries: X < 0.5 <= Y < 1.0 <= Z


def classify(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("sku").agg(
        total_qty=("qty", "sum"),
        mean_qty=("qty", "mean"),
        std_qty=("qty", "std"),
        unit_price=("unit_price", "first"),
        pattern=("pattern", "first"),
    )
    g["annual_value"] = g.total_qty * g.unit_price / 3.0  # 36 months -> yearly
    g = g.sort_values("annual_value", ascending=False)
    share = g.annual_value.cumsum() / g.annual_value.sum()
    g["abc"] = np.where(share <= 0.80, "A", np.where(share <= 0.95, "B", "C"))
    g["cv"] = np.where(g.mean_qty > 0, g.std_qty / g.mean_qty, np.inf)
    g["xyz"] = np.where(
        g.cv < XYZ_THRESHOLDS[0], "X", np.where(g.cv < XYZ_THRESHOLDS[1], "Y", "Z")
    )
    return g


def service_stress_test(df: pd.DataFrame, cls: pd.DataFrame) -> pd.DataFrame:
    """Set stock at mu + z95*sigma per SKU; measure what that actually delivers."""
    rows = []
    for sku, g in df.groupby("sku"):
        y = g.qty.to_numpy(dtype=float)
        mu, sigma = y.mean(), y.std()
        s_level = mu + Z95 * sigma
        cycle_service = float((y <= s_level).mean())          # no-stockout months
        fill_rate = float(np.minimum(y, s_level).sum() / y.sum()) if y.sum() > 0 else 1.0
        rows.append(
            {
                "sku": sku,
                "xyz": cls.loc[sku, "xyz"],
                "abc": cls.loc[sku, "abc"],
                "cycle_service": cycle_service,
                "fill_rate": fill_rate,
                "demand": y.sum(),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- charts ----
def chart_scatter(cls: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    colors = {"A": BLUE, "B": AQUA, "C": YELLOW}
    cv_cap = 2.2
    for abc, gg in cls.groupby("abc"):
        ax.scatter(
            gg.cv.clip(upper=cv_cap),
            gg.annual_value / 1000,
            s=70, color=colors[abc], label=f"{abc} items", zorder=3,
            edgecolors=SURFACE, linewidths=1.5,
        )
    for x in XYZ_THRESHOLDS:
        ax.axvline(x, color=BASELINE, linewidth=1.1, linestyle="--", zorder=2)
    ax.set_yscale("log")
    ymax = cls.annual_value.max() / 1000 * 1.6
    for x, lab in ((0.25, "X\nstable"), (0.75, "Y\nvariable"), (1.6, "Z\nvolatile")):
        ax.text(x, ymax, lab, ha="center", va="top", fontsize=11, color=MUTED)
    ax.set_xlabel("Demand variability (coefficient of variation, capped at 2.2)")
    ax.set_ylabel("Annual value (k, log scale)")
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    ax.set_title("48 SKUs on the two axes that should set your planning policy",
                 fontsize=13, loc="left", color=INK, pad=10)
    fig.tight_layout()
    fig.savefig("charts/abc_xyz_scatter.svg")
    plt.close(fig)


def chart_pareto(cls: pd.DataFrame) -> dict:
    v = cls.annual_value.sort_values(ascending=False)
    cum = v.cumsum() / v.sum() * 100
    x = np.arange(1, len(v) + 1) / len(v) * 100
    n_a = int((cls.abc == "A").sum())
    fig, ax = plt.subplots(figsize=(8.4, 4.0))
    ax.plot(x, cum, color=BLUE, linewidth=2.2, zorder=3)
    a_x = n_a / len(v) * 100
    ax.axvline(a_x, color=BASELINE, linewidth=1.1, linestyle="--")
    ax.annotate(
        f"{n_a} SKUs ({a_x:.0f}%) = 80% of value",
        xy=(a_x, 80), xytext=(a_x + 8, 62), fontsize=10.5, color=INK,
        arrowprops=dict(arrowstyle="->", color=MUTED),
    )
    ax.set_xlabel("Share of SKUs (%)")
    ax.set_ylabel("Cumulative value (%)")
    ax.set_ylim(0, 105)
    ax.set_title("The pareto curve everyone knows - it is the easy half of the answer",
                 fontsize=13, loc="left", color=INK, pad=10)
    fig.tight_layout()
    fig.savefig("charts/pareto_curve.svg")
    plt.close(fig)
    return {"a_sku_count": n_a, "a_sku_share_pct": round(a_x, 1)}


def chart_service_honesty(st_df: pd.DataFrame) -> dict:
    agg = st_df.groupby("xyz").apply(
        lambda g: pd.Series(
            {
                "cycle_service": np.average(g.cycle_service, weights=g.demand) * 100,
                "fill_rate": np.average(g.fill_rate, weights=g.demand) * 100,
            }
        ),
        include_groups=False,
    ).loc[["X", "Y", "Z"]]

    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    x = np.arange(3)
    w = 0.36
    b1 = ax.bar(x - w / 2, agg.cycle_service, width=w - 0.02, color=BLUE, zorder=3,
                label="Cycle service (no-stockout months)")
    b2 = ax.bar(x + w / 2, agg.fill_rate, width=w - 0.02, color=AQUA, zorder=3,
                label="Fill rate (units actually served)")
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 1.2,
                    f"{r.get_height():.0f}%", ha="center", fontsize=10.5, color=INK)
    ax.axhline(95, color=INK_2, linewidth=1.2, linestyle="--", zorder=2)
    ax.text(2.42, 95.8, "95% promise", fontsize=10, color=INK_2, ha="right")
    ax.set_xticks(x, ["X (stable)", "Y (variable)", "Z (volatile)"], fontsize=11, color=INK_2)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Achieved service (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="lower left", frameon=False, fontsize=9.5)
    ax.set_title("Stock set at mu + 1.64 sigma everywhere: what '95%' actually delivers",
                 fontsize=13, loc="left", color=INK, pad=10)
    fig.tight_layout()
    fig.savefig("charts/service_promise_vs_delivery.svg")
    plt.close(fig)
    return {
        "z_class_cycle_service_pct": round(float(agg.loc["Z", "cycle_service"]), 1),
        "z_class_fill_rate_pct": round(float(agg.loc["Z", "fill_rate"]), 1),
        "x_class_fill_rate_pct": round(float(agg.loc["X", "fill_rate"]), 1),
    }


def chart_cost_of_nines(df: pd.DataFrame, cls: pd.DataFrame) -> None:
    sku = cls[(cls.abc == "A") & (cls.xyz == "X")].index[0]
    y = df[df.sku == sku].qty.to_numpy(dtype=float)
    mu, sigma = y.mean(), y.std()
    from math import erf, sqrt

    def z_for(p: float) -> float:  # inverse normal via bisection (no scipy)
        lo, hi = 0.0, 5.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if 0.5 * (1 + erf(mid / sqrt(2))) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    levels = [0.90, 0.95, 0.98, 0.99, 0.995, 0.999]
    ss = [z_for(p) * sigma for p in levels]
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.plot([p * 100 for p in levels], ss, color=BLUE, linewidth=2.2, marker="o",
            markersize=6, zorder=3)
    for p, s in zip(levels, ss):
        ax.annotate(f"{s:.0f}", (p * 100, s), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=10, color=INK)
    ax.set_xlabel("Cycle-service target (%)")
    ax.set_ylabel(f"Safety stock (units, {sku})")
    ax.set_title("The cost of nines: service targets are pricing decisions, not slogans",
                 fontsize=13, loc="left", color=INK, pad=10)
    fig.tight_layout()
    fig.savefig("charts/cost_of_nines.svg")
    plt.close(fig)


def main() -> None:
    df = pd.read_csv("data/demand.csv")
    cls = classify(df)
    st_df = service_stress_test(df, cls)

    nine_box = cls.groupby(["abc", "xyz"]).size().unstack(fill_value=0).reindex(
        index=["A", "B", "C"], columns=["X", "Y", "Z"], fill_value=0
    )
    value_box = (
        cls.groupby(["abc", "xyz"]).annual_value.sum().unstack(fill_value=0)
        .reindex(index=["A", "B", "C"], columns=["X", "Y", "Z"], fill_value=0)
        / cls.annual_value.sum() * 100
    ).round(1)

    out: dict = {
        "n_skus": int(len(cls)),
        "nine_box_counts": json.loads(nine_box.to_json()),
        "nine_box_value_share_pct": json.loads(value_box.to_json()),
        "az_bz_value_share_pct": round(float(
            value_box.loc["A", "Z"] + value_box.loc["B", "Z"]
        ), 1),
    }
    chart_scatter(cls)
    out |= chart_pareto(cls)
    out |= chart_service_honesty(st_df)
    chart_cost_of_nines(df, cls)
    cls.reset_index()[["sku", "pattern", "annual_value", "cv", "abc", "xyz"]].round(3).to_csv(
        "data/classification.csv", index=False
    )
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
