"""AquaTwin simulation engine: daily FAO-56 water balance, salinity leaching, source allocation,
cost / energy / CO2, aquifer outlook, Monte-Carlo risk and a constrained optimiser.
All inputs are illustrative defaults unless the user calibrates them."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

CROPS = json.loads((Path(__file__).parent.parent / "data/crops.json").read_text())
METHODS = {"Drip": 85, "Bubbler": 75, "Sprinkler": 70, "Flood": 55}      # illustrative efficiency %
MONTH_ET0 = [3.0, 3.9, 5.1, 6.7, 8.3, 9.0, 8.6, 8.1, 6.9, 5.3, 3.8, 2.9]   # mm/day, arid Gulf climatology (illustrative)
MONTH_RAIN = [10, 15, 14, 7, 1, 0, 0, 0, 0, 1, 4, 11]                    # mm/month, illustrative
RAIN_EFF = 0.5                                                            # fraction of rain that is effective
CLIMATES = {"Typical year": (1.0, 0.0), "Hot year (+8% ET₀)": (1.08, 0.0),
            "Heatwave summer (+15% Jun–Aug)": (1.0, 0.15), "Cool year (−6% ET₀)": (0.94, 0.0)}
SRC = ("groundwater", "recycled", "desal", "other")
SHORT = dict(groundwater="gw", recycled="rec", desal="des", other="oth")
POOL = 2500.0  # m3 in an Olympic pool

DEFAULTS = dict(name="Demo Date Farm", location="Al Dhafra, UAE", area=10.0, crop="Date palm", trees=1500,
    method="Bubbler", days=365, start_month=1, climate="Typical year", monthly=True, et0=7.0, rain=0.0,
    eff=75, base_share=0, eff_new=85, share=30, recycled=150.0, desal=100.0, other=0.0,
    min_eff=70, max_eff=90, max_share=50, target_cut=40,
    leach=True, ecw_gw=3.5, ecw_rec=1.5, ecw_des=0.4, ecw_oth=1.0,
    price_gw=0.35, price_rec=0.6, price_des=3.5, price_oth=1.5,
    kwh_gw=0.8, kwh_rec=0.5, kwh_des=3.5, kwh_oth=1.0, grid_co2=0.4, capex10=4000.0, life=10,
    aq_area=4.0, aq_sy=0.10, aq_recharge=400000.0, aq_neigh=1200000.0, aq_depth=55.0, aq_limit=100.0)

def climate(f):
    """Daily ET0 (mm), effective rain (mm) and dates for the simulation window."""
    n = int(f["days"])
    d = pd.date_range(pd.Timestamp(2027, int(f["start_month"]), 1), periods=n)
    m = d.month.values
    if f["monthly"]:
        mid = np.array([15.5 + 30.4 * i for i in range(12)])
        et0 = np.interp(d.dayofyear.values, np.concatenate([mid - 365, mid, mid + 365]), np.tile(MONTH_ET0, 3))
        rain = np.array(MONTH_RAIN)[m - 1] / d.days_in_month.values * RAIN_EFF
    else:
        et0, rain = np.full(n, float(f["et0"])), np.full(n, float(f["rain"]))
    a, extra = CLIMATES[f["climate"]]
    return d, et0 * a * (1 + extra * np.isin(m, (6, 7, 8))), rain

def kc_curve(crop, n):
    c = CROPS[crop]
    if not c["annual"]:
        return np.full(n, float(c["kc"][1]))
    return np.interp(np.linspace(0, 1, n), [0, .3, .7, 1], [c["kc"][0], c["kc"][1], c["kc"][1], c["kc"][2]])

def demand(area, et0, kc, rain, eff, days=1):
    """Transparent single-value FAO-56 chain (used by the method inspector and tests)."""
    if min(area, et0, kc, rain, days) < 0:
        raise ValueError("Area, ET0, Kc, rainfall and days cannot be negative.")
    if not 0 < eff <= 100:
        raise ValueError("Irrigation efficiency must be above 0% and at most 100%.")
    etc = et0 * kc
    net = max(etc - rain, 0.0)
    gross = net / (eff / 100)
    daily = gross * area * 10  # 1 mm over 1 ha = 10 m3
    return dict(etc=etc, net=net, gross=gross, daily=daily, monthly=daily * 30, season=daily * days)

def _allocate(daily, share, f):
    supply = {k: float(f[k]) for k in ("recycled", "desal", "other")}
    if min(supply.values()) < 0 or not 0 <= share <= 100:
        raise ValueError("Supplies must be non-negative and share between 0 and 100.")
    left = np.minimum(daily * share / 100, sum(supply.values()))
    out = {}
    for k in sorted(supply, key=lambda k: f["price_" + SHORT[k]]):   # cheapest alternative first
        out[k] = np.minimum(left, supply[k])
        left = left - out[k]
    out["groundwater"] = np.maximum(daily - sum(out.values()), 0.0)
    return out

def run(f, eff=None, share=None, **over):
    """Daily simulation. Returns summary dict with the daily DataFrame under 'df'."""
    f = {**f, **over}
    eff = f["eff"] if eff is None else eff
    share = f["base_share"] if share is None else share
    if f["area"] <= 0 or f["days"] < 1 or not 0 < eff <= 100:
        raise ValueError("Area must be positive, days at least 1, and efficiency in (0, 100].")
    if not 0 <= share <= 100:
        raise ValueError("Alternative share must be between 0 and 100.")
    d, et0, rain = climate(f)
    kc = kc_curve(f["crop"], len(d))
    etc = et0 * kc
    net = np.maximum(etc - rain, 0.0)
    ece = CROPS[f["crop"]]["ece"]
    ecw = np.full(len(d), float(f["ecw_gw"]))
    for _ in range(8):   # salinity <-> demand feedback: blended EC sets leaching, leaching sets demand
        room = 5 * ece - ecw
        lr = np.where(room > 0.05, ecw / np.maximum(room, 0.05), 0.4).clip(0, 0.4) if f["leach"] else np.zeros(len(d))
        daily = net / (eff / 100) / (1 - lr) * f["area"] * 10
        a = _allocate(daily, share, f)
        ec = {"groundwater": f["ecw_gw"], "recycled": f["ecw_rec"], "desal": f["ecw_des"], "other": f["ecw_oth"]}
        ecw = np.where(daily > 0, sum(a[k] * ec[k] for k in SRC) / np.where(daily > 0, daily, 1), f["ecw_gw"])
    df = pd.DataFrame({"et0": et0, "kc": kc, "etc": etc, "rain": rain, "net": net, "leach": lr, "ecw": ecw,
                       "demand": daily, **a}, index=d)
    df["cost"] = sum(df[k] * f["price_" + SHORT[k]] for k in SRC)
    df["kwh"] = sum(df[k] * f["kwh_" + SHORT[k]] for k in SRC)
    df["co2"] = df["kwh"] * f["grid_co2"] / 1000  # tonnes
    t = df[["demand", *SRC, "cost", "kwh", "co2"]].sum()
    return dict(df=df, eff=eff, share=share, **t.to_dict(), alt=t["recycled"] + t["desal"] + t["other"],
                crop_demand=float((net * f["area"] * 10).sum()), lr=float(lr.mean()), ecw=float(ecw.mean()),
                gw_pct=100 * t["groundwater"] / t["demand"] if t["demand"] else 0.0,
                per_year=365 / len(d), per_tree=1000 * t["demand"] / len(d) / max(f["trees"], 1))

def capex(f, eff):
    return max(eff - f["eff"], 0) / 10 * f["capex10"] * f["area"]

def default_scenarios(f):
    s = lambda e, sh: dict(eff=e, share=sh)
    return {"Baseline": s(f["eff"], f["base_share"]), "Improved efficiency": s(f["eff_new"], f["base_share"]),
            "Alternative water": s(f["eff"], f["share"]), "Combined strategy": s(f["eff_new"], f["share"])}

def compare(f, scenarios):
    base = run(f)
    rows = {}
    for name, s in scenarios.items():
        r = run(f, **s)
        r["saved"] = base["groundwater"] - r["groundwater"]
        r["saved_pct"] = 100 * r["saved"] / base["groundwater"] if base["groundwater"] else 0.0
        r["cost_delta"] = (r["cost"] - base["cost"]) * r["per_year"]          # AED per year
        r["capex"] = capex(f, s["eff"])
        r["co2_delta"] = (r["co2"] - base["co2"]) * r["per_year"]
        gain = -r["cost_delta"]
        r["payback"] = r["capex"] / gain if gain > 0 and r["capex"] > 0 else (0.0 if r["capex"] == 0 else np.inf)
        rows[name] = r
    return rows

def optimise(f):
    """Grid search over efficiency x alternative share: cheapest annualised plan that meets the groundwater target."""
    if not 0 < f["min_eff"] <= f["max_eff"] <= 100:
        raise ValueError("Efficiency bounds must satisfy 0 < minimum <= maximum <= 100.")
    base, recs = run(f), []
    for eff in sorted({*range(int(f["min_eff"]), int(f["max_eff"]) + 1, 5), int(f["max_eff"])}):
        for share in range(0, int(f["max_share"]) + 1, 2):
            r = run(f, eff=eff, share=share)
            cut = 100 * (1 - r["groundwater"] / base["groundwater"]) if base["groundwater"] else 0.0
            total = r["cost"] * r["per_year"] + capex(f, eff) / f["life"]
            recs.append(dict(eff=eff, share=share, groundwater=r["groundwater"] * r["per_year"], cut=cut,
                             annual_cost=total, co2=r["co2"] * r["per_year"], demand=r["demand"] * r["per_year"]))
    g = pd.DataFrame(recs)
    ok = g[g["cut"] >= f["target_cut"]]
    best = ok.loc[ok["annual_cost"].idxmin()] if len(ok) else g.loc[g["cut"].idxmax()]
    return dict(best=best.to_dict(), grid=g, feasible=bool(len(ok)), base=base)

def aquifer(f, gw_per_year, years=25):
    """One-cell water-table outlook (illustrative): drawdown = net extraction / (area x specific yield)."""
    net = f["aq_neigh"] + gw_per_year - f["aq_recharge"]
    rate = max(net, 0) / (f["aq_area"] * 1e6 * f["aq_sy"])
    t = np.arange(years + 1)
    depth = f["aq_depth"] + rate * t
    left = max(f["aq_limit"] - f["aq_depth"], 0.0) / rate if rate > 0 else np.inf
    return t, depth, rate, left

def monte_carlo(f, eff, share, n=600, seed=7):
    """Season groundwater under uncertainty in ET0 (±10%), Kc (±8%) and real efficiency (±4 pts).
    Uses the same daily leaching and per-day supply caps as run(), so its median matches the deterministic run."""
    r = run(f, eff=eff, share=share)
    df, rng = r["df"], np.random.default_rng(seed)
    m_et, m_kc = rng.normal(1, .10, n).clip(.6), rng.normal(1, .08, n).clip(.6)
    e = rng.normal(eff, 4, n).clip(30, 100) / 100
    net = np.maximum(df["etc"].values[None, :] * (m_et * m_kc)[:, None] - df["rain"].values[None, :], 0)
    daily = net / e[:, None] / (1 - df["leach"].values[None, :]) * f["area"] * 10
    cap = f["recycled"] + f["desal"] + f["other"]
    alt = np.minimum(daily * share / 100, cap)
    return np.maximum(daily - alt, 0).sum(1)


def cached(fn):
    """Cache heavy pure functions on the farm dict (imported lazily so the engine stays Streamlit-free)."""
    try:
        import streamlit as st
        return st.cache_data(show_spinner=False, max_entries=32)(fn)
    except Exception:
        return fn

optimise_cached = cached(optimise)
monte_carlo_cached = cached(monte_carlo)
