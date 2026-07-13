# ABC-XYZ Inventory — ABC is not a plan

![Python](https://img.shields.io/badge/python-3.10+-blue) ![License](https://img.shields.io/badge/license-MIT-green)

🇹🇷 Türkçesi: [README.tr.md](README.tr.md)

> Everyone runs the ABC analysis. The planning decisions live in the letter most teams never compute: **XYZ, the variability axis.**
> And the textbook safety-stock formula? Set stock at μ + 1.64σ everywhere and stable (X) items deliver a **99.5%** fill rate — while volatile (Z) items deliver **82.7%**, with the cycle-service metric (**93.4%**) politely hiding the damage.

Value tells you where the money is. Variability tells you whether forecasting, buffering or restructuring is the right tool. This project classifies a portfolio on both axes, stress-tests the standard safety-stock formula against each class, and ships a Streamlit planner that does the same for your data — with a policy recommendation for every cell.

## The two axes

![ABC-XYZ scatter](charts/abc_xyz_scatter.svg)

The classic Pareto is the easy half — in this portfolio, 15 SKUs (31%) carry 80% of the value:

![Pareto curve](charts/pareto_curve.svg)

## The 9-box and what to do in each cell

| | **X** (CV < 0.5) | **Y** (0.5 ≤ CV < 1.0) | **Z** (CV ≥ 1.0) |
|---|---|---|---|
| **A** | 14 SKUs · 76.5% of value — *forecast tightly, automate, low buffer* | 1 · 3.2% — *forecast + healthy buffer* | 0 · 0% — *when it exists: don't chase forecasts; buffer or make-to-order* |
| **B** | 9 · 13.6% — *min-max rules, little attention* | 0 · 0% | 2 · 1.7% — *buffer or longer promise dates* |
| **C** | 3 · 1.0% — *full autopilot* | 4 · 0.8% — *simple rules* | 15 · 3.2% — *rationalize: kill, consolidate, on-demand* |

Two honest notes: this synthetic portfolio has an empty A-Z cell — real portfolios are rarely so kind, and A-Z is where planning careers are made. And the C-Z corner (15 SKUs, 3.2% of value) is where planner hours go to die: the correct policy there is *less* management, not better forecasts.

## The safety-stock formula, stress-tested

The standard formula (SS = z·σ·√LT) assumes demand is roughly normal. On volatile SKUs it isn't — so I set stock at the "95%" level for every SKU and measured what that policy would have actually delivered across 36 months:

![Service promise vs delivery](charts/service_promise_vs_delivery.svg)

Cycle service (months without stockout) *looks* close to target even on Z items — because zero-demand months pass for free. **Fill rate** — the share of units actually served — tells the truth: 82.7% on the volatile class. If your contracts speak fill rate and your formula speaks cycle service, this gap is a penalty clause waiting to be discovered.

**Service targets are pricing decisions, not slogans.** Each extra "nine" costs disproportionately more stock:

![Cost of nines](charts/cost_of_nines.svg)

## Run it on your portfolio

```bash
pip install -r requirements.txt
python generate_data.py     # regenerate the synthetic dataset (seeded)
python analysis.py          # recompute the classification, stress test and charts
streamlit run app.py        # interactive: upload your CSV, get the 9-box + policies + SS calculator
```

The app expects monthly rows: `sku, month, qty` (optional `unit_price` — without it, ABC ranks by volume). It flags Z-class SKUs when you use the normal-formula calculator on them, because that's exactly where the formula misleads.

## About the data

**Fully synthetic**, seeded generator included — the same 48-SKU portfolio used in my [forecast-accuracy-lab](https://github.com/gulmezeren2-byte/forecast-accuracy-lab), so the two studies compose: the SKUs that are hardest to forecast there are the ones the safety-stock formula fails here. That is not a coincidence; it is the same variability, attacked with the wrong tool twice.

## Method notes

- **CV thresholds (0.5 / 1.0) are conventions, not laws.** Segment boundaries should follow your portfolio's natural breaks; the code makes them explicit constants for a reason.
- **Cycle service and fill rate answer different questions.** Contracts usually mean fill rate. Dashboards usually show cycle service. Align them before someone else does it for you.
- **The 9-box is a resource-allocation map.** Its output is not "a classification" — it is planner hours moved from C-Z to A-X/A-Z, and buffer money moved to where variability actually lives.

## Roadmap

- [ ] Fill-rate-targeted safety stock (base-stock optimization) for Y/Z items
- [ ] Slow-mover / dead-stock detector with rationalization shortlist
- [ ] Power BI 9-box template
- [ ] Türkçe rapor şablonu

## 🇹🇷 Türkçe özet

ABC analizini herkes yapar; planlama kararları çoğu ekibin hiç hesaplamadığı eksende yaşar: talep oynaklığı (XYZ). Bu çalışma 48 ürünlük bir portföyü iki eksende sınıflandırıyor, ders kitabındaki emniyet stoku formülünü her sınıfta strese sokuyor (%95 vaadi, oynak ürünlerde %82,7 dolum oranına düşüyor) ve her hücre için politika önerisi veren bir Streamlit aracı içeriyor. Veri tamamen sentetiktir.

## About

Designed and built by **[Eren Gülmez](https://www.linkedin.com/in/erengulmez)** — industrial engineer, İstanbul. Third entry in my *measurement honesty* series: [otif-analytics](https://github.com/gulmezeren2-byte/otif-analytics) → [forecast-accuracy-lab](https://github.com/gulmezeren2-byte/forecast-accuracy-lab) → this. Metrics should describe reality, not decorate slides.

Part of an open industrial-engineering toolkit → **[awesome-industrial-engineering](https://github.com/gulmezeren2-byte/awesome-industrial-engineering)**

## License

[MIT](LICENSE)
