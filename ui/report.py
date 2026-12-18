"""Self-contained executive HTML report (opens in any browser, prints to PDF)."""
import html
import plotly.graph_objects as go
from ui.theme import PAL, LABEL, style

def build(f, base, rows, best, aq):
    r = rows["Combined strategy"]
    fig = go.Figure()
    for k in ("groundwater", "recycled", "desal", "other"):
        fig.add_bar(x=list(rows), y=[x[k] * x["per_year"] for x in rows.values()], name=LABEL[k], marker_color=PAL[k])
    fig.update_layout(barmode="stack", title="Annual water by source (m³/yr)")
    chart = style(fig, 380).to_html(include_plotlyjs="cdn", full_html=False)
    tr = "".join(f"<tr><td>{html.escape(n)}</td><td>{x['eff']:.0f}%</td><td>{x['share']:.0f}%</td><td>{x['groundwater']*x['per_year']:,.0f}</td>"
                 f"<td>{x['saved_pct']:.1f}%</td><td>{x['cost_delta']:+,.0f}</td><td>{x['co2_delta']:+,.1f}</td></tr>" for n, x in rows.items())
    left = "no depletion at this rate" if aq == float("inf") else f"{aq:.0f} years"
    return f"""<!doctype html><meta charset=utf-8><title>AquaTwin report</title><style>
body{{font-family:'DM Sans',system-ui,sans-serif;max-width:900px;margin:40px auto;color:#263B40;padding:0 20px}}
.h{{background:linear-gradient(120deg,#102F36,#174C53 60%,#55BFC0);color:#fff;padding:28px 32px;border-radius:18px}}h1{{margin:0}}
.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}}.k div{{border:1px solid #E4E2D9;border-radius:14px;padding:14px}}
.k b{{font-size:1.5rem;display:block}}table{{border-collapse:collapse;width:100%;font-size:.9rem}}td,th{{border-bottom:1px solid #E4E2D9;padding:8px;text-align:right}}
td:first-child,th:first-child{{text-align:left}}small{{color:#64748B}}</style>
<div class=h><h1>AquaTwin · Water Strategy Report</h1><div>{html.escape(f['name'])} · {html.escape(f['location'])} · {f['area']} ha {html.escape(f['crop'])} · {html.escape(f['climate'])}</div></div>
<div class=k><div><small>Groundwater saved</small><b>{r['saved']*r['per_year']:,.0f} m³/yr</b>{r['saved_pct']:.1f}% vs baseline</div>
<div><small>Baseline demand</small><b>{base['demand']*base['per_year']:,.0f} m³/yr</b></div>
<div><small>Net cost change</small><b>{r['cost_delta']:+,.0f} AED/yr</b></div><div><small>Aquifer headroom (strategy)</small><b>{left}</b></div></div>
<h2>Scenarios</h2><table><tr><th>Scenario<th>Eff.<th>Alt. share<th>Groundwater m³/yr<th>Saved<th>ΔCost AED/yr<th>ΔCO₂ t/yr</tr>{tr}</table>{chart}
<h2>Optimised recommendation</h2><p>Efficiency <b>{best['eff']:.0f}%</b> and alternative share <b>{best['share']:.0f}%</b> cut groundwater by <b>{best['cut']:.1f}%</b>
at an annualised cost of <b>{best['annual_cost']:,.0f} AED</b>.</p>
<h2>Method and limits</h2><p>Daily FAO-56 water balance (ETc = ET₀×Kc, net of effective rain, divided by efficiency), FAO-29 leaching requirement from blended water salinity,
cheapest-first alternative allocation, one-cell aquifer outlook. Inputs are illustrative defaults, not measurements: calibrate ET₀, Kc, supplies, prices and aquifer parameters
before any real decision. No salinity-driven yield loss, soil storage, pumping-lift energy or water-rights modelling.</p></html>"""
