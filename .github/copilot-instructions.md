# Copilot instructions — abc-xyz-inventory

Python scripts that classify a SKU portfolio on two axes — value (ABC) and demand variability (XYZ) — stress-test the textbook safety-stock formula (cycle service vs. fill rate), and serve a Streamlit planner; third entry in a "measurement honesty" series.

## Build, test, lint

```bash
pip install -r requirements.txt   # Python 3.10+; pandas, numpy, matplotlib, streamlit (no scipy)

python generate_data.py   # regenerate seeded data/demand.csv (48 SKUs x 36 months)
python analysis.py        # recompute data/classification.csv + charts/*.svg; prints headline JSON to stdout
streamlit run app.py      # interactive planner: upload CSV -> 9-box + policies + SS calculator
```

No test suite, linter, or CI is configured. Run every script from the repo root (they use relative paths like `data/demand.csv`); verify changes by running `analysis.py` and diffing its JSON stdout and the regenerated SVGs.

## Architecture

- `analysis.py` — core and single source of truth: `classify()` (ABC by cumulative annual-value share 0.80/0.95; XYZ by coefficient of variation) and `service_stress_test()`, plus the `chart_*()` builders; `main()` writes `charts/*.svg` + `data/classification.csv` and prints a JSON summary.
- `app.py` — Streamlit UI; imports `classify` and `XYZ_THRESHOLDS` from `analysis`. A `POLICY` dict maps each of the 9 (ABC×XYZ) cells to a recommendation.
- `generate_data.py` — seeded (`np.random.default_rng(7)`) synthetic generator; four demand patterns (smooth/erratic/intermittent/lumpy) -> `data/demand.csv`.
- `data/` (demand.csv input, classification.csv output), `charts/` (committed SVGs).

## Conventions

- Never re-implement segmentation — import it from `analysis`. Thresholds are explicit module constants (`XYZ_THRESHOLDS = (0.5, 1.0)`, `Z95 = 1.6449`, ABC cuts 0.80/0.95); reuse them, don't inline literals.
- No scipy by design: the inverse normal is a bisection over `math.erf` (`z_for`). Keep dependencies to the four in `requirements.txt`.
- Every module opens with `from __future__ import annotations`, a docstring, and type-hinted functions.
- Input CSV schema: `sku, month, qty` required; `unit_price` optional (defaults to 1.0 → ABC ranks by volume); `pattern` optional. Annual value = `total_qty * unit_price / 3.0` (36 months → yearly).
- Charts share one matplotlib `rcParams` palette of named color constants (`BLUE`/`AQUA`/`YELLOW`/`INK`/`SURFACE`…) with `svg.fonttype="none"`, saved as SVG into `charts/`.
- Preserve the cycle-service-vs-fill-rate distinction; `app.py` warns when the normal safety-stock formula is applied to Z-class SKUs. Update `README.md` and `README.tr.md` together.
