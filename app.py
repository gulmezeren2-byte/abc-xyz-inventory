"""ABC-XYZ Planner - segment your SKUs and get policy recommendations.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Upload monthly demand (sku, month, qty[, unit_price]) or explore the sample.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from analysis import XYZ_THRESHOLDS, classify

st.set_page_config(page_title="ABC-XYZ Planner", page_icon="🧭", layout="wide")

POLICY = {
    ("A", "X"): "Tight forecasting pays off here. Low safety stock, frequent review, automate replenishment.",
    ("A", "Y"): "Forecast + healthy buffer. Review monthly; investigate the variability drivers.",
    ("A", "Z"): "Do NOT chase forecasts. Buffer strategically, negotiate lead times, consider make-to-order.",
    ("B", "X"): "Automate with simple rules (min-max). Little management attention needed.",
    ("B", "Y"): "Standard policy: periodic review, moderate safety stock.",
    ("B", "Z"): "Buffer or accept longer promise dates. Check if variability is self-inflicted (promos, batching).",
    ("C", "X"): "Full autopilot: min-max with generous bands. Do not spend planner time here.",
    ("C", "Y"): "Simple rules; review quarterly.",
    ("C", "Z"): "Candidates for rationalization: kill, consolidate or move to on-demand sourcing.",
}

st.title("🧭 ABC-XYZ Planner")
st.caption(
    "Value tells you where the money is; variability tells you what planning "
    "approach can work. The policy lives in the combination."
)

uploaded = st.file_uploader("Upload monthly demand CSV (sku, month, qty[, unit_price])", type="csv")
if uploaded is not None:
    df = pd.read_csv(uploaded)
    missing = [c for c in ("sku", "month", "qty") if c not in df.columns]
    if missing:
        st.error(f"Missing required columns: {missing}")
        st.stop()
    if "unit_price" not in df.columns:
        df["unit_price"] = 1.0
        st.warning("No unit_price column - ABC will rank by volume instead of value.")
    if "pattern" not in df.columns:
        df["pattern"] = "-"
else:
    df = pd.read_csv("data/demand.csv")
    st.info("Using the bundled synthetic sample (48 SKUs x 36 months). Upload a CSV to segment your own portfolio.")

cls = classify(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("SKUs", f"{len(cls)}")
c2.metric("A items", f"{(cls.abc == 'A').sum()}")
c3.metric("Volatile (Z) items", f"{(cls.xyz == 'Z').sum()}")
az = cls[(cls.abc == "A") & (cls.xyz == "Z")]
c4.metric("A-Z (high value, volatile)", f"{len(az)}", help="Your hardest planning problem lives here.")

st.divider()
left, right = st.columns([1.1, 1])

with left:
    st.subheader("The 9-box")
    counts = cls.groupby(["abc", "xyz"]).size().unstack(fill_value=0).reindex(
        index=["A", "B", "C"], columns=["X", "Y", "Z"], fill_value=0
    )
    st.dataframe(counts, use_container_width=True)
    sel_abc = st.selectbox("Policy for cell - value class", ["A", "B", "C"])
    sel_xyz = st.selectbox("...and variability class", ["X", "Y", "Z"])
    st.success(POLICY[(sel_abc, sel_xyz)])

with right:
    st.subheader("Safety-stock calculator")
    sku = st.selectbox("SKU", cls.index.tolist())
    y = df[df.sku == sku].qty.to_numpy(dtype=float)
    mu, sigma = float(y.mean()), float(y.std())
    service = st.slider("Cycle-service target (%)", 85, 99, 95)
    lead_time = st.number_input("Lead time (months)", 0.25, 6.0, 1.0, step=0.25)
    from math import erf, sqrt

    def z_for(p: float) -> float:
        lo, hi = 0.0, 5.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if 0.5 * (1 + erf(mid / sqrt(2))) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    z = z_for(service / 100)
    ss = z * sigma * np.sqrt(lead_time)
    rop = mu * lead_time + ss
    st.metric("Safety stock", f"{ss:,.0f} units")
    st.metric("Reorder point", f"{rop:,.0f} units")
    cv = sigma / mu if mu > 0 else float("inf")
    if cv >= XYZ_THRESHOLDS[1]:
        st.error(
            f"This SKU's CV is {cv:.2f} (Z class). The normal-distribution formula "
            "understates risk on demand like this - validate with a fill-rate "
            "simulation before trusting the number."
        )

st.subheader("Full classification")
st.dataframe(
    cls.reset_index()[["sku", "annual_value", "cv", "abc", "xyz"]]
    .sort_values("annual_value", ascending=False)
    .style.format({"annual_value": "{:,.0f}", "cv": "{:.2f}"}),
    use_container_width=True,
    height=320,
)

st.caption(
    "Built by Eren Gülmez - part of an open industrial-engineering toolkit. "
    "github.com/gulmezeren2-byte"
)
