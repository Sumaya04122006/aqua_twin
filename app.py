import base64
import html
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from core import engine as E
from ui import report, theme as T


# ============================================================
# PAGE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).parent
ASSETS = BASE_DIR / "assets"
ICON = ASSETS / "aquatwin_icon.png"
LOGO_WIDE = ASSETS / "logo_horizontal.png"

st.set_page_config(
    page_title="AquaTwin · Agricultural Water Digital Twin",
    page_icon=str(ICON) if ICON.exists() else "💧",
    layout="wide",
)

# Apply the AquaTwin theme
T.inject()


ss = st.session_state

# Initialise session state
for k, v in E.DEFAULTS.items():
    ss[k] = ss.get(k, v)

ss.setdefault("saved", {})
ss.setdefault("removed", [])
ss.setdefault("licence", 80)

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

# Bounds of every bounded input, used to validate loaded projects
BOUNDS = dict(area=(0.1, 1e6), trees=(0, 1e7), eff=(30, 100), eff_new=(30, 100), share=(0, 100),
              base_share=(0, 100), days=(30, 365), start_month=(1, 12), min_eff=(30, 100),
              max_eff=(30, 100), max_share=(0, 100), target_cut=(0, 90), life=(1, 40),
              aq_sy=(0.01, 0.4), aq_area=(0.1, 1e6))


def persist(kind, label, key, *args, **kw):
    """Widget that survives page changes.

    Streamlit deletes the state of a widget that is not drawn on the current page,
    so page-only controls keep their value in a plain session key and a widget key "w_<key>"."""
    wk = "w_" + key
    if wk not in ss:
        ss[wk] = ss[key]
    return getattr(st, kind)(label, *args, key=wk, on_change=lambda: ss.__setitem__(key, ss[wk]), **kw)


# ============================================================
# CORE HELPERS
# ============================================================

def farm():
    return {k: ss[k] for k in E.DEFAULTS}


def num(label, key, lo=0.0, hi=None, step=1.0, help=None):
    kind = type(E.DEFAULTS[key])

    st.number_input(
        label,
        kind(lo),
        None if hi is None else kind(hi),
        step=kind(step),
        key=key,
        help=help,
    )


def reset_all():
    for k in list(ss.keys()):
        del ss[k]


def sidebar():
    sb = st.sidebar

    # Logo / branding
    if LOGO_WIDE.exists():
        b64 = base64.b64encode(LOGO_WIDE.read_bytes()).decode()
        sb.markdown(
            f'<div class="brandcard"><img alt="AquaTwin" src="data:image/png;base64,{b64}"></div>'
            '<div class="tag">Agricultural water digital twin</div>',
            unsafe_allow_html=True,
        )
    else:
        sb.markdown(
            """
            <div class="brand">
                <div class="logo">💧</div>
                <div>
                    <b>AquaTwin</b>
                    <small>Agricultural water digital twin</small>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    sb.markdown("---")

    page = sb.radio(
        "Navigation",
        list(PAGES),
        key="page",
        label_visibility="collapsed",
    )

    with sb:
        st.markdown(
            '<div class="sec">Farm profile</div>',
            unsafe_allow_html=True,
        )

        st.text_input("Farm name", key="name")
        st.text_input("Location", key="location")

        num("Area (ha)", "area", 0.1, step=1.0)

        st.selectbox(
            "Crop",
            list(E.CROPS),
            key="crop",
        )

        num("Trees / plant units", "trees", 0, step=50)

        st.selectbox(
            "Irrigation method",
            list(E.METHODS),
            key="method",
            on_change=lambda: ss.update(eff=E.METHODS[ss.method]),
        )

        st.slider(
            "Current efficiency (%)",
            30,
            100,
            key="eff",
        )

        st.markdown(
            '<div class="sec">Simulation</div>',
            unsafe_allow_html=True,
        )

        st.selectbox(
            "Climate year",
            list(E.CLIMATES),
            key="climate",
        )

        a, b = st.columns(2)

        a.selectbox(
            "Start",
            range(1, 13),
            key="start_month",
            format_func=lambda m: MONTHS[m - 1],
        )

        with b:
            num("Days", "days", 30, 365, 30)

        st.toggle(
            "Al Dhafra monthly climate",
            key="monthly",
        )

        st.number_input("ET₀ (mm/day)", 0.0, step=0.1, key="et0", disabled=ss.monthly,
                        help="Used only when the Al Dhafra monthly climate is switched off.")
        st.number_input("Effective rain (mm/day)", 0.0, step=0.1, key="rain", disabled=ss.monthly,
                        help="Used only when the Al Dhafra monthly climate is switched off.")

        st.markdown(
            '<div class="sec">Strategy to test</div>',
            unsafe_allow_html=True,
        )

        st.slider(
            "Improved efficiency (%)",
            30,
            100,
            key="eff_new",
        )

        st.slider(
            "Alternative water share in strategy (%)",
            0,
            100,
            key="share",
        )

        st.slider(
            "Alternative water share today (%)",
            0,
            100,
            key="base_share",
        )

        with st.expander("Water supplies (m³/day)"):
            num("Recycled", "recycled", step=10.0)
            num("Desalinated", "desal", step=10.0)
            num("Other", "other", step=10.0)

        with st.expander("Salinity & leaching"):
            st.toggle(
                "Include FAO-29 leaching requirement",
                key="leach",
            )

            for lab, k in (
                ("Groundwater", "ecw_gw"),
                ("Recycled", "ecw_rec"),
                ("Desalinated", "ecw_des"),
                ("Other", "ecw_oth"),
            ):
                num(
                    f"{lab} EC (dS/m)",
                    k,
                    step=0.1,
                )

        with st.expander("Economics & carbon"):
            for lab, k in (
                ("Groundwater", "gw"),
                ("Recycled", "rec"),
                ("Desalinated", "des"),
                ("Other", "oth"),
            ):
                num(
                    f"{lab} cost (AED/m³)",
                    "price_" + k,
                    step=0.05,
                )

            for lab, k in (
                ("Groundwater", "gw"),
                ("Desalinated", "des"),
            ):
                num(
                    f"{lab} energy (kWh/m³)",
                    "kwh_" + k,
                    step=0.1,
                )

            num(
                "Recycled energy (kWh/m³)",
                "kwh_rec",
                step=0.1,
            )

            num(
                "Other energy (kWh/m³)",
                "kwh_oth",
                step=0.1,
            )

            num(
                "Grid CO₂ (kg/kWh)",
                "grid_co2",
                step=0.05,
            )

            num(
                "Efficiency upgrade (AED/ha per +10 pts)",
                "capex10",
                step=500.0,
            )

            num(
                "Equipment life (years)",
                "life",
                1,
                40,
                1,
            )

        with st.expander("Aquifer cell (illustrative)"):
            num(
                "Cell area (km²)",
                "aq_area",
                0.1,
                step=0.5,
            )

            num(
                "Specific yield",
                "aq_sy",
                0.01,
                0.4,
                0.01,
            )

            num(
                "Natural recharge (m³/yr)",
                "aq_recharge",
                step=50000.0,
            )

            num(
                "Neighbour extraction (m³/yr)",
                "aq_neigh",
                step=100000.0,
            )

            num(
                "Water table depth now (m)",
                "aq_depth",
                step=1.0,
            )

            num(
                "Pump limit depth (m)",
                "aq_limit",
                step=5.0,
            )

        with st.expander("Optimiser limits"):
            st.slider(
                "Min efficiency (%)",
                30,
                100,
                key="min_eff",
            )

            st.slider(
                "Max efficiency (%)",
                30,
                100,
                key="max_eff",
            )

            st.slider(
                "Max alternative share (%)",
                0,
                100,
                key="max_share",
            )

        st.markdown("---")

        st.button("Reset all inputs", width="stretch", on_click=reset_all)

    return page


def scenarios_all(f):
    d = {
        k: v
        for k, v in E.default_scenarios(f).items()
        if k not in ss.removed
    }

    return {**d, **ss.saved}


def insights(f, base, rows):
    c = rows["Combined strategy"]
    imp = rows["Improved efficiency"]
    alt = rows["Alternative water"]

    out = [
        (
            "🛢️",
            f"Groundwater supplies <b>{base['gw_pct']:.0f}%</b> "
            f"of irrigation today. Leaching adds "
            f"<b>{100 * base['lr'] / (1 - base['lr']):.0f}%</b> to demand because "
            f"the water is saline (blended EC "
            f"{base['ecw']:.1f} dS/m).",
        ),
        (
            "⚙️",
            f"Upgrading efficiency from {f['eff']}% to "
            f"{f['eff_new']}% cuts demand by "
            f"<b>{(base['demand'] - imp['demand']) * base['per_year']:,.0f} "
            f"m³/yr</b>"
            +
            (
                f" and saves <b>{-imp['cost_delta']:,.0f} AED/yr</b>"
                +
                (
                    f" (payback {imp['payback']:.1f} yrs)."
                    if imp["payback"] not in (0, np.inf)
                    else "."
                )
                if imp["cost_delta"] < 0
                else "."
            ),
        ),
        (
            "♻️",
            f"Shifting {f['share']}% to alternative water cuts "
            f"groundwater by <b>{alt['saved_pct']:.0f}%</b> "
            f"but changes cost by "
            f"<b>{alt['cost_delta']:+,.0f} AED/yr</b>: "
            f"a real trade-off, not a free win.",
        ),
        (
            "🏆",
            f"Combined strategy: <b>{c['saved_pct']:.0f}%</b> "
            f"less groundwater, ≈ "
            f"<b>{c['saved'] * c['per_year'] / E.POOL:,.0f} "
            f"Olympic pools</b> a year, CO₂ "
            f"{c['co2_delta']:+,.1f} t/yr.",
        ),
    ]

    return out


# ============================================================
# COMMAND CENTER
# ============================================================

def overview(f, base, rows):
    c = rows["Combined strategy"]
    esc = html.escape

    st.markdown(
        f"""
        <div class="hero">
            <h1>{esc(str(f['name']))}</h1>
            <p>
                A live digital twin of your irrigation system.
                Test efficiency, alternative water and climate
                stress before spending a dirham.
            </p>
            <span class="chip">📍 {esc(str(f['location']))}</span>
            <span class="chip">🌴 {f['area']:g} ha {esc(f['crop'])}</span>
            <span class="chip">🌡️ {esc(f['climate'])}</span>
            <div class="big">
                {c['saved'] * c['per_year']:,.0f}
                <small>
                    m³ of groundwater saved per year with the
                    combined strategy ({c['saved_pct']:.0f}%)
                </small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k = 365 / f["days"]

    if f["days"] < 365:
        st.info(
            f"The simulation covers {f['days']} days; annual figures are scaled by 365/{f['days']} "
            "and are biased if the window is not a full year."
        )

    T.row([
        T.kpi(
            "Irrigation demand",
            f"{base['demand'] * k:,.0f}",
            "m³/yr",
            f"{base['per_tree']:.0f} L/plant/day",
            "flat",
        ),
        T.kpi(
            "Groundwater dependence",
            f"{base['gw_pct']:.0f}",
            "%",
            "of supply",
            "warn" if base["gw_pct"] > 50 else "up",
        ),
        T.kpi(
            "Water cost",
            f"{base['cost'] * k:,.0f}",
            "AED/yr",
            f"{base['co2'] * k:,.1f} t CO₂/yr",
            "flat",
        ),
        T.kpi(
            "Leaching requirement",
            f"{100 * base['lr']:.0f}",
            "%",
            f"adds {100 * base['lr'] / (1 - base['lr']):.0f}% demand · EC {base['ecw']:.1f}",
            "warn" if base["lr"] > 0.15 else "up",
        ),
    ])

    t, d0, r0, y0 = E.aquifer(
        f,
        base["groundwater"] * k,
    )

    _, d1, r1, y1 = E.aquifer(
        f,
        c["groundwater"] * k,
    )

    fmt = lambda y: "∞" if y == np.inf else f"{y:.0f}"

    T.row([
        T.kpi(
            "Groundwater saved",
            f"{c['saved_pct']:.0f}",
            "%",
            f"{c['saved'] * k:,.0f} m³/yr",
            "up",
        ),
        T.kpi(
            "Net cost change",
            f"{c['cost_delta']:+,.0f}",
            "AED/yr",
            "after strategy",
            "up" if c["cost_delta"] <= 0 else "warn",
        ),
        T.kpi(
            "Years to pump limit",
            fmt(y1),
            "yrs",
            f"vs {fmt(y0)} baseline",
            "up" if y1 >= y0 else "warn",
        ),
        T.kpi(
            "Water table decline",
            f"{r1:.1f}",
            "m/yr",
            f"vs {r0:.1f} baseline",
            "up" if r1 <= r0 else "warn",
        ),
    ])

    h, m = st.columns([1.7, 1])

    with h:
        T.h2(
            "Daily water by source",
            "Stacked supply that meets crop demand, with real seasonal ET₀",
        )

        pick = st.radio(
            "Scenario",
            ["Baseline", "Combined strategy"],
            index=1,
            horizontal=True,
            label_visibility="collapsed",
        )

        df = (base if pick == "Baseline" else c)["df"]

        fig = go.Figure()

        for s in E.SRC:
            fig.add_scatter(
                x=df.index,
                y=df[s],
                name=T.LABEL[s],
                stackgroup="a",
                line=dict(
                    width=0.5,
                    color=T.PAL[s],
                ),
                fillcolor=T.PAL[s] + "CC",
            )

        fig.add_scatter(
            x=df.index,
            y=df["et0"] * 100,
            name="ET₀ (scaled)",
            line=dict(
                color="#263B40",
                dash="dot",
                width=1.4,
            ),
            visible="legendonly",
        )

        T.show(
            fig.update_layout(yaxis_title="m³/day"),
            380,
        )

    with m:
        T.h2("Source mix", f"{pick}")

        x = base if pick == "Baseline" else c

        keep = [
            s for s in E.SRC
            if x[s] > 0.5
        ]

        fig = px.pie(
            names=[T.LABEL[s] for s in keep],
            values=[x[s] for s in keep],
            hole=0.64,
            color_discrete_sequence=[
                T.PAL[s] for s in keep
            ],
        )

        fig.update_traces(
            textinfo="percent",
            textposition="inside",
            sort=False,
            marker_line=dict(
                color="#fff",
                width=2,
            ),
        )

        fig.update_layout(
            uniformtext_minsize=11,
            uniformtext_mode="hide",
            hovermode="closest",
            annotations=[
                dict(
                    text=f"<b>{x['gw_pct']:.0f}%</b><br>groundwater",
                    showarrow=False,
                    font_size=15,
                )
            ],
        )

        T.show(
            fig,
            380,
            legend_y=-0.06,
        )

    T.h2(
        "Aquifer outlook",
        "One-cell illustrative model: shared aquifer with neighbouring extraction held constant",
    )

    fig = go.Figure()

    fig.add_scatter(
        x=t,
        y=d0,
        name="Baseline",
        line=dict(
            color="#D49B58",
            width=3,
        ),
    )

    fig.add_scatter(
        x=t,
        y=d1,
        name="Combined strategy",
        line=dict(
            color="#2A9D8F",
            width=3,
        ),
        fill="tonexty",
        fillcolor="#2A9D8F33",
    )

    fig.add_hline(
        y=f["aq_limit"],
        line_dash="dash",
        line_color="#DC2626",
        annotation_text="pump limit",
    )

    T.show(
        fig.update_yaxes(
            autorange="reversed",
            title="Water table depth (m)",
        ).update_xaxes(
            title="Years",
        ),
        320,
    )

    T.h2("Auto-generated insights")

    for icon, insight_text in insights(f, base, rows):
        T.insight(icon, insight_text)


# ============================================================
# LIVE TWIN
# ============================================================

def live(f, base, rows):
    T.h2(
        "Live farm twin",
        "Watch the simulated season day by day. Particle colours follow that day's supply mix; the tree grid is a representative sample of the orchard, not every plant.",
    )

    names = list(rows)

    pick = st.selectbox(
        "Strategy to animate against baseline",
        names,
        index=(
            names.index("Combined strategy")
            if "Combined strategy" in names
            else 0
        ),
    )

    s = rows[pick]

    pack = lambda r: {
        k: [
            round(v, 1)
            for v in r["df"][column]
        ]
        for k, column in (
            ("gw", "groundwater"),
            ("rec", "recycled"),
            ("des", "desal"),
            ("oth", "other"),
        )
    }

    saved = (
        base["df"]["groundwater"]
        - s["df"]["groundwater"]
    ).cumsum()

    data = dict(
        dates=[
            d.strftime("%d %b %Y")
            for d in base["df"].index
        ],
        et0=[
            round(v, 2)
            for v in base["df"]["et0"]
        ],
        kc=[
            round(v, 2)
            for v in base["df"]["kc"]
        ],
        base=pack(base),
        str=pack(s),
        cum=[
            round(v)
            for v in saved
        ],
        peak=float(
            max(
                base["df"]["demand"].max(),
                s["df"]["demand"].max(),
            )
        ),
    )

    twin_path = BASE_DIR / "ui" / "twin.html"

    components.html(
        twin_path.read_text(
            encoding="utf-8"
        ).replace(
            "__DATA__",
            json.dumps(data),
        ),
        height=640,
    )

    T.row([
        T.kpi(
            "Groundwater saved",
            f"{s['saved']:,.0f}",
            "m³",
            f"{s['saved_pct']:.0f}% vs baseline",
            "up",
        ),
        T.kpi(
            "Peak-day demand",
            f"{s['df']['demand'].max():,.0f}",
            "m³/day",
            f"baseline {base['df']['demand'].max():,.0f}",
            "flat",
        ),
        T.kpi(
            "Water per plant",
            f"{s['per_tree']:.0f}",
            "L/day",
            f"baseline {base['per_tree']:.0f}",
            "flat",
        ),
    ])


# ============================================================
# SCENARIO LAB
# ============================================================

def _save_scenario(f):
    name = ss.get("sc_name", "").strip()
    if not name or name in E.default_scenarios(f) or name in ss.saved:
        ss.sc_msg = ("error", "Enter a unique name that is not already used by another scenario.")
        return
    ss.saved[name] = dict(eff=ss.sc_eff, share=ss.sc_share)
    ss.sc_msg = ("success", f"Saved scenario “{name}”.")
    ss.sc_name = ""


def _delete_scenario(rows):
    gone = ss.get("sc_gone")
    if gone in ss.saved:
        ss.saved.pop(gone)
    elif gone and gone not in ss.removed:
        ss.removed.append(gone)
    ss.sc_msg = ("success", f"Deleted “{gone}”.")


def _restore_scenarios():
    ss.saved, ss.removed = {}, []
    ss.sc_msg = ("success", "Default scenarios restored.")


def _scenario_manager(f, rows):
    with st.expander("Build or manage custom scenarios", expanded=not rows):
        c1, c2, c3 = st.columns(3)
        c1.text_input("Name", key="sc_name", placeholder="e.g. Drip + 25% recycled")
        c2.slider("Efficiency (%)", 30, 100, 80, key="sc_eff")
        c3.slider("Alternative share (%)", 0, 100, 20, key="sc_share")
        st.button("Save scenario", type="primary", on_click=_save_scenario, args=(f,))
        if rows:
            st.selectbox("Scenario to delete", list(rows), key="sc_gone")
            st.button("Delete scenario", on_click=_delete_scenario, args=(rows,))
        st.button("Restore defaults", on_click=_restore_scenarios)
        if "sc_msg" in ss:
            kind, msg = ss.pop("sc_msg")
            getattr(st, kind)(msg)


def lab(f, base, rows):
    T.h2(
        "Scenario lab",
        "Compare strategies on groundwater, cost, carbon and payback",
    )

    if not rows:
        st.warning("All scenarios were deleted. Restore the defaults below or save a new scenario.")
        _scenario_manager(f, rows)
        return

    t = pd.DataFrame.from_dict({
        n: dict(
            Efficiency=x["eff"],
            Share=x["share"],
            Demand=x["demand"] * x["per_year"],
            Groundwater=x["groundwater"] * x["per_year"],
            Saved=x["saved_pct"],
            Cost=x["cost_delta"],
            CO2=x["co2_delta"],
            Capex=x["capex"],
            Payback=(
                "—"
                if x["payback"] in (0, np.inf)
                else f"{x['payback']:.1f} yrs"
            ),
        )
        for n, x in rows.items()
    }, orient="index")
    for col in ("Efficiency", "Share", "Demand", "Groundwater", "Saved", "Cost", "CO2", "Capex"):
        t[col] = pd.to_numeric(t[col]).round(1 if col in ("Saved", "CO2") else 0)

    disp = t.copy()
    disp["Cost"] = disp["Cost"].map(lambda v: f"{v:+,.0f}")
    disp["CO2"] = disp["CO2"].map(lambda v: f"{v:+,.1f}")
    disp["Capex"] = disp["Capex"].map(lambda v: f"{v:,.0f}")

    st.dataframe(
        disp,
        width="stretch",
        column_config={
            "Efficiency": st.column_config.NumberColumn(
                "Efficiency %",
                format="%d",
            ),
            "Share": st.column_config.NumberColumn(
                "Alt. share %",
                format="%d",
            ),
            "Demand": st.column_config.NumberColumn(
                "Demand m³/yr",
                format="localized",
            ),
            "Groundwater": st.column_config.ProgressColumn(
                "Groundwater m³/yr",
                format="localized",
                min_value=0,
                max_value=float(
                    max(t["Demand"].max(), 1)
                ),
            ),
            "Saved": st.column_config.NumberColumn(
                "GW saved %",
                format="%.1f",
            ),
            "Cost": st.column_config.TextColumn("Δ Cost AED/yr"),
            "CO2": st.column_config.TextColumn("Δ CO₂ t/yr"),
            "Capex": st.column_config.TextColumn("Capex AED"),
            "Payback": st.column_config.TextColumn(
                "Payback",
            ),
        },
    )

    a, b = st.columns(2)

    with a:
        fig = go.Figure()

        for source in E.SRC:
            fig.add_bar(
                x=list(rows),
                y=[
                    scenario[source] * scenario["per_year"]
                    for scenario in rows.values()
                ],
                name=T.LABEL[source],
                marker_color=T.PAL[source],
            )

        st.markdown(
            "**Annual supply by source (m³/yr)**"
        )

        T.show(
            fig.update_layout(barmode="stack"),
            380,
        )

    with b:
        st.markdown(
            "**Trade-off: cost vs groundwater**"
        )

        d = t.reset_index()

        fig = px.scatter(
            d,
            x="Cost",
            y="Groundwater",
            text="index",
            labels={
                "Cost": "Δ cost vs baseline (AED/yr)",
                "Groundwater": "Groundwater (m³/yr)",
            },
        )

        pad = max(
            d["Cost"].max() - d["Cost"].min(),
            1,
        ) * 0.3

        fig.update_traces(
            textposition="top center",
            cliponaxis=False,
            marker=dict(
                size=20,
                color="#174C53",
                line=dict(
                    color="#fff",
                    width=2,
                ),
            ),
        )

        T.show(
            fig.update_xaxes(
                range=[
                    d["Cost"].min() - pad,
                    d["Cost"].max() + pad,
                ]
            ).update_layout(
                hovermode="closest",
            ),
            380,
        )

    _scenario_manager(f, rows)

    st.download_button(
        "Download comparison CSV",
        t.to_csv(),
        "scenarios.csv",
        "text/csv",
    )


# ============================================================
# OPTIMISER
# ============================================================

def optimiser(f, base, rows):
    T.h2(
        "Optimiser",
        "Finds the cheapest annualised plan that meets your groundwater target",
    )

    persist("slider", "Groundwater reduction target (%)", "target_cut", 0, 90)
    f = farm()

    try:
        o = E.optimise_cached(f)
    except ValueError as err:
        st.error(str(err))
        return

    b = o["best"]
    g = o["grid"]
    if not o["feasible"] and len(g) == 0:
        st.error("No strategies to evaluate.")
        return

    if not o["feasible"]:
        st.warning(
            f"The target is out of reach within your limits. "
            f"Showing the best achievable: {b['cut']:.1f}%."
        )

    T.row([
        T.kpi(
            "Recommended efficiency",
            f"{b['eff']:.0f}",
            "%",
            f"now {f['eff']}%",
            "up",
        ),
        T.kpi(
            "Alternative water share",
            f"{b['share']:.0f}",
            "%",
            "of demand",
            "up",
        ),
        T.kpi(
            "Groundwater cut",
            f"{b['cut']:.1f}",
            "%",
            f"{(o['base']['groundwater'] * o['base']['per_year'] - b['groundwater']):,.0f} m³/yr",
            "up",
        ),
        T.kpi(
            "Annualised cost",
            f"{b['annual_cost']:,.0f}",
            "AED/yr",
            f"CO₂ {b['co2']:.0f} t/yr",
            "flat",
        ),
    ])

    ok = g[g["cut"] >= f["target_cut"]]

    fig = px.scatter(
        g,
        x="annual_cost",
        y="groundwater",
        color="eff",
        color_continuous_scale=[[0, "#E8DDC8"], [1, "#174C53"]],
        opacity=0.8,
        labels={
            "annual_cost": "Annualised cost incl. equipment (AED/yr)",
            "groundwater": "Groundwater (m³/yr)",
            "eff": "Efficiency %",
        },
        title=(
            f"{len(g)} strategies explored · "
            f"{len(ok)} meet the target"
        ),
    )

    fig.add_scatter(
        x=[b["annual_cost"]],
        y=[b["groundwater"]],
        mode="markers+text",
        text=["Recommended"],
        textposition="top right",
        marker=dict(
            size=20,
            color="#2A9D8F",
            symbol="star",
            line=dict(
                color="#fff",
                width=2,
            ),
        ),
        name="Recommended",
        showlegend=False,
    )

    T.show(
        fig.update_layout(
            hovermode="closest",
            margin=dict(t=60),
        ),
        430,
    )

    st.caption(
        "Every dot is a full 365-day simulation of one efficiency "
        "and alternative-share pair. Cost includes pumping/treatment "
        "and equipment spread over its life. Supplies fill cheapest-first."
    )

    top = (
        ok.sort_values("annual_cost")
        if len(ok)
        else g.sort_values("cut", ascending=False)
    ).head(8)

    top = top.rename(
        columns={
            "eff": "Efficiency %",
            "share": "Alt. share %",
            "groundwater": "Groundwater m³/yr",
            "cut": "GW cut %",
            "annual_cost": "Annual cost AED",
            "co2": "CO₂ t/yr",
            "demand": "Demand m³/yr",
        }
    )

    top = top.round(0).astype(float).assign(**{"GW cut %": top["GW cut %"].round(1), "CO₂ t/yr": top["CO₂ t/yr"].round(1)})
    st.dataframe(
        top,
        width="stretch",
        hide_index=True,
        column_config={
            "Efficiency %": st.column_config.NumberColumn(format="%d"),
            "Alt. share %": st.column_config.NumberColumn(format="%d"),
            "GW cut %": st.column_config.NumberColumn(format="%.1f"),
            "CO₂ t/yr": st.column_config.NumberColumn(format="%.1f"),
            "Groundwater m³/yr": st.column_config.NumberColumn(format="localized"),
            "Annual cost AED": st.column_config.NumberColumn(format="localized"),
            "Demand m³/yr": st.column_config.NumberColumn(format="localized"),
        },
    )


# ============================================================
# RISK LAB
# ============================================================

def risk(f, base, rows):
    T.h2(
        "Risk lab",
        "Monte-Carlo uncertainty in ET₀, crop coefficient and field efficiency, plus climate stress tests",
    )

    k = 365 / f["days"]

    mb = (
        E.monte_carlo_cached(
            f,
            f["eff"],
            f["base_share"],
        ) * k
    )

    mc = (
        E.monte_carlo_cached(
            f,
            f["eff_new"],
            f["share"],
        ) * k
    )

    permit = (
        persist(
            "slider",
            "Groundwater licence (% of baseline median)",
            "licence",
            40,
            120,
        ) / 100
        * np.median(mb)
    )

    fig = go.Figure()

    for values, name, col in (
        (mb, "Baseline", "#D49B58"),
        (mc, "Combined strategy", "#2A9D8F"),
    ):
        fig.add_histogram(
            x=values,
            name=name,
            marker_color=col,
            opacity=0.65,
            nbinsx=40,
        )

    fig.add_vline(
        x=permit,
        line_dash="dash",
        line_color="#DC2626",
        annotation_text="licence",
    )

    st.markdown(
        "**Annual groundwater use across 600 simulated years (m³/yr)**"
    )

    T.show(
        fig.update_layout(
            barmode="overlay",
            hovermode="closest",
        ),
        340,
    )

    p = lambda values: 100 * np.mean(values > permit)

    T.row([
        T.kpi(
            "Baseline P10–P90",
            f"{np.percentile(mb, 10) / 1e3:,.0f}–{np.percentile(mb, 90) / 1e3:,.0f}",
            "thousand m³",
            f"median {np.median(mb) / 1e3:,.0f}k",
            "flat",
        ),
        T.kpi(
            "Strategy P10–P90",
            f"{np.percentile(mc, 10) / 1e3:,.0f}–{np.percentile(mc, 90) / 1e3:,.0f}",
            "thousand m³",
            f"median {np.median(mc) / 1e3:,.0f}k",
            "up",
        ),
        T.kpi(
            "Licence breach, baseline",
            f"{p(mb):.0f}",
            "%",
            "of simulated years",
            "down" if p(mb) > 20 else "warn",
        ),
        T.kpi(
            "Licence breach, strategy",
            f"{p(mc):.0f}",
            "%",
            "of simulated years",
            "up" if p(mc) < p(mb) else "warn",
        ),
    ])

    T.h2(
        "Climate stress test",
        "Same farm and strategy under four climate years",
    )

    rs = []

    for cl in E.CLIMATES:
        b0 = E.run(
            f,
            climate=cl,
        )

        b1 = E.run(
            f,
            eff=f["eff_new"],
            share=f["share"],
            climate=cl,
        )

        rs += [
            dict(
                Climate=cl,
                Scenario="Baseline",
                Groundwater=b0["groundwater"] * k,
            ),
            dict(
                Climate=cl,
                Scenario="Combined strategy",
                Groundwater=b1["groundwater"] * k,
            ),
        ]

    fig = px.bar(
        pd.DataFrame(rs),
        x="Climate",
        y="Groundwater",
        color="Scenario",
        barmode="group",
        color_discrete_map={
            "Baseline": "#D49B58",
            "Combined strategy": "#2A9D8F",
        },
    )

    T.show(
        fig.update_layout(
            yaxis_title="Groundwater m³/yr",
        ),
        340,
    )

    st.caption(
        "Monte-Carlo perturbs the daily ETc series "
        "(ET₀ σ=10%, Kc σ=8%) and field efficiency "
        "(σ=4 pts). Distributions are assumptions, not fitted to data."
    )


# ============================================================
# REPORTS & DATA
# ============================================================

def reports(f, base, rows):
    T.h2(
        "Reports & data",
        "Export an executive report, raw simulation, or a reloadable project file",
    )

    try:
        o = E.optimise_cached(f)
    except ValueError as err:
        st.error(f"The report needs valid optimiser limits: {err}")
        return

    _, _, _, left = E.aquifer(
        f,
        rows["Combined strategy"]["groundwater"] * 365 / f["days"],
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.download_button(
        "📄 Executive report (HTML)",
        report.build(
            f,
            base,
            rows,
            o["best"],
            left,
        ),
        "aquatwin_report.html",
        "text/html",
        type="primary",
        width="stretch",
    )

    c2.download_button(
        "📈 Daily simulation CSV",
        rows["Combined strategy"]["df"].round(2).to_csv(),
        "daily_simulation.csv",
        "text/csv",
        width="stretch",
    )

    c3.download_button(
        "🗂️ Optimiser grid CSV",
        o["grid"].round(2).to_csv(index=False),
        "optimiser.csv",
        "text/csv",
        width="stretch",
    )

    c4.download_button(
        "💾 Project file (JSON)",
        json.dumps(
            {
                "farm": f,
                "saved": ss.saved,
            },
            indent=2,
        ),
        "aquatwin_project.json",
        width="stretch",
    )

    st.file_uploader(
        "Load a saved project",
        type="json",
        key="upload",
    )

    st.button(
        "Load project",
        on_click=load,
    )

    if "message" in ss:
        st.info(ss.pop("message"))

    T.h2("Key findings")

    for icon, insight_text in insights(f, base, rows):
        T.insight(icon, insight_text)


# ============================================================
# PROJECT LOADING
# ============================================================

def load():
    if not ss.get("upload"):
        ss.message = "Choose a JSON file first."
        return

    try:
        data = json.loads(
            ss.upload.getvalue()
        )

        new = {
            **E.DEFAULTS,
            **{
                k: type(E.DEFAULTS[k])(v)
                for k, v in data["farm"].items()
                if k in E.DEFAULTS
            },
        }

        assert new["crop"] in E.CROPS
        assert new["method"] in E.METHODS
        assert new["climate"] in E.CLIMATES

        for key, (lo, hi) in BOUNDS.items():
            assert lo <= new[key] <= hi, key
        assert isinstance(data["saved"], dict)
        for sc in data["saved"].values():
            assert 30 <= sc["eff"] <= 100 and 0 <= sc["share"] <= 100

        E.compare(
            new,
            data["saved"],
        )

        E.optimise(new)

    except Exception:
        ss.message = (
            "That file is not a valid AquaTwin project, or a value is outside the allowed range."
        )
        return

    ss.update(new)
    for k in new:
        if "w_" + k in ss:
            ss["w_" + k] = new[k]

    ss.saved = data["saved"]
    ss.removed = []
    ss.message = "Project loaded."


# ============================================================
# METHOD & TRANSPARENCY
# ============================================================

def method(f, base, rows):
    T.h2(
        "Method & transparency",
        "Every number traces to a formula you can inspect",
    )

    st.latex(
        r"ET_c=ET_0\,K_c \quad "
        r"NIR=\max(ET_c-P_e,0) \quad "
        r"LR=\frac{EC_w}{5EC_e-EC_w} \quad "
        r"GIR=\frac{NIR}{E_i\,(1-LR)} \quad "
        r"V=10\,A\,GIR"
    )

    df = base["df"]

    i = (
        st.slider(
            "Inspect a simulated day",
            1,
            len(df),
            min(len(df), 196),
        )
        - 1
    )

    r = df.iloc[i]

    st.code(
        f"{df.index[i]:%d %b %Y}\n"
        f"ETc  = {r.et0:.2f} x {r.kc:.2f} = {r.etc:.2f} mm/day\n"
        f"NIR  = max({r.etc:.2f} - {r.rain:.2f}, 0) = {r.net:.2f} mm/day\n"
        f"LR   = {r.leach:.3f}  "
        f"(blended EC {r.ecw:.2f} dS/m, "
        f"crop ECe {E.CROPS[f['crop']]['ece']})\n"
        f"GIR  = {r.net:.2f} / {base['eff'] / 100:.2f} / "
        f"(1 - {r.leach:.3f}) = "
        f"{r.net / (base['eff'] / 100) / (1 - r.leach):.2f} mm/day\n"
        f"V    = {r.net / (base['eff'] / 100) / (1 - r.leach):.2f} "
        f"x {f['area']:g} x 10 = {r.demand:,.1f} m3/day"
    )

    a, b = st.columns(2)

    a.markdown(
        """
        **Implemented**

        - Daily FAO-56 water balance with seasonal ET₀
          (monthly climatology, interpolated) and crop-stage Kc
        - FAO-29 leaching requirement driven by blended
          water salinity (solved iteratively)
        - Cheapest-first alternative allocation under supply caps
        - Cost, energy and CO₂ accounting; equipment payback
        - One-cell aquifer outlook, Monte-Carlo risk,
          grid-search optimiser
        """
    )

    b.markdown(
        """
        **Honest limits**

        - ET₀, rain, prices, EC and aquifer values are
          **illustrative defaults**, not live data
        - No yield response to salinity, soil moisture storage,
          pumping-lift energy, brine disposal or water rights
        - Aquifer model is a single well-mixed cell,
          not a prediction
        - Annual crops (alfalfa, tomato) stretch their staged Kc
          curve across the whole simulated window
        - Monte-Carlo perturbs ET₀, Kc and efficiency only; prices,
          supplies and salinity are held fixed
        - Calibrate with measured ET₀, flow meters and
          water-quality tests before real decisions
        """
    )

    st.caption(
        "Kc and salinity thresholds: "
        + "; ".join(
            f"{k}: {v['note']}"
            for k, v in E.CROPS.items()
            if k == f["crop"]
        )
    )


# ============================================================
# NAVIGATION
# ============================================================

PAGES = {
    "Command Center": overview,
    "Live Twin": live,
    "Scenario Lab": lab,
    "Optimiser": optimiser,
    "Risk Lab": risk,
    "Reports & Data": reports,
    "Method": method,
}


# ============================================================
# MAIN APPLICATION
# ============================================================

page = sidebar()

f = farm()

try:
    base = E.run(f)

    core = E.compare(
        f,
        E.default_scenarios(f),
    )

    rows = (
        E.compare(
            f,
            scenarios_all(f),
        )
        if page in ("Scenario Lab", "Live Twin")
        else core
    )

except ValueError as err:
    st.error(str(err))
    st.stop()


# Render selected page
PAGES[page](f, base, rows)


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="foot">
        AquaTwin · illustrative simulation built on FAO-56 / FAO-29
        methods · inputs are demo values, calibrate before real use
    </div>
    """,
    unsafe_allow_html=True,
)