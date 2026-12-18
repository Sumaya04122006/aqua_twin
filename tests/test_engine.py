import numpy as np
import pytest
from core import engine as E

F = {**E.DEFAULTS, "monthly": False, "leach": False}

def test_fao56_chain_matches_daily_sim():
    r = E.demand(10, 7, .95, 0, 75, 180)
    assert r["etc"] == pytest.approx(6.65) and r["daily"] == pytest.approx(6.65 / .75 * 100)
    s = E.run(F)
    assert s["df"]["demand"].iloc[0] == pytest.approx(r["daily"]) and s["demand"] == pytest.approx(r["daily"] * 365)

def test_bounds():
    assert E.run({**F, "et0": 3, "rain": 5})["demand"] == 0
    for eff in (0, 101):
        with pytest.raises(ValueError):
            E.run(F, eff=eff)

def test_mass_balance_and_supply_caps():
    for sh in (0, 30, 100):
        r = E.run(E.DEFAULTS, share=sh)
        df = r["df"]
        assert np.allclose(df[list(E.SRC)].sum(axis=1), df["demand"])
        assert df["recycled"].max() <= 150 + 1e-9 and df["desal"].max() <= 100 + 1e-9

def test_climate_is_seasonal_and_stress_ordering():
    df = E.run(E.DEFAULTS)["df"]
    assert df.loc["2027-06", "et0"].mean() > 2.5 * df.loc["2027-01", "et0"].mean()
    assert E.run({**E.DEFAULTS, "climate": "Hot year (+8% ET₀)"})["demand"] > E.run(E.DEFAULTS)["demand"]

def test_leaching_and_desal_blending():
    assert E.run(E.DEFAULTS)["demand"] > E.run({**E.DEFAULTS, "leach": False})["demand"]
    assert E.run(E.DEFAULTS, share=50)["lr"] < E.run(E.DEFAULTS, share=0)["lr"]   # fresher blend, less leaching

def test_scenarios_and_tradeoff():
    r = E.compare(E.DEFAULTS, E.default_scenarios(E.DEFAULTS))
    assert r["Improved efficiency"]["demand"] < r["Baseline"]["demand"]
    assert r["Combined strategy"]["groundwater"] == min(x["groundwater"] for x in r.values())
    assert r["Alternative water"]["cost_delta"] > 0 > r["Improved efficiency"]["cost_delta"]

def test_optimiser_meets_target_cheaply():
    o = E.optimise({**E.DEFAULTS, "target_cut": 30})
    assert o["feasible"] and o["best"]["cut"] >= 30
    ok = o["grid"][o["grid"]["cut"] >= 30]
    assert o["best"]["annual_cost"] == pytest.approx(ok["annual_cost"].min())
    assert not E.optimise({**E.DEFAULTS, "target_cut": 90})["feasible"]

def test_aquifer_and_monte_carlo():
    _, _, r0, y0 = E.aquifer(E.DEFAULTS, 400000)
    _, _, r1, y1 = E.aquifer(E.DEFAULTS, 200000)
    assert r1 < r0 and y1 > y0
    a, b = E.monte_carlo(E.DEFAULTS, 75, 0), E.monte_carlo(E.DEFAULTS, 90, 40)
    assert np.median(b) < np.median(a) and a.std() > 0


def test_monte_carlo_median_matches_deterministic_run():
    for eff, sh in ((75, 0), (90, 40)):
        det = E.run(E.DEFAULTS, eff=eff, share=sh)["groundwater"]
        assert np.median(E.monte_carlo(E.DEFAULTS, eff, sh)) == pytest.approx(det, rel=0.05)


def test_aquifer_already_past_limit_gives_zero_not_negative():
    _, _, _, left = E.aquifer({**E.DEFAULTS, "aq_depth": 120.0}, 400000)
    assert left == 0


def test_invalid_area_and_share_rejected():
    for kw in ({"area": 0}, {"area": -1}):
        with pytest.raises(ValueError):
            E.run({**F, **kw})
    with pytest.raises(ValueError):
        E.run(F, share=120)


def test_report_builds_and_escapes():
    from ui import report
    f = {**E.DEFAULTS, "name": "<script>x</script>"}
    rows = E.compare(f, E.default_scenarios(f))
    o = E.optimise(f)
    out = report.build(f, rows["Baseline"], rows, o["best"], 12.0)
    assert "<script>x</script>" not in out and "&lt;script&gt;" in out
