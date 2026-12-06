import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Olist E-Commerce Dashboard", layout="wide", initial_sidebar_state="expanded")

# blue = good outcome, orange = bad outcome. Pair checked with a colour-blindness validator
BLUE = "#257DE0"
ORANGE = "#F47230"
GREY = "#D5D9DF"
DARK_GREY = "#5B6470"
INK = "#191919"
MUTED = "#666666"
GRID = "#E7E7E7"
AXIS = "#C2C2C2"
FONT = "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
blue_ramp = ["#CCE3FD", "#84B9F3", "#338CED", "#2370CD", "#0E3D7E"]
orange_ramp = ["#FDE4D4", "#F9B48A", "#F47230", "#C4521A", "#7A2E08"]
no_toolbar = {"displayModeBar": False}

regions = {
    "Southeast": ["SP", "RJ", "MG", "ES"],
    "South": ["PR", "SC", "RS"],
    "Central-West": ["DF", "GO", "MT", "MS"],
    "Northeast": ["BA", "PE", "CE", "MA", "PB", "RN", "AL", "PI", "SE"],
    "North": ["PA", "AM", "RO", "TO", "AC", "AP", "RR"],
}
state_region = {s: r for r, states in regions.items() for s in states}

st.markdown("""
<style>
:root { --ink: #191919; --muted: #666666; --line: #E3E6EA; --plane: #F6F7F9; --blue: #257DE0; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1320px; }
header[data-testid="stHeader"] { background: transparent; }

/* cards */
div[class*="st-key-card_"] {
  background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px;
  box-shadow: 0 1px 2px rgba(16,24,40,0.04), 0 1px 3px rgba(16,24,40,0.04);
  padding: 20px 22px 18px 22px;
}

/* header */
.top { display: flex; justify-content: space-between; align-items: flex-end; gap: 24px; margin-bottom: 18px; }
.eyebrow { display: inline-flex; align-items: center; gap: 8px; font-size: 0.74rem; font-weight: 600;
  letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
.eyebrow .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--blue); }
.page-title { font-size: 2.1rem; font-weight: 700; color: var(--ink); margin: 6px 0 4px 0; line-height: 1.15;
  letter-spacing: -0.02em; text-wrap: balance; }
.page-sub { font-size: 0.98rem; color: var(--muted); max-width: 640px; text-wrap: pretty; margin: 0; }
.scope-chip { font-size: 0.8rem; color: var(--ink); background: #FFFFFF; border: 1px solid var(--line);
  border-radius: 999px; padding: 6px 12px; white-space: nowrap; }

/* KPI row */
.kpis { display: grid; grid-template-columns: 1.35fr repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 22px; }
.tile { background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px 14px 18px;
  box-shadow: 0 1px 2px rgba(16,24,40,0.04); display: flex; flex-direction: column; min-width: 0; }
.tile-label { font-size: 0.8rem; color: var(--muted); font-weight: 500; }
.tile-value { font-size: 1.7rem; font-weight: 650; color: var(--ink); margin-top: 4px; letter-spacing: -0.01em; }
.tile-note { font-size: 0.76rem; color: #8A9099; margin-top: 2px; text-wrap: pretty; }
.tile svg { margin-top: auto; padding-top: 10px; width: 100%; height: 40px; }
.hero { background: #0E3D7E; border-color: #0E3D7E; color: #FFFFFF; justify-content: space-between; }
.hero .tile-label { color: #CCE3FD; }
.hero .tile-value { color: #FFFFFF; font-size: 3.2rem; font-weight: 700; line-height: 1; margin-top: 10px; }
.hero .tile-note { color: #CCE3FD; font-size: 0.84rem; margin-top: 10px; }

/* chart text */
.chart-title { font-size: 1.02rem; font-weight: 600; color: var(--ink); margin: 0; text-wrap: balance; }
.chart-sub { font-size: 0.84rem; color: var(--muted); margin: 3px 0 6px 0; text-wrap: pretty; }
.takeaway { background: var(--plane); border-radius: 10px; padding: 10px 14px; font-size: 0.86rem; color: #333A44;
  line-height: 1.5; text-wrap: pretty; margin-top: 4px; }
.takeaway b { color: var(--ink); font-weight: 600; margin-right: 6px; }
.foot { font-size: 0.8rem; color: #8A9099; margin-top: 6px; }

/* tabs as pills */
.stTabs [role="tablist"] { gap: 6px; background: #EBEEF2; padding: 4px; border-radius: 12px; width: fit-content;
  border-bottom: none; margin-bottom: 14px; }
.stTabs [role="tab"] { padding: 7px 16px; border-radius: 9px; font-weight: 500; color: #4B5563; height: auto; }
.stTabs [role="tab"][aria-selected="true"] { background: #FFFFFF; color: var(--ink);
  box-shadow: 0 1px 2px rgba(16,24,40,0.08); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"],
.stTabs [role="tablist"] > div:not([role="tab"]) { display: none !important; }
.stTabs [role="tab"] { border-bottom: none !important; }
.stTabs .react-aria-SelectionIndicator { display: none !important; }

/* sidebar */
[data-testid="stSidebar"] { border-right: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: 10px; margin: 0 0 18px 0; }
.brand-mark { width: 34px; height: 34px; border-radius: 9px; background: #0E3D7E; color: #fff; display: flex;
  align-items: center; justify-content: center; font-weight: 700; font-size: 0.95rem; }
.brand-name { font-weight: 650; font-size: 1rem; color: var(--ink); line-height: 1.1; }
.brand-sub { font-size: 0.76rem; color: var(--muted); }
.side-head { font-size: 0.72rem; font-weight: 600; letter-spacing: 0.07em; text-transform: uppercase;
  color: #8A9099; margin: 6px 0 4px 0; }
.glossary { font-size: 0.8rem; color: var(--muted); line-height: 1.55; }
.glossary b { color: var(--ink); font-weight: 600; }
@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } .hero { grid-column: span 2; } }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_parquet("data/orders.parquet")
    df["month"] = df["purchase_date"].dt.to_period("M").dt.to_timestamp()
    df["region"] = df["state"].map(state_region)
    return df


@st.cache_data
def load_states():
    with open("data/brazil_states.geojson") as f:
        geo = json.load(f)
    names = {f["id"]: f["properties"]["name"] for f in geo["features"]}
    return geo, names


def tidy(fig, height=400):
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=16, t=30, b=4),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family=FONT, size=12.5, color=INK),
        hoverlabel=dict(bgcolor="white", font_size=12.5, font_family=FONT, bordercolor="#E3E6EA"),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None,
                    font=dict(color=MUTED)),
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, ticks="", title=None, tickfont=dict(color=MUTED))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zeroline=False, title=None, tickfont=dict(color=MUTED))
    fig.update_traces(selector=dict(type="bar"), marker_cornerradius=4)
    return fig


def bar_tidy(fig, height):
    # horizontal bars with the value at the tip, so the value axis can go
    fig = tidy(fig, height)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color=INK))
    fig.update_layout(bargap=0.38, margin=dict(r=56))
    return fig


def chart_header(title, sub=None):
    st.markdown(f'<div class="chart-title">{title}</div>' + (f'<div class="chart-sub">{sub}</div>' if sub else ""),
                unsafe_allow_html=True)


def takeaway(text):
    st.markdown(f'<div class="takeaway"><b>Takeaway</b>{text}</div>', unsafe_allow_html=True)


def card(key):
    return st.container(key=f"card_{key}")


def sparkline(values, color=BLUE):
    vals = [v for v in values if pd.notna(v)]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    w, h = 200, 36
    pts = [(i * w / (len(vals) - 1), 4 + (h - 8) * (1 - (v - lo) / span)) for i, v in enumerate(vals)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    x, y = pts[-1]
    return (f'<svg viewBox="-6 0 {w + 12} {h}" preserveAspectRatio="none">'
            f'<polyline points="{path}" fill="none" stroke="#C2C7CF" stroke-width="2" stroke-linejoin="round" '
            f'stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" stroke="#fff" stroke-width="2" '
            f'vector-effect="non-scaling-stroke"/></svg>')


def pct(v, digits=1):
    return "–" if pd.isna(v) else f"{v:.{digits}%}"


orders = load_data()
geo, state_names = load_states()
months = [m.strftime("%Y-%m") for m in sorted(orders["month"].unique().tolist())]
filter_defaults = {"f_months": (months[0], months[-1]), "f_regions": [], "f_state": "All states", "f_cats": []}


def reset_filters():
    for k, v in filter_defaults.items():
        st.session_state[k] = v


# ---------- sidebar ----------
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-mark">O</div><div><div class="brand-name">Olist Insights'
                '</div><div class="brand-sub">Brazilian e-commerce, 2017 to 2018</div></div></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="side-head">Filters</div>', unsafe_allow_html=True)
    start, end = st.select_slider("Purchase month", options=months, key="f_months", value=filter_defaults["f_months"],
                                  format_func=lambda m: pd.Timestamp(m).strftime("%b %Y"))
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    region_pick = st.multiselect("Region", list(regions), placeholder="All regions", key="f_regions")
    pool = orders[orders["region"].isin(region_pick)] if region_pick else orders
    state_options = sorted(pool["state"].unique(), key=lambda s: state_names.get(s, s))
    if st.session_state.get("f_state", "All states") not in ["All states"] + state_options:
        st.session_state["f_state"] = "All states"
    state_pick = st.selectbox("State", ["All states"] + state_options, key="f_state",
                              format_func=lambda s: s if s == "All states" else f"{state_names.get(s, s)} ({s})")
    top_cats = orders["category"].value_counts().head(20).index.tolist()
    cat_pick = st.multiselect("Product category", sorted(top_cats), placeholder="All categories", key="f_cats",
                              help="The 20 most ordered categories. Leave empty to include every category.")
    st.button("Reset filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.markdown('<div class="side-head">Glossary</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="glossary"><b>Late</b> means the parcel arrived after the date promised at checkout.<br><br>'
        '<b>Came back</b> means the customer placed another order within 180 days of their first one.<br><br>'
        'Source: Olist Brazilian E-Commerce Public Dataset on Kaggle. Prices in Brazilian reais (R$).</div>',
        unsafe_allow_html=True)

data = pool[(pool["month"] >= start) & (pool["month"] <= end)]
if state_pick != "All states":
    data = data[data["state"] == state_pick]
if cat_pick:
    data = data[data["category"].isin(cat_pick)]

scope = state_names.get(state_pick, "Brazil") if state_pick != "All states" else (
    ", ".join(region_pick) if region_pick else "All of Brazil")
period = f"{pd.Timestamp(start):%b %Y} to {pd.Timestamp(end):%b %Y}"
st.markdown(
    f'<div class="top"><div><div class="eyebrow"><span class="dot"></span>Olist marketplace</div>'
    f'<div class="page-title">What keeps online shoppers coming back?</div>'
    f'<p class="page-sub">Orders from a Brazilian online marketplace, followed from checkout to delivery, '
    f'review and the next purchase.</p></div>'
    f'<div class="scope-chip">{scope} · {period}</div></div>', unsafe_allow_html=True)

if data.empty:
    st.warning("No orders match these filters. Widen the date range or press Reset filters.")
    st.stop()

delivered = data[data["status"] == "delivered"]
firsts = data[data["first_order"] & data["full_window"]]

# ---------- KPI row ----------
monthly = data.groupby("month").agg(orders=("order_id", "size"), revenue=("order_value", "sum"),
                                    review=("review_score", "mean"))
monthly["late"] = delivered.groupby("month")["late"].mean().astype(float)
came_back = firsts["came_back"].mean() if len(firsts) else float("nan")
never = 1 - came_back if pd.notna(came_back) else float("nan")
hero_note = (f"of first-time buyers ordered again within 180 days. {never:.0%} never did."
             if pd.notna(never) else "Needs first orders placed before March 2018.")

tiles = [
    ("Orders", f"{len(data):,}", f"from {data['customer_id'].nunique():,} customers", sparkline(monthly["orders"])),
    ("Revenue", f"R$ {data['order_value'].sum() / 1e6:,.1f}M", f"median order R$ {data['order_value'].median():,.0f}",
     sparkline(monthly["revenue"])),
    ("Late deliveries", pct(delivered["late"].mean() if len(delivered) else float("nan")), "of delivered orders",
     sparkline(monthly["late"], ORANGE)),
    ("Average review", f"{data['review_score'].mean():.2f}" if data["review_score"].notna().any() else "–",
     "stars out of 5", sparkline(monthly["review"])),
]
st.markdown(
    '<div class="kpis">'
    f'<div class="tile hero"><div class="tile-label">Came back</div><div class="tile-value">{pct(came_back)}</div>'
    f'<div class="tile-note">{hero_note}</div></div>'
    + "".join(f'<div class="tile"><div class="tile-label">{label}</div><div class="tile-value">{value}</div>'
              f'<div class="tile-note">{note}</div>{spark}</div>' for label, value, note, spark in tiles)
    + "</div>", unsafe_allow_html=True)

tab_map, tab_sales, tab_delivery, tab_repeat, tab_quality = st.tabs(
    ["Map", "Sales", "Delivery and reviews", "Repeat buyers", "Data quality"])

# ---------- Map ----------
map_metrics = {
    "Delivery time": ("delivery_days", orange_ramp, ".1f", " days", "Median days from purchase to doorstep"),
    "Late share": ("late_share", orange_ramp, ".1%", "", "Share of delivered orders that arrived late"),
    "Review score": ("review", list(reversed(orange_ramp)), ".2f", " stars", "Average review score out of 5"),
    "Orders": ("orders", blue_ramp, ",.0f", "", "Number of orders placed"),
}
with tab_map:
    with card("map"):
        head, switch = st.columns([1, 1], vertical_alignment="top")
        metric = switch.segmented_control("Map measure", list(map_metrics), default="Delivery time",
                                          label_visibility="collapsed", key="map_metric") or "Delivery time"
        col, ramp, fmt, suffix, label = map_metrics[metric]
        with head:
            chart_header(f"{metric} by customer state", label + (
                ". Darker means more orders." if metric == "Orders" else ". Darker means a worse experience."))

        by_state = data.groupby("state").agg(
            orders=("order_id", "size"), delivery_days=("delivery_days", "median"),
            late_share=("late", "mean"), review=("review_score", "mean")).reset_index()
        by_state["late_share"] = by_state["late_share"].astype(float)
        by_state["name"] = by_state["state"].map(state_names)

        map_col, rank_col = st.columns([7, 5], gap="large")
        with map_col:
            fig = px.choropleth(by_state, geojson=geo, locations="state", color=col, hover_name="name",
                                color_continuous_scale=ramp, custom_data=["orders"])
            fig.update_traces(
                marker_line_color="white", marker_line_width=1,
                hovertemplate=f"<b>%{{hovertext}}</b><br>{metric}: %{{z:{fmt}}}{suffix}"
                              "<br>%{customdata[0]:,} orders<extra></extra>")
            fig.update_geos(fitbounds="locations", visible=False, bgcolor="white")
            fig.update_coloraxes(colorbar=dict(
                title=None, orientation="h", thickness=8, len=0.45, x=0, xanchor="left", y=0.02, yanchor="bottom",
                tickformat={",.0f": ",", ".1f": ".0f"}.get(fmt, fmt), outlinewidth=0,
                ticksuffix=" d" if suffix == " days" else "", tickfont=dict(color=MUTED, size=11)))
            fig.update_layout(height=500, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white",
                              font=dict(family=FONT, color=INK), dragmode=False)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        with rank_col:
            # ranked bars stop big, empty states like Amazonas from looking more important than they are
            ranked = by_state[by_state["orders"] >= 30].sort_values(col, ascending=metric == "Review score")
            ranked = ranked.head(10).iloc[::-1]
            lead = ranked[col].iloc[-1]
            accent = BLUE if metric == "Orders" else ORANGE
            fig = go.Figure(go.Bar(
                x=ranked[col], y=ranked["name"], orientation="h",
                marker_color=[accent if v == lead else GREY for v in ranked[col]],
                text=[format(v, fmt) + (suffix if suffix != " stars" else "") for v in ranked[col]],
                textposition="outside", cliponaxis=False, textfont=dict(color=MUTED), customdata=ranked["orders"],
                hovertemplate=f"%{{y}}<br>%{{x:{fmt}}}{suffix}<br>%{{customdata:,}} orders<extra></extra>"))
            fig = bar_tidy(fig, 440)
            if metric == "Review score":
                fig.update_xaxes(range=[min(3.0, ranked[col].min() - 0.2), 5])
            st.markdown(f'<div class="chart-sub" style="margin-top:8px"><b style="color:#191919">'
                        f'{"Top" if metric == "Orders" else "Worst"} 10 states</b> · states with 30+ orders</div>',
                        unsafe_allow_html=True)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if metric == "Orders":
            takeaway("São Paulo alone places about four in ten orders. Big northern states like Amazonas fill "
                     "much of the map but place very few orders, so the ranked bars give the fairer comparison.")
        else:
            takeaway("Most sellers ship from São Paulo, so the further a customer lives from the Southeast, the "
                     "longer the wait and the worse the reviews. The North and Northeast fare worst.")

# ---------- Sales ----------
with tab_sales:
    with card("trend"):
        head, switch = st.columns([3, 1], vertical_alignment="top")
        sales_measure = switch.segmented_control("Sales measure", ["Orders", "Revenue"], default="Orders",
                                                 label_visibility="collapsed", key="sales_measure") or "Orders"
        with head:
            chart_header(f"{sales_measure} per month", "One point per calendar month")
        y = monthly["orders"] if sales_measure == "Orders" else monthly["revenue"]
        fig = go.Figure(go.Scatter(
            x=monthly.index, y=y, mode="lines+markers", line=dict(color=BLUE, width=2),
            marker=dict(size=8, color=BLUE, line=dict(color="white", width=2)),
            fill="tozeroy", fillcolor="rgba(37,125,224,0.08)",
            hovertemplate="%{x|%b %Y}<br>" + (
                "%{y:,} orders" if sales_measure == "Orders" else "R$ %{y:,.0f}") + "<extra></extra>"))
        bf = pd.Timestamp("2017-11-01")
        if bf in y.index:
            fig.add_annotation(x=bf, y=float(y[bf]), text="Black Friday", showarrow=True, arrowhead=0,
                               arrowcolor=AXIS, ax=0, ay=-28, font=dict(size=11.5, color=INK))
        fig = tidy(fig, 340)
        fig.update_yaxes(rangemode="tozero", tickformat="~s" if sales_measure == "Revenue" else ",",
                         tickprefix="R$ " if sales_measure == "Revenue" else "")
        fig.update_xaxes(dtick="M3", tickformat="%b<br>%Y")
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("Orders grew fast through 2017, peaked with Black Friday in November, then levelled off at about "
                 "6,500 to 7,000 a month in 2018.")

    left, right = st.columns([3, 2], gap="medium")
    with left, card("cats"):
        chart_header("Top 10 categories by revenue", "Category of the most expensive item in each order")
        cats = data.groupby("category").agg(revenue=("order_value", "sum"), n=("order_id", "size"))
        cats = cats.sort_values("revenue", ascending=False).head(10).iloc[::-1]
        share = cats["revenue"] / data["order_value"].sum()
        fig = go.Figure(go.Bar(
            x=cats["revenue"], y=cats.index, orientation="h",
            marker_color=[BLUE if c == cats.index[-1] else GREY for c in cats.index],
            text=[(f"R$ {v / 1e6:.1f}M" if v >= 1e6 else f"R$ {v / 1e3:.0f}K") + f" · {s:.0%}"
                  for v, s in zip(cats["revenue"], share)],
            textposition="outside", cliponaxis=False, textfont=dict(color=MUTED), customdata=cats["n"],
            hovertemplate="%{y}<br>R$ %{x:,.0f} from %{customdata:,} orders<extra></extra>"))
        fig = bar_tidy(fig, 380)
        fig.update_layout(margin=dict(r=110))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("No single category dominates. Health and beauty leads with under a tenth of revenue.")
    with right, card("pay"):
        chart_header("How customers pay", "Share of orders by main payment method")
        pay = data["payment_type"].value_counts(normalize=True)
        pay = pay[pay > 0.001].iloc[::-1]
        fig = go.Figure(go.Bar(
            x=pay.values, y=pay.index.str.capitalize(), orientation="h",
            marker_color=[BLUE if p == pay.index[-1] else GREY for p in pay.index],
            text=[f"{v:.0%}" for v in pay.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=MUTED), hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 220), width="stretch", config=no_toolbar)
        takeaway("Credit card leads by far. Boleto is a Brazilian bank slip, and about one in five orders uses it.")

# ---------- Delivery and reviews ----------
with tab_delivery:
    left, right = st.columns([7, 5], gap="medium")
    with left, card("timing"):
        chart_header("Average review by delivery timing", "Days early or late against the date promised at checkout")
        bins = [-1000, -14, -7, 0, 3, 7, 14, 1000]
        labels = ["15+ early", "8–14 early", "0–7 early", "1–3 late", "4–7 late", "8–14 late", "15+ late"]
        timed = delivered.dropna(subset=["days_late", "review_score"]).copy()
        timed["timing"] = pd.cut(timed["days_late"], bins=bins, labels=labels)
        tb = timed.groupby("timing", observed=False).agg(review=("review_score", "mean"),
                                                          n=("order_id", "size")).reset_index()
        tb = tb[tb["n"] > 0]
        fig = go.Figure(go.Bar(
            x=tb["timing"], y=tb["review"],
            marker_color=[BLUE if "early" in t else ORANGE for t in tb["timing"]],
            text=[f"{v:.1f}" for v in tb["review"]], textposition="outside", cliponaxis=False,
            textfont=dict(color=INK), customdata=tb["n"],
            hovertemplate="%{x}<br>%{y:.2f} stars from %{customdata:,} orders<extra></extra>"))
        fig = tidy(fig, 380)
        fig.update_yaxes(visible=False, range=[0, 5.3])
        fig.update_xaxes(tickfont=dict(color=INK, size=12))
        fig.update_layout(bargap=0.5)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("Blue bars arrived on time, orange bars arrived late. Reviews hold above 4 stars until the "
                 "promised date passes, then drop fast.")
    with right, card("stars"):
        chart_header("Star ratings, on time vs late", "Share of reviews that are negative, neutral or positive")
        rated = delivered.dropna(subset=["late", "review_score"]).copy()
        rated["when"] = rated["late"].map({True: "Late", False: "On time"})
        rated["mood"] = pd.cut(rated["review_score"], [0, 2, 3, 5], labels=["1–2 stars", "3 stars", "4–5 stars"])
        mix = rated.groupby(["when", "mood"], observed=False).size().reset_index(name="n")
        mix["share"] = mix["n"] / mix.groupby("when")["n"].transform("sum")
        fig = px.bar(mix, x="share", y="when", color="mood", orientation="h",
                     color_discrete_map={"1–2 stars": ORANGE, "3 stars": GREY, "4–5 stars": BLUE},
                     category_orders={"when": ["Late", "On time"], "mood": ["1–2 stars", "3 stars", "4–5 stars"]},
                     text=mix["share"].map(lambda v: f"{v:.0%}" if v >= 0.12 else ""))
        fig.update_traces(marker_line_color="white", marker_line_width=2, textposition="inside",
                          insidetextanchor="start", textfont_color="white", textangle=0,
                          hovertemplate="%{y}: %{x:.1%}<extra>%{fullData.name}</extra>")
        fig.update_traces(selector=dict(name="3 stars"), textfont_color=INK)
        fig = tidy(fig, 250)
        fig.update_layout(uniformtext=dict(minsize=12, mode="hide"))
        fig.update_traces(marker_cornerradius=0)
        fig.update_xaxes(showticklabels=False, linecolor="white")
        fig.update_yaxes(showgrid=False, tickfont=dict(color=INK, size=13))
        fig.update_layout(bargap=0.45)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if not rated.empty and rated["when"].eq("Late").any():
            neg = mix[(mix["mood"] == "1–2 stars")].set_index("when")["share"]
            takeaway(f"{neg.get('Late', 0):.0%} of late orders get 1 or 2 stars, against "
                     f"{neg.get('On time', 0):.0%} of on-time orders.")

# ---------- Repeat buyers ----------
with tab_repeat:
    if firsts.empty:
        st.info("Repeat buying is measured on first orders placed before March 2018, so each customer had 180 "
                "days to come back. Widen the date range to see it.")
    else:
        overall = firsts["came_back"].mean()
        left, right = st.columns(2, gap="medium")
        with left, card("rep_star"):
            chart_header("Came back, by review of the first order",
                         f"Share of first-time buyers who ordered again within 180 days. "
                         f"Line marks the overall {overall:.1%}")
            by_star = firsts.dropna(subset=["review_score"]).copy()
            by_star["stars"] = by_star["review_score"].round().astype(int).astype(str) + " ★"
            rs = by_star.groupby("stars").agg(rate=("came_back", "mean"), n=("order_id", "size")).reset_index()
            fig = go.Figure(go.Bar(
                x=rs["stars"], y=rs["rate"], marker_color=GREY,
                text=[f"{v:.1%}" for v in rs["rate"]], textposition="inside", insidetextanchor="start",
                textfont=dict(color=INK), customdata=rs["n"],
                hovertemplate="%{x}<br>%{y:.1%} came back, of %{customdata:,} buyers<extra></extra>"))
            fig.add_hline(y=overall, line_color=INK, line_width=1.5)
            fig = tidy(fig, 360)
            fig.update_yaxes(visible=False, range=[0, max(rs["rate"].max(), overall) * 1.25])
            fig.update_xaxes(tickfont=dict(color=INK, size=13))
            fig.update_layout(bargap=0.45)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
            takeaway("A happy first order barely changes the odds of a second one. Buyers who gave 1 star come "
                     "back about as often as those who gave 5.")
        with right, card("rep_cat"):
            chart_header("Came back, by first category",
                         "The 12 categories with the most first orders. Blue is above the overall rate")
            top12 = firsts["category"].value_counts().head(12).index
            cr = firsts[firsts["category"].isin(top12)].groupby("category").agg(
                rate=("came_back", "mean"), n=("order_id", "size")).sort_values("rate")
            fig = go.Figure(go.Bar(
                x=cr["rate"], y=cr.index, orientation="h",
                marker_color=[BLUE if v > overall else GREY for v in cr["rate"]],
                text=[f"{v:.1%}" for v in cr["rate"]], textposition="outside", cliponaxis=False,
                textfont=dict(color=MUTED), customdata=cr["n"],
                hovertemplate="%{y}<br>%{x:.1%} came back, of %{customdata:,} buyers<extra></extra>"))
            st.plotly_chart(bar_tidy(fig, 360), width="stretch", config=no_toolbar)
            takeaway("What people buy matters more than how the order went. Home goods like bed and bath bring "
                     "people back. Gifts, toys and phones are mostly bought once.")
        late_rate = firsts[firsts["late"] == True]["came_back"].mean()  # noqa: E712
        ontime_rate = firsts[firsts["late"] == False]["came_back"].mean()  # noqa: E712
        st.markdown(f'<div class="foot">Based on {len(firsts):,} first orders placed before March 2018. '
                    f'Came back after a late first order: {pct(late_rate)}. After an on-time one: '
                    f'{pct(ontime_rate)}.</div>', unsafe_allow_html=True)

# ---------- Data quality ----------
with tab_quality:
    left, right = st.columns(2, gap="medium")
    with left, card("who"):
        chart_header("Buyers vs sellers in the top states", "Share of orders by where the customer and seller are")
        cust = data["state"].value_counts(normalize=True)
        sell = data["seller_state"].value_counts(normalize=True)
        top_states = cust.head(6).index.tolist()
        both = pd.DataFrame({
            "state": top_states * 2,
            "who": ["Customers"] * len(top_states) + ["Sellers"] * len(top_states),
            "share": [cust.get(s, 0) for s in top_states] + [sell.get(s, 0) for s in top_states],
        })
        fig = px.bar(both, x="state", y="share", color="who", barmode="group",
                     color_discrete_map={"Customers": GREY, "Sellers": DARK_GREY},
                     text=both["share"].map(lambda v: f"{v:.0%}"))
        fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=MUTED),
                          hovertemplate="%{x}: %{y:.1%}<extra>%{fullData.name}</extra>")
        fig = tidy(fig, 340)
        fig.update_layout(uniformtext=dict(minsize=11, mode="show"))
        fig.update_yaxes(visible=False)
        fig.update_xaxes(tickfont=dict(color=INK))
        fig.update_layout(bargap=0.35, bargroupgap=0.12)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("Seven in ten orders ship from a São Paulo seller, so results describe one marketplace that "
                 "leans on the Southeast. That is a selection bias.")
    with right, card("missing"):
        chart_header("Missing values, by field", "Share of orders with no value recorded")
        missing = pd.Series({
            "Delivery date": data["delivery_days"].isna().mean(),
            "Review score": data["review_score"].isna().mean(),
            "Product category": (data["category"].isna() | (data["category"] == "unknown")).mean(),
            "Seller state": data["seller_state"].isna().mean(),
            "Order value": data["order_value"].isna().mean(),
        }).sort_values()
        fig = go.Figure(go.Bar(
            x=missing.values, y=missing.index, orientation="h",
            marker_color=[DARK_GREY if v == missing.max() else GREY for v in missing.values],
            text=[f"{v:.1%}" for v in missing.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=MUTED), hovertemplate="%{y}: %{x:.1%} missing<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 300), width="stretch", config=no_toolbar)
        takeaway("Gaps are small. Missing delivery dates are mostly orders that were cancelled or never shipped, "
                 "so they drop out of the delivery charts.")

    with card("table"):
        chart_header("Orders", "The records behind every chart, filtered by the sidebar")
        show = data[["order_id", "purchase_date", "state", "category", "order_value", "status", "delivery_days",
                     "late", "review_score"]].sort_values("purchase_date", ascending=False)
        st.dataframe(
            show, width="stretch", height=340, hide_index=True,
            column_config={
                "order_id": "Order", "state": "State", "category": "Category", "status": "Status",
                "purchase_date": st.column_config.DatetimeColumn("Purchased", format="D MMM YYYY"),
                "order_value": st.column_config.NumberColumn("Value (R$)", format="%.2f"),
                "delivery_days": st.column_config.NumberColumn("Days to deliver", format="%.1f"),
                "late": st.column_config.CheckboxColumn("Late"),
                "review_score": st.column_config.NumberColumn("Review", format="%d ★"),
            })
        st.download_button("Download CSV", show.to_csv(index=False), file_name="olist_orders_filtered.csv",
                           mime="text/csv")
        with st.expander("Known limits of this data"):
            st.markdown(
                "- **Selection bias:** this is one marketplace, and most of its sellers are in São Paulo. "
                "It does not stand for all Brazilian online shopping.\n"
                "- **Measurement bias:** a customer who bought from another shop does not show up as coming back. "
                "Reviews are only asked for after delivery, and most happy buyers leave 5 stars.\n"
                "- **Time window:** the data ends in August 2018, so only first orders up to February 2018 "
                "have the full 180 days to return. Later ones are left out of the repeat charts.")
