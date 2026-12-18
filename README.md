# AquaTwin 💧
**A digital twin for agricultural water decisions in Al Dhafra, UAE.** Model a farm, then test efficiency upgrades, recycled/desalinated water and climate stress, and see groundwater, cost, carbon and aquifer outcomes before spending anything.

## Run (Python 3.11+)
    pip install -r requirements.txt   # Streamlit 1.50 or newer
    streamlit run app.py
    python -m pytest

## What's inside
| Page | What it does |
|---|---|
| Command Center | Headline savings, KPIs, daily supply by source, aquifer outlook, auto-written insights |
| Live Twin | Animated season: water particles flow from each source to the orchard, with running groundwater saved |
| Scenario Lab | Compare strategies on groundwater, cost, CO₂, capex and payback; build custom scenarios |
| Optimiser | Grid search of efficiency × alternative share; cheapest plan meeting your groundwater target |
| Risk Lab | 600-run Monte-Carlo, licence-breach probability, four climate stress tests |
| Reports & Data | Executive HTML report, daily CSV, optimiser CSV, reloadable JSON project |
| Method | Formulas, a day-by-day calculation inspector, assumptions and limits |

## Method
Daily FAO-56 balance: ETc = ET0·Kc; NIR = max(ETc − Pe, 0); GIR = NIR / (Ei·(1 − LR)); V = 10·A·GIR.
Leaching requirement (FAO-29) LR = ECw / (5·ECe − ECw) uses the *blended* water salinity, solved iteratively, so mixing in desalinated water lowers demand.
Alternatives fill cheapest-first up to their supply caps; the remainder is groundwater, so no demand is dropped.
Seasonal ET0 uses an interpolated monthly climatology; annual crops use staged Kc.
Aquifer outlook is a one-cell model (net extraction / area·specific yield).

## Honest limits
All climate, price, salinity, supply and aquifer values are **illustrative defaults** (editable in the sidebar), not live data. No yield response to salinity, soil storage, pumping-lift energy, brine or water-rights modelling. No trained ML model. Calibrate with measured ET0, flow meters and water-quality tests before real decisions.

## Structure
`app.py` pages · `core/engine.py` all calculations · `ui/` design system, animated twin, report · `assets/` logos and icon · `data/crops.json` Kc and salinity thresholds · `.streamlit/config.toml` theme · `tests/`
