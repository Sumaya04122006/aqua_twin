<p align="center">
  <img src="assets/logo_horizontal.png" alt="AquaTwin" width="420">
</p>

<p align="center">
  <b>A digital twin for agricultural water decisions in Al Dhafra, UAE.</b><br>
  Test efficiency upgrades, recycled and desalinated water, and climate stress,<br>
  and see groundwater, cost, carbon and aquifer outcomes before spending anything.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-174C53?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/streamlit-1.50%2B-55BFC0?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/method-FAO--56%20%2F%20FAO--29-D49B58" alt="FAO-56 / FAO-29">
  <img src="https://img.shields.io/badge/tests-pytest-174C53?logo=pytest&logoColor=white" alt="pytest">
  <img src="https://img.shields.io/badge/data-illustrative%20defaults-A69B87" alt="Illustrative data">
</p>

---

## Contents

[Quick start](#quick-start) · [Pages](#pages) · [Use the engine from Python](#use-the-engine-from-python) · [How the model works](#how-the-model-works) · [Inputs](#inputs) · [Project files](#project-files) · [Add a crop](#add-a-crop) · [Testing](#testing) · [Deploy](#deploy) · [Limits](#honest-limits) · [Structure](#project-structure)

---

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/Sumaya04122006/aqua_twin.git
cd aqua_twin

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

<details>
<summary><b>Run the tests</b></summary>

```bash
python -m pytest -q
```

This runs engine unit tests and Streamlit `AppTest` tests that open every page.
</details>

---

## Pages

| Page | What you can do |
|---|---|
| **Command Center** | Headline savings, 8 KPIs, daily supply by source, aquifer outlook, auto-written insights |
| **Live Twin** | Animated season with play/pause, speed control, a day scrubber and a baseline/strategy toggle |
| **Scenario Lab** | Compare strategies on groundwater, cost, CO₂, capex and payback; save, delete and restore custom scenarios; export CSV |
| **Optimiser** | Grid search of efficiency × alternative share for the cheapest plan that meets your groundwater target |
| **Risk Lab** | 600-run Monte-Carlo, licence-breach probability, four climate stress tests |
| **Reports & Data** | Executive HTML report, daily CSV, optimiser CSV, reloadable JSON project |
| **Method** | Formulas and a day-by-day calculation inspector |

---

## Use the engine from Python

`core/engine.py` has no UI code, so you can use it in notebooks and scripts.

```python
from core import engine as E

farm = {**E.DEFAULTS, "area": 25.0, "crop": "Citrus", "method": "Drip", "eff": 85}
```

### Run one simulation

```python
r = E.run(farm)                       # daily simulation, 365 days
print(r["demand"], r["groundwater"])  # m³ over the window
print(r["gw_pct"], r["cost"], r["co2"])
r["df"].head()                        # daily DataFrame: et0, kc, etc, demand, per-source m³, cost, kwh
```

Override any input for a single run:

```python
r = E.run(farm, eff=90, share=40, climate="Hot year (+8% ET₀)")
```

### Compare strategies

```python
rows = E.compare(farm, E.default_scenarios(farm))
for name, x in rows.items():
    print(f"{name:20s} saved {x['saved_pct']:5.1f}%  Δcost {x['cost_delta']:+,.0f} AED/yr  payback {x['payback']:.1f} yrs")
```

Add your own:

```python
rows = E.compare(farm, {"Baseline": dict(eff=75, share=0),
                        "Drip + 25% recycled": dict(eff=90, share=25)})
```

### Find the cheapest plan that meets a target

```python
o = E.optimise({**farm, "target_cut": 40})
print(o["feasible"], o["best"])   # eff, share, cut, annual_cost, co2
o["grid"].sort_values("annual_cost").head()
```

### Aquifer outlook

```python
years, depth, decline_m_per_yr, years_to_limit = E.aquifer(farm, gw_per_year=r["groundwater"])
```

### Risk

```python
import numpy as np
samples = E.monte_carlo(farm, eff=90, share=40)   # 600 simulated seasons, m³ groundwater
print(np.percentile(samples, [10, 50, 90]))
```

### Check one FAO-56 chain by hand

```python
E.demand(area=10, et0=7, kc=0.95, rain=0, eff=75, days=180)
# {'etc': 6.65, 'net': 6.65, 'gross': 8.87, 'daily': 886.7, ...}
```

---

## How the model works

```text
ETc = ET0 · Kc                          crop evapotranspiration (mm/day)
NIR = max(ETc − Pe, 0)                  net irrigation requirement
LR  = ECw / (5·ECe − ECw)               leaching requirement, FAO-29
GIR = NIR / (Ei · (1 − LR))             gross irrigation requirement
V   = 10 · A · GIR                      m³/day  (1 mm over 1 ha = 10 m³)
```

- **Blended salinity:** `ECw` is the volume-weighted EC of the water mix, solved iteratively. Fresher blends lower the leaching requirement and so lower demand.
- **Allocation:** alternative sources fill cheapest-first up to their daily caps. Groundwater covers the rest, so demand is never dropped.
- **Aquifer:** a one-cell model, `drawdown = net extraction / (area · specific yield)`.
- **Monte-Carlo:** perturbs ET₀ (σ 10%), Kc (σ 8%) and field efficiency (σ 4 pts) with the same daily logic as the deterministic run, so the medians agree.

<details>
<summary><b>Optimiser objective</b></summary>

For each efficiency in `[min_eff, max_eff]` (step 5) and each alternative share in `[0, max_share]` (step 2):

```text
annual_cost = water cost per year + capex(eff) / equipment_life
capex(eff)  = max(eff − current_eff, 0) / 10 · capex_per_10pts · area
```

It keeps plans whose groundwater cut is at least `target_cut` and returns the one with the lowest `annual_cost`. If none qualify it returns the plan with the largest cut and marks `feasible = False`.
</details>

---

## Inputs

Everything is editable in the sidebar. Defaults live in `E.DEFAULTS`.

<details>
<summary><b>All input groups</b></summary>

| Group | Fields |
|---|---|
| Farm | name, location, area (ha), crop, plant units, irrigation method, current efficiency |
| Simulation | climate year, start month, days (30–365), monthly Al Dhafra climate or manual ET₀ and rain |
| Strategy | improved efficiency, alternative share in strategy, alternative share today |
| Supplies | recycled, desalinated, other (m³/day caps) |
| Salinity | leaching on/off, EC of each source (dS/m) |
| Economics | AED/m³ and kWh/m³ per source, grid CO₂ (kg/kWh), upgrade cost per +10 pts, equipment life |
| Aquifer | cell area, specific yield, recharge, neighbour extraction, depth now, pump limit |
| Optimiser | min and max efficiency, max alternative share, groundwater cut target |

Climate years: `Typical year`, `Hot year (+8% ET₀)`, `Heatwave summer (+15% Jun–Aug)`, `Cool year (−6% ET₀)`.
</details>

---

## Project files

Reports & Data → **Project file (JSON)** saves your inputs and custom scenarios. Upload it later to restore everything.

```json
{
  "farm": { "name": "Demo Date Farm", "area": 10.0, "crop": "Date palm", "eff": 75, "eff_new": 85, "share": 30 },
  "saved": { "Drip + 25% recycled": { "eff": 90, "share": 25 } }
}
```

Loaded files are validated: unknown crops, out-of-range values and malformed scenarios are rejected with a message instead of crashing the app.

---

## Add a crop

Edit `data/crops.json`. `kc` is `[initial, mid, late]`; perennials use the middle value.

```json
"Pomegranate": {
  "kc": [0.55, 0.75, 0.65],
  "annual": false,
  "ece": 2.0,
  "note": "Source for Kc and salinity threshold"
}
```

It appears in the Crop dropdown automatically. Cite your source in `note`.

---

## Testing

| Test | Checks |
|---|---|
| `test_fao56_chain_matches_daily_sim` | hand calculation equals the daily simulation |
| `test_mass_balance_and_supply_caps` | sources always sum to demand; caps are respected |
| `test_leaching_and_desal_blending` | desalinated water lowers leaching and demand |
| `test_optimiser_meets_target_cheaply` | the chosen plan is the cheapest feasible one |
| `test_monte_carlo_median_matches_deterministic_run` | risk and daily engine agree within 5% |
| `test_every_page_renders_and_state_persists` | all pages render without exceptions |
| `test_page_only_controls_keep_their_value_across_pages` | settings survive navigation |
| `test_deleting_every_scenario_does_not_crash` | edge cases in the Scenario Lab |

---

## Deploy

<details>
<summary><b>Streamlit Community Cloud (free)</b></summary>

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and choose **New app**.
3. Select `Sumaya04122006/aqua_twin`, branch `main`, main file `app.py`.
4. Deploy. `requirements.txt` is picked up automatically.
</details>

<details>
<summary><b>Docker</b></summary>

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```

```bash
docker build -t aquatwin . && docker run -p 8501:8501 aquatwin
```
</details>

---

## Honest limits

All climate, price, salinity, supply and aquifer values are **illustrative defaults**, not live data. Not modelled: yield response to salinity, soil moisture storage, pumping-lift energy, brine disposal and water rights. Annual crops stretch their Kc curve across the simulated window. There is no trained ML model. **Calibrate with measured ET₀, flow meters and water-quality tests before any real decision.**

---

## Project structure

```text
aqua_twin/
├── app.py                  Streamlit pages and navigation
├── core/
│   └── engine.py           All calculations, no UI code
├── ui/
│   ├── theme.py            Design system and chart styling
│   ├── twin.html           Animated live twin
│   └── report.py           Executive HTML report
├── data/crops.json         Kc and salinity thresholds
├── assets/                 Logos and icon
├── .streamlit/config.toml  Theme
├── tests/                  Engine and app tests
└── requirements.txt
```

## References

- FAO Irrigation and Drainage Paper 56: *Crop evapotranspiration*
- FAO Irrigation and Drainage Paper 29: *Water quality for agriculture* (Ayers & Westcot)

## Author

**Sumaya** · [GitHub](https://github.com/Sumaya04122006)
