"""
AquaTwin — Desert Minimal + Deep Teal Design System
Visual-only redesign with integrated application logo.
"""

from pathlib import Path
import streamlit as st


# ============================================================
# PATHS AND LOGO ASSETS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"



# ============================================================
# BRAND COLOURS
# ============================================================

COLORS = {
    "primary": "#174C53",
    "dark": "#102F36",
    "aqua": "#55BFC0",
    "background": "#F7F6F1",
    "sand": "#E8DDC8",
    "gold": "#D49B58",
    "text": "#263B40",
    "muted": "#718185",
    "white": "#FFFFFF",
    "border": "#E4E2D9",
}

PAL = {
    "groundwater": "#D49B58",
    "recycled": "#55BFC0",
    "desal": "#174C53",
    "other": "#A69B87",
}

LABEL = {
    "groundwater": "Groundwater",
    "recycled": "Recycled",
    "desal": "Desalinated",
    "other": "Other",
}

INK = "#263B40"
MUTED = "#718185"
BRAND = "#174C53"


# ============================================================
# APPLICATION CSS
# ============================================================

CSS = r"""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #174C53;
    --dark: #102F36;
    --aqua: #55BFC0;
    --background: #F7F6F1;
    --sand: #E8DDC8;
    --gold: #D49B58;
    --text: #263B40;
    --muted: #718185;
    --white: #FFFFFF;
    --border: #E4E2D9;
}

html, body, [class*="css"], .stApp {
    font-family: 'DM Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
    color: var(--text);
}

.stApp {
    background: var(--background);
}

#MainMenu,
footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1500px;
    padding: 2rem 2.5rem 4rem;
}


/* ============================================================
   SIDEBAR
   ============================================================ */

[data-testid="stSidebar"] {
    background: var(--dark) !important;
    border-right: 1px solid #24464B;
}

[data-testid="stSidebar"] > div:first-child {
    background: var(--dark) !important;
}

[data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]) {
    font-family: 'DM Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

[data-testid="stIconMaterial"],
[class*="material-symbols"] {
    font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #E6EEEE !important;
    font-size: 0.84rem;
    font-weight: 500;
}

/* Brand card: the logo is dark teal, so it sits on a light card */

.brandcard {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 10px 14px;
    margin: 4px 0 8px;
}

.brandcard img {
    display: block;
    width: 100%;
    height: auto;
}

.tag {
    color: #9DB9B8;
    font-size: 0.72rem;
    letter-spacing: 0.04em;
    text-align: center;
    margin-bottom: 6px;
}

/* Logo image */

[data-testid="stSidebar"] [data-testid="stImage"] img {
    object-fit: contain;
    max-width: 100%;
}

/* Sidebar section labels */

.sec {
    color: var(--aqua) !important;
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin: 22px 0 10px;
    padding-bottom: 9px;
    border-bottom: 1px solid #FFFFFF20;
}

/* Navigation */

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 5px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 9px 12px;
    width: 100%;
    transition: background .18s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #FFFFFF12;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #174C53 !important;
    border-color: #55BFC050 !important;
    border-left: 3px solid var(--aqua) !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #E6EEEE !important;
    font-size: 0.87rem;
    font-weight: 600;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
    color: #FFFFFF !important;
}


/* ============================================================
   SIDEBAR INPUTS
   ============================================================ */

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="input"] input {
    background: #FFFFFF !important;
    color: #263B40 !important;
    -webkit-text-fill-color: #263B40 !important;
    border: 1px solid #C9D7D4 !important;
    border-radius: 7px !important;
    font-size: 0.86rem !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #C9D7D4 !important;
    border-radius: 7px !important;
    min-height: 40px;
}

[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="select"] input {
    color: #263B40 !important;
    -webkit-text-fill-color: #263B40 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] svg {
    fill: var(--primary) !important;
}

[data-testid="stSidebar"] input:focus,
[data-testid="stSidebar"] textarea:focus,
[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within {
    border-color: var(--aqua) !important;
    box-shadow: 0 0 0 2px #55BFC030 !important;
}

/* Number input controls */

[data-testid="stSidebar"] [data-testid="stNumberInput"] button {
    background: #E8F0ED !important;
    border: 1px solid #C9D7D4 !important;
    color: var(--primary) !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover {
    background: #D5E7E4 !important;
}

/* Sliders */

[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"] {
    background: var(--aqua) !important;
    border: 2px solid #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stThumbValue"] {
    color: #FFFFFF !important;
    font-weight: 700;
}

/* Checkboxes and toggles */

[data-testid="stSidebar"] [data-testid="stCheckbox"] label,
[data-testid="stSidebar"] [data-testid="stToggle"] label {
    color: #E6EEEE !important;
}

[data-testid="stSidebar"] [data-testid="stToggle"] [role="switch"] {
    background: #536B6D;
}

[data-testid="stSidebar"] [data-testid="stToggle"] [role="switch"][aria-checked="true"] {
    background: var(--aqua) !important;
}

/* Expanders */

[data-testid="stSidebar"] [data-testid="stExpander"] {
    background: #183D43 !important;
    border: 1px solid #31565B !important;
    border-radius: 8px;
    margin: 8px 0;
}

[data-testid="stSidebar"] [data-testid="stExpander"] summary,
[data-testid="stSidebar"] [data-testid="stExpander"] summary p {
    color: #FFFFFF !important;
    font-weight: 600;
}


/* ============================================================
   BUTTONS
   ============================================================ */

.stButton > button,
.stDownloadButton > button {
    min-height: 42px;
    padding: 9px 17px;
    border-radius: 7px;
    background: #FFFFFF;
    color: var(--primary) !important;
    border: 1px solid #A9C4C2;
    font-size: 0.85rem;
    font-weight: 700;
    opacity: 1 !important;
    visibility: visible !important;
    transition: all .18s ease;
}

.stButton > button p,
.stDownloadButton > button p {
    color: inherit !important;
    font-weight: 700;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #EAF3F0;
    border-color: var(--primary);
    color: var(--primary) !important;
}

.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"] {
    background: var(--primary) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--primary) !important;
}

.stButton > button[kind="primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover {
    background: var(--dark) !important;
    color: #FFFFFF !important;
}

/* Sidebar buttons */

[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    background: var(--aqua) !important;
    color: var(--dark) !important;
    border: 1px solid var(--aqua) !important;
}

[data-testid="stSidebar"] .stButton > button p {
    color: var(--dark) !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #79D0CF !important;
}


/* ============================================================
   HERO
   ============================================================ */

.hero {
    background: var(--primary);
    color: #FFFFFF;
    padding: 34px 38px;
    border-radius: 11px;
    margin-bottom: 24px;
    border-left: 5px solid var(--gold);
    box-shadow: 0 5px 18px #102F3612;
}

.hero h1 {
    font-family: 'Manrope', 'DM Sans', system-ui, sans-serif;
    color: #FFFFFF;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    margin: 0 0 10px;
}

.hero p {
    color: #D8E9E7;
    font-size: 0.95rem;
    line-height: 1.7;
}

.hero .big {
    font-family: 'Manrope', 'DM Sans', system-ui, sans-serif;
    color: #FFFFFF;
    font-size: 2.8rem;
    font-weight: 800;
    margin-top: 20px;
}

.hero .big small {
    display: block;
    color: var(--aqua);
    font-size: 0.9rem;
    font-weight: 600;
}

.chip {
    display: inline-block;
    background: #FFFFFF12;
    border: 1px solid #FFFFFF35;
    border-radius: 5px;
    padding: 6px 11px;
    font-size: 0.74rem;
    margin: 12px 6px 0 0;
    color: #FFFFFF;
}


/* ============================================================
   ANALYTICAL CARDS
   ============================================================ */

.card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 21px;
    box-shadow: 0 2px 8px #102F3608;
    height: 100%;
    transition: border-color .18s ease, box-shadow .18s ease;
}

.card:hover {
    border-color: #B8CECA;
    box-shadow: 0 5px 16px #102F3610;
}

.kpi .l {
    color: var(--muted);
    font-size: 0.71rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
}

.kpi .v {
    color: var(--primary);
    font-family: 'Manrope', 'DM Sans', system-ui, sans-serif;
    font-size: 1.95rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    margin: 9px 0;
}

.kpi .v small {
    color: var(--muted);
    font-size: 0.8rem;
    font-weight: 600;
    margin-left: 5px;
}

.pill {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 5px;
    font-size: 0.72rem;
    font-weight: 700;
}

.up {
    background: #E4F0EB;
    color: #28694F;
}

.down {
    background: #F7E9E3;
    color: #A34F36;
}

.flat {
    background: #EAF0EF;
    color: #52696B;
}

.warn {
    background: #F5EBDD;
    color: #96642E;
}


/* ============================================================
   HEADINGS AND INSIGHTS
   ============================================================ */

.h2 {
    color: var(--primary);
    font-family: 'Manrope', 'DM Sans', system-ui, sans-serif;
    font-size: 1.2rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 28px 0 5px;
}

.sub {
    color: var(--muted);
    font-size: 0.85rem;
    margin-bottom: 14px;
}

.ins {
    display: flex;
    gap: 13px;
    align-items: flex-start;
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-left: 4px solid var(--aqua);
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
}

.ins .i {
    font-size: 1.2rem;
}

.ins div {
    color: var(--text);
    font-size: 0.9rem;
    line-height: 1.6;
}


/* ============================================================
   TABS
   ============================================================ */

.stTabs [data-baseweb="tab-list"] {
    background: #E8E5DA;
    border-radius: 7px;
    padding: 5px;
    gap: 5px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 5px;
    color: var(--text);
    font-weight: 600;
    padding: 8px 16px;
}

.stTabs [aria-selected="true"] {
    background: var(--primary);
    color: #FFFFFF !important;
}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none;
}


/* ============================================================
   MAIN PAGE INPUTS AND EXPANDERS
   ============================================================ */

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
    background: #FFFFFF;
    color: var(--text);
    border: 1px solid #D5D8CE;
    border-radius: 7px;
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: #FFFFFF;
    border: 1px solid #D5D8CE;
    border-radius: 7px;
}

[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * {
    color: var(--text);
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 8px;
}

[data-testid="stExpander"] summary {
    color: var(--primary);
    font-weight: 600;
}


/* ============================================================
   CHARTS AND TABLES
   ============================================================ */

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 9px;
    overflow: hidden;
}

[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 8px;
}


/* ============================================================
   GRID AND PROCESS CARDS
   ============================================================ */

.grid {
    display: grid;
    gap: 15px;
    margin-bottom: 16px;
    align-items: stretch;
}

.grid .card {
    min-height: 125px;
    height: auto;
}

.step .n {
    width: 33px;
    height: 33px;
    border-radius: 7px;
    background: var(--primary);
    color: #FFFFFF;
    display: grid;
    place-items: center;
    font-weight: 800;
    margin-bottom: 11px;
}

.step p {
    color: var(--muted);
    font-size: 0.86rem;
    line-height: 1.6;
}


/* ============================================================
   ALERTS AND FOOTER
   ============================================================ */

[data-testid="stAlert"] {
    border-radius: 8px;
    border-width: 1px;
}

.foot {
    color: #87918D;
    font-size: 0.75rem;
    text-align: center;
    margin-top: 35px;
    padding-top: 18px;
    border-top: 1px solid var(--border);
}

hr {
    border-color: var(--border);
}


/* ============================================================
   RESPONSIVE
   ============================================================ */

@media(max-width: 900px) {
    .block-container {
        padding: 3.6rem 1rem 3rem;
    }

    .grid {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    }

    .hero {
        padding: 26px;
    }
}

@media(max-width: 550px) {
    .grid {
        grid-template-columns: 1fr !important;
    }

    .hero {
        padding: 22px;
    }

    .hero h1 {
        font-size: 1.55rem;
    }

    .hero .big {
        font-size: 2.3rem;
    }
}

@media(max-width: 640px) {
    .card {
        padding: 15px;
    }

    .grid {
        gap: 10px;
    }

    .grid .card {
        min-height: 0;
    }

    .kpi .v {
        font-size: 1.55rem;
    }

    .h2 {
        font-size: 1.05rem;
        margin-top: 22px;
    }

    .ins {
        padding: 12px;
        gap: 10px;
    }

    .ins div {
        font-size: 0.86rem;
    }

    .chip {
        margin: 8px 5px 0 0;
    }

    .stTabs [data-baseweb="tab"] {
        padding: 7px 11px;
        font-size: 0.82rem;
    }

    [data-testid="stPlotlyChart"] {
        padding: 4px;
        overflow: hidden;
    }

    .stButton > button,
    .stDownloadButton > button {
        width: 100%;
    }

    .foot {
        font-size: 0.7rem;
    }
}

</style>
"""


# ============================================================
# APPLY THE THEME AND APPLICATION LOGO
# ============================================================

def inject():
    """Apply AquaTwin styling. Call after st.set_page_config()."""
    st.markdown(CSS, unsafe_allow_html=True)


# ============================================================
# KPI COMPONENT
# ============================================================

def kpi(label, value, unit="", delta=None, tone="flat"):
    """Create an analytical KPI card."""

    d = (
        f'<span class="pill {tone}">{delta}</span>'
        if delta
        else ""
    )

    return (
        f'<div class="card kpi">'
        f'<div class="l">{label}</div>'
        f'<div class="v">{value}<small>{unit}</small></div>'
        f'{d}'
        f'</div>'
    )


# ============================================================
# RESPONSIVE CARD ROW
# ============================================================

def row(items):
    """Display a responsive collection of cards."""

    if not items:
        return

    st.markdown(
        f'<div class="grid" '
        f'style="grid-template-columns:repeat({len(items)},minmax(0,1fr))">'
        + "".join(items)
        + '</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# PROCESS STEPS
# ============================================================

def steps(items):
    """Display numbered process cards."""

    if not items:
        return

    cards = "".join(
        f'<div class="card step">'
        f'<div class="n">{i}</div>'
        f'<b>{heading}</b>'
        f'<p>{description}</p>'
        f'</div>'
        for i, (heading, description) in enumerate(items, 1)
    )

    st.markdown(
        f'<div class="grid" '
        f'style="grid-template-columns:repeat({len(items)},minmax(0,1fr))">'
        f'{cards}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# SECTION HEADING
# ============================================================

def h2(title, sub=""):
    """Display a consistent section heading."""

    st.markdown(
        f'<div class="h2">{title}</div>'
        f'<div class="sub">{sub}</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# INSIGHT COMPONENT
# ============================================================

def insight(icon, text):
    """Display a recommendation or analytical insight."""

    st.markdown(
        f'<div class="ins">'
        f'<div class="i">{icon}</div>'
        f'<div>{text}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# PLOTLY CHART STYLING
# ============================================================

def style(fig, h=360, legend_y=1.12):
    """Apply consistent AquaTwin styling to Plotly charts."""

    fig.update_layout(
        height=h,
        margin=dict(l=12, r=16, t=40, b=12),

        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="DM Sans, system-ui, sans-serif",
            color=INK,
            size=12,
        ),

        hovermode="x unified",

        legend=dict(
            orientation="h",
            y=legend_y,
            x=0,
            title=None,
            font=dict(color=INK, size=11),
        ),

        title_font=dict(
            family="Manrope, DM Sans, system-ui, sans-serif",
            size=15,
            color=BRAND,
        ),

        title_x=0,
        title_y=0.97,

        colorway=[
            "#55BFC0",
            "#174C53",
            "#D49B58",
            "#A69B87",
            "#78A7A3",
            "#526C75",
        ],
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E4E2D9",
        automargin=True,
        title_standoff=10,
        tickfont=dict(color=MUTED),
    )

    fig.update_yaxes(
        gridcolor="#ECEBE5",
        zeroline=False,
        automargin=True,
        title_standoff=10,
        tickfont=dict(color=MUTED),
    )

    return fig


# ============================================================
# DISPLAY PLOTLY CHART
# ============================================================

def show(fig, h=360, legend_y=1.12):
    """Display a consistently styled Plotly chart."""

    st.plotly_chart(
        style(fig, h, legend_y),
        width="stretch",
        theme=None,
        config={
            "displayModeBar": False,
            "responsive": True,
        },
    )