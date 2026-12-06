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
TEXT = "#374151"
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
:root { --ink: #191919; --text: #374151; --line: #E3E6EA; --plane: #F6F7F9; }
.block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1320px; }
header[data-testid="stHeader"] { background: transparent; }

div[class*="st-key-card_"] {
  background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px;
  box-shadow: 0 1px 2px rgba(16,24,40,0.04), 0 1px 3px rgba(16,24,40,0.04);
  padding: 22px 24px 20px 24px;
}

.top { display: flex; justify-content: space-between; align-items: center; gap: 24px; margin-bottom: 20px; }
.page-title { font-size: 2.2rem; font-weight: 700; color: var(--ink); margin: 0 0 6px 0; line-height: 1.15;
  letter-spacing: -0.02em; text-wrap: balance; }
.page-sub { font-size: 1.1rem; color: var(--text); margin: 0; text-wrap: pretty; }
.scope-chip { font-size: 1rem; font-weight: 500; color: var(--ink); background: #FFFFFF;
  border: 1px solid var(--line); border-radius: 999px; padding: 8px 16px; white-space: nowrap; }

.kpis { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px; margin-bottom: 24px; }
.tile { background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px;
  box-shadow: 0 1px 2px rgba(16,24,40,0.04); min-width: 0; }
.tile-label { font-size: 1rem; color: var(--text); font-weight: 500; }
.tile-value { font-size: 2.2rem; font-weight: 700; color: var(--ink); margin-top: 6px; line-height: 1.1;
  letter-spacing: -0.01em; }
.hero { background: #0E3D7E; border-color: #0E3D7E; }
.hero .tile-label { color: #E3EEFB; }
.hero .tile-value { color: #FFFFFF; }

.chart-title { font-size: 1.2rem; font-weight: 650; color: var(--ink); margin: 0 0 8px 0; text-wrap: balance; }
.chart-title.small { font-size: 1.05rem; margin-top: 6px; }
.takeaway { background: var(--plane); border-radius: 10px; padding: 12px 16px; font-size: 1.02rem; color: #1F2937;
  line-height: 1.5; text-wrap: pretty; margin-top: 6px; }

.stTabs [role="tablist"] { gap: 6px; background: #EBEEF2; padding: 5px; border-radius: 12px; width: fit-content;
  border-bottom: none; margin-bottom: 16px; }
.stTabs [role="tab"] { padding: 8px 18px; border-radius: 9px; height: auto; border-bottom: none !important; }
.stTabs [role="tab"] p { font-size: 1.05rem; font-weight: 500; color: var(--text); }
.stTabs [role="tab"][aria-selected="true"] { background: #FFFFFF; box-shadow: 0 1px 2px rgba(16,24,40,0.08); }
.stTabs [role="tab"][aria-selected="true"] p { color: var(--ink); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"],
.stTabs .react-aria-SelectionIndicator { display: none !important; }

[data-testid="stSidebar"] { border-right: 1px solid var(--line); }
[data-testid="stSidebar"] label p { font-size: 1rem; font-weight: 500; }
[data-baseweb="select"] *, [data-baseweb="tag"] *, [data-testid="stSidebar"] input,
[data-testid="stSidebar"] input::placeholder { font-size: 1rem !important; }
[data-testid="stButtonGroup"] button p, .stButton button p, .stDownloadButton button p { font-size: 1rem; }
[data-testid="stExpander"] summary p { font-size: 1rem; }
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {
  font-size: 0.95rem !important; }
.top > div:first-child { flex: 1; min-width: 0; }
.tile-value { white-space: nowrap; }
.brand { display: flex; align-items: center; gap: 12px; margin: 0 0 22px 0; }
.brand-mark { width: 38px; height: 38px; border-radius: 10px; background: #0E3D7E; color: #fff; display: flex;
  align-items: center; justify-content: center; font-weight: 700; font-size: 1.05rem; }
.brand-name { font-weight: 700; font-size: 1.15rem; color: var(--ink); }
.glossary { font-size: 1rem; color: var(--text); line-height: 1.5; }
.glossary p { margin: 0 0 10px 0; }
.glossary b { color: var(--ink); font-weight: 600; }
@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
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
        margin=dict(l=4, r=16, t=34, b=4),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family=FONT, size=14, color=INK),
        hoverlabel=dict(bgcolor="white", font_size=14, font_family=FONT, bordercolor="#E3E6EA"),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None,
                    font=dict(color=TEXT, size=14)),
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, ticks="", title=None, tickfont=dict(color=TEXT, size=14))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zeroline=False, title=None, tickfont=dict(color=TEXT, size=14))
    fig.update_traces(selector=dict(type="bar"), marker_cornerradius=4, textfont_size=14)
    return fig


def bar_tidy(fig, height):
    # horizontal bars with the value at the tip, so the value axis can go
    fig = tidy(fig, height)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color=INK, size=14))
    fig.update_layout(bargap=0.34, margin=dict(r=72))
    return fig


def chart_title(text, small=False):
    st.markdown(f'<div class="chart-title{" small" if small else ""}">{text}</div>', unsafe_allow_html=True)


def takeaway(text):
    st.markdown(f'<div class="takeaway">{text}</div>', unsafe_allow_html=True)


def card(key):
    return st.container(key=f"card_{key}")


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
    st.markdown('<div class="brand"><div class="brand-mark">O</div><div class="brand-name">Olist Insights</div></div>',
                unsafe_allow_html=True)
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
    cat_pick = st.multiselect("Product category", sorted(top_cats), placeholder="All categories", key="f_cats")
    st.button("Reset filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.markdown('<div class="glossary"><p><b>Late:</b> arrived after the promised date.</p>'
                '<p><b>Came back:</b> ordered again within 180 days of a first order.</p></div>',
                unsafe_allow_html=True)

data = pool[(pool["month"] >= start) & (pool["month"] <= end)]
if state_pick != "All states":
    data = data[data["state"] == state_pick]
if cat_pick:
    data = data[data["category"].isin(cat_pick)]

scope = state_names.get(state_pick, "Brazil") if state_pick != "All states" else (
    ", ".join(region_pick) if region_pick else "All of Brazil")
st.markdown(
    f'<div class="page-title">What keeps online shoppers coming back?</div>'
    f'<div class="top"><p class="page-sub">About 99,000 orders from a Brazilian online marketplace.</p>'
    f'<div class="scope-chip">{scope} · {start:%b %Y} to {end:%b %Y}</div></div>', unsafe_allow_html=True)

if data.empty:
    st.warning("No orders match these filters. Widen the date range or press Reset filters.")
    st.stop()

delivered = data[data["status"] == "delivered"]
firsts = data[data["first_order"] & data["full_window"]]

# ---------- KPI row ----------
came_back = firsts["came_back"].mean() if len(firsts) else float("nan")
tiles = [
    ("Orders", f"{len(data):,}"),
    ("Revenue", f"R$&nbsp;{data['order_value'].sum() / 1e6:,.1f}M"),
    ("Late deliveries", pct(delivered["late"].mean() if len(delivered) else float("nan"))),
    ("Average review", f"{data['review_score'].mean():.1f} ★" if data["review_score"].notna().any() else "–"),
]
st.markdown(
    '<div class="kpis">'
    f'<div class="tile hero"><div class="tile-label">Came back within 180 days</div>'
    f'<div class="tile-value">{pct(came_back)}</div></div>'
    + "".join(f'<div class="tile"><div class="tile-label">{label}</div><div class="tile-value">{value}</div></div>'
              for label, value in tiles)
    + "</div>", unsafe_allow_html=True)

tab_map, tab_sales, tab_delivery, tab_repeat, tab_quality = st.tabs(
    ["Map", "Sales", "Delivery and reviews", "Repeat buyers", "Data quality"])

# ---------- Map ----------
map_metrics = {
    "Delivery time": ("delivery_days", orange_ramp, ".1f", " days", "Median delivery time by state"),
    "Late share": ("late_share", orange_ramp, ".1%", "", "Share of orders delivered late, by state"),
    "Review score": ("review", list(reversed(orange_ramp)), ".2f", " stars", "Average review score by state"),
    "Orders": ("orders", blue_ramp, ",.0f", "", "Orders by state"),
}
with tab_map:
    with card("map"):
        head, switch = st.columns([2, 3], vertical_alignment="center")
        metric = switch.segmented_control("Map measure", list(map_metrics), default="Delivery time",
                                          label_visibility="collapsed", key="map_metric") or "Delivery time"
        col, ramp, fmt, suffix, title = map_metrics[metric]
        with head:
            chart_title(title)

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
                title=None, orientation="h", thickness=10, len=0.5, x=0, xanchor="left", y=0.02, yanchor="bottom",
                tickformat={",.0f": ",", ".1f": ".0f"}.get(fmt, fmt), outlinewidth=0,
                ticksuffix=" days" if suffix == " days" else "", tickfont=dict(color=TEXT, size=13)))
            fig.update_layout(height=500, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white",
                              font=dict(family=FONT, color=INK), dragmode=False)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        with rank_col:
            # ranked bars stop big, empty states like Amazonas from looking more important than they are
            ranked = by_state[by_state["orders"] >= 30].sort_values(col, ascending=metric == "Review score")
            ranked = ranked.head(10).iloc[::-1]
            lead = ranked[col].iloc[-1]
            accent = BLUE if metric == "Orders" else ORANGE
            chart_title("Top 10 states" if metric == "Orders" else "Worst 10 states", small=True)
            fig = go.Figure(go.Bar(
                x=ranked[col], y=ranked["name"], orientation="h",
                marker_color=[accent if v == lead else GREY for v in ranked[col]],
                text=[format(v, fmt) + (suffix if suffix != " stars" else "") for v in ranked[col]],
                textposition="outside", cliponaxis=False, textfont=dict(color=INK), customdata=ranked["orders"],
                hovertemplate=f"%{{y}}<br>%{{x:{fmt}}}{suffix}<br>%{{customdata:,}} orders<extra></extra>"))
            fig = bar_tidy(fig, 450)
            fig.update_layout(margin=dict(r=90))
            if metric == "Review score":
                fig.update_xaxes(range=[min(3.0, ranked[col].min() - 0.2), 5])
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if metric == "Orders":
            takeaway("São Paulo places about 4 in 10 orders. Big northern states fill the map but order very little.")
        else:
            takeaway("Darker is worse. Most sellers are in São Paulo, so the North and Northeast wait longest.")

# ---------- Sales ----------
with tab_sales:
    monthly = data.groupby("month").agg(orders=("order_id", "size"), revenue=("order_value", "sum"))
    with card("trend"):
        head, switch = st.columns([3, 1], vertical_alignment="center")
        sales_measure = switch.segmented_control("Sales measure", ["Orders", "Revenue"], default="Orders",
                                                 label_visibility="collapsed", key="sales_measure") or "Orders"
        with head:
            chart_title(f"{sales_measure} per month")
        y = monthly["orders"] if sales_measure == "Orders" else monthly["revenue"]
        fig = go.Figure(go.Scatter(
            x=monthly.index, y=y, mode="lines+markers", line=dict(color=BLUE, width=2.5),
            marker=dict(size=9, color=BLUE, line=dict(color="white", width=2)),
            fill="tozeroy", fillcolor="rgba(37,125,224,0.08)",
            hovertemplate="%{x|%b %Y}<br>" + (
                "%{y:,} orders" if sales_measure == "Orders" else "R$ %{y:,.0f}") + "<extra></extra>"))
        bf = pd.Timestamp("2017-11-01")
        if bf in y.index:
            fig.add_annotation(x=bf, y=float(y[bf]), text="Black Friday", showarrow=True, arrowhead=0,
                               arrowcolor=AXIS, ax=0, ay=-30, font=dict(size=14, color=INK))
        fig = tidy(fig, 360)
        fig.update_yaxes(rangemode="tozero", tickformat="~s" if sales_measure == "Revenue" else ",",
                         tickprefix="R$ " if sales_measure == "Revenue" else "")
        fig.update_xaxes(dtick="M3", tickformat="%b<br>%Y")
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("Fast growth through 2017, a Black Friday peak, then a steady 6,500 to 7,000 orders a month.")

    left, right = st.columns([3, 2], gap="medium")
    with left, card("cats"):
        chart_title("Top 10 categories by revenue")
        cats = data.groupby("category").agg(revenue=("order_value", "sum"), n=("order_id", "size"))
        cats = cats.sort_values("revenue", ascending=False).head(10).iloc[::-1]
        fig = go.Figure(go.Bar(
            x=cats["revenue"], y=cats.index, orientation="h",
            marker_color=[BLUE if c == cats.index[-1] else GREY for c in cats.index],
            text=[f"R$ {v / 1e6:.1f}M" if v >= 1e6 else f"R$ {v / 1e3:.0f}K" for v in cats["revenue"]],
            textposition="outside", cliponaxis=False, textfont=dict(color=INK), customdata=cats["n"],
            hovertemplate="%{y}<br>R$ %{x:,.0f} from %{customdata:,} orders<extra></extra>"))
        fig = bar_tidy(fig, 420)
        fig.update_layout(margin=dict(r=80))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
    with right, card("pay"):
        chart_title("How customers pay")
        pay = data["payment_type"].value_counts(normalize=True)
        pay = pay[pay > 0.001].iloc[::-1]
        fig = go.Figure(go.Bar(
            x=pay.values, y=pay.index.str.capitalize(), orientation="h",
            marker_color=[BLUE if p == pay.index[-1] else GREY for p in pay.index],
            text=[f"{v:.0%}" for v in pay.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=INK), hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 260), width="stretch", config=no_toolbar)
        takeaway("Boleto is a Brazilian bank slip paid in cash or online.")

# ---------- Delivery and reviews ----------
with tab_delivery:
    left, right = st.columns([7, 5], gap="medium")
    with left, card("timing"):
        chart_title("Average review vs days early or late")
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
            text=[f"{v:.1f} ★" for v in tb["review"]], textposition="outside", cliponaxis=False,
            textfont=dict(color=INK), customdata=tb["n"],
            hovertemplate="%{x}<br>%{y:.2f} stars from %{customdata:,} orders<extra></extra>"))
        fig = tidy(fig, 400)
        fig.update_yaxes(visible=False, range=[0, 5.3])
        fig.update_xaxes(tickfont=dict(color=INK, size=14))
        fig.update_layout(bargap=0.45)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("On time (blue) averages over 4 stars. Late (orange) drops fast.")
    with right, card("stars"):
        chart_title("Bad reviews, on time vs late")
        rated = delivered.dropna(subset=["late", "review_score"]).copy()
        rated["when"] = rated["late"].map({True: "Late", False: "On time"})
        rated["mood"] = pd.cut(rated["review_score"], [0, 2, 3, 5], labels=["1–2 ★", "3 ★", "4–5 ★"])
        mix = rated.groupby(["when", "mood"], observed=False).size().reset_index(name="n")
        mix["share"] = mix["n"] / mix.groupby("when")["n"].transform("sum")
        fig = px.bar(mix, x="share", y="when", color="mood", orientation="h",
                     color_discrete_map={"1–2 ★": ORANGE, "3 ★": GREY, "4–5 ★": BLUE},
                     category_orders={"when": ["Late", "On time"], "mood": ["1–2 ★", "3 ★", "4–5 ★"]},
                     text=mix["share"].map(lambda v: f"{v:.0%}" if v >= 0.12 else ""))
        fig.update_traces(marker_line_color="white", marker_line_width=2, textposition="inside",
                          insidetextanchor="start", textfont_color="white", textangle=0,
                          hovertemplate="%{y}: %{x:.1%}<extra>%{fullData.name}</extra>")
        fig.update_traces(selector=dict(name="3 ★"), textfont_color=INK)
        fig = tidy(fig, 270)
        fig.update_traces(marker_cornerradius=0, textfont_size=15)
        fig.update_layout(uniformtext=dict(minsize=14, mode="hide"), bargap=0.4)
        fig.update_xaxes(showticklabels=False, linecolor="white")
        fig.update_yaxes(showgrid=False, tickfont=dict(color=INK, size=15))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if not rated.empty and rated["when"].eq("Late").any():
            neg = mix[(mix["mood"] == "1–2 ★")].set_index("when")["share"]
            takeaway(f"{neg.get('Late', 0):.0%} of late orders get 1 or 2 stars. "
                     f"Only {neg.get('On time', 0):.0%} of on-time orders do.")

# ---------- Repeat buyers ----------
with tab_repeat:
    if firsts.empty:
        st.info("Repeat buying needs first orders placed before March 2018. Widen the date range to see it.")
    else:
        overall = firsts["came_back"].mean()
        left, right = st.columns(2, gap="medium")
        with left, card("rep_star"):
            chart_title("Came back, by first review")
            by_star = firsts.dropna(subset=["review_score"]).copy()
            by_star["stars"] = by_star["review_score"].round().astype(int).astype(str) + " ★"
            rs = by_star.groupby("stars").agg(rate=("came_back", "mean"), n=("order_id", "size")).reset_index()
            fig = go.Figure(go.Bar(
                x=rs["stars"], y=rs["rate"], marker_color=GREY,
                text=[f"{v:.1%}" for v in rs["rate"]], textposition="inside", insidetextanchor="start",
                textfont=dict(color=INK), customdata=rs["n"],
                hovertemplate="%{x}<br>%{y:.1%} came back, of %{customdata:,} buyers<extra></extra>"))
            fig.add_hline(y=overall, line_color=INK, line_width=1.5)
            fig = tidy(fig, 380)
            fig.update_yaxes(visible=False, range=[0, max(rs["rate"].max(), overall) * 1.2])
            fig.update_xaxes(tickfont=dict(color=INK, size=15))
            fig.update_layout(bargap=0.4)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
            takeaway(f"Black line = all buyers ({overall:.1%}). 1-star and 5-star buyers return about equally.")
        with right, card("rep_cat"):
            chart_title("Came back, by first category")
            top12 = firsts["category"].value_counts().head(10).index
            cr = firsts[firsts["category"].isin(top12)].groupby("category").agg(
                rate=("came_back", "mean"), n=("order_id", "size")).sort_values("rate")
            fig = go.Figure(go.Bar(
                x=cr["rate"], y=cr.index, orientation="h",
                marker_color=[BLUE if v > overall else GREY for v in cr["rate"]],
                text=[f"{v:.1%}" for v in cr["rate"]], textposition="outside", cliponaxis=False,
                textfont=dict(color=INK), customdata=cr["n"],
                hovertemplate="%{y}<br>%{x:.1%} came back, of %{customdata:,} buyers<extra></extra>"))
            st.plotly_chart(bar_tidy(fig, 380), width="stretch", config=no_toolbar)
            takeaway("Blue beats the average. Home goods bring people back. Gifts and phones don't.")

# ---------- Data quality ----------
with tab_quality:
    left, right = st.columns(2, gap="medium")
    with left, card("who"):
        chart_title("Where buyers and sellers are")
        cust = data["state"].value_counts(normalize=True)
        sell = data["seller_state"].value_counts(normalize=True)
        top_states = cust.head(5).index.tolist()
        both = pd.DataFrame({
            "state": top_states * 2,
            "who": ["Buyers"] * len(top_states) + ["Sellers"] * len(top_states),
            "share": [cust.get(s, 0) for s in top_states] + [sell.get(s, 0) for s in top_states],
        })
        fig = px.bar(both, x="state", y="share", color="who", barmode="group",
                     color_discrete_map={"Buyers": GREY, "Sellers": DARK_GREY},
                     text=both["share"].map(lambda v: f"{v:.0%}"))
        fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=INK),
                          hovertemplate="%{x}: %{y:.1%}<extra>%{fullData.name}</extra>")
        fig = tidy(fig, 360)
        fig.update_layout(uniformtext=dict(minsize=14, mode="show"), bargap=0.3, bargroupgap=0.12)
        fig.update_yaxes(visible=False)
        fig.update_xaxes(tickfont=dict(color=INK, size=15))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        takeaway("7 in 10 orders ship from São Paulo. This is one marketplace, not all of Brazil.")
    with right, card("missing"):
        chart_title("Missing values")
        missing = pd.Series({
            "Delivery date": data["delivery_days"].isna().mean(),
            "Category": (data["category"].isna() | (data["category"] == "unknown")).mean(),
            "Review": data["review_score"].isna().mean(),
            "Order value": data["order_value"].isna().mean(),
        }).sort_values()
        fig = go.Figure(go.Bar(
            x=missing.values, y=missing.index, orientation="h",
            marker_color=[DARK_GREY if v == missing.max() else GREY for v in missing.values],
            text=[f"{v:.1%}" for v in missing.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=INK), hovertemplate="%{y}: %{x:.1%} missing<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 300), width="stretch", config=no_toolbar)
        takeaway("Gaps are small. Missing delivery dates are mostly cancelled orders.")

    with card("table"):
        chart_title("Order records")
        show = data[["order_id", "purchase_date", "state", "category", "order_value", "status", "delivery_days",
                     "late", "review_score"]].sort_values("purchase_date", ascending=False)
        st.dataframe(
            show, width="stretch", height=360, hide_index=True,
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
                "- **Selection bias:** one marketplace, with most sellers in São Paulo.\n"
                "- **Measurement bias:** a buyer who switched to another shop still counts as lost.\n"
                "- **Time window:** data ends Aug 2018, so only first orders up to Feb 2018 count for repeat buying.\n"
                "- **Source:** Olist Brazilian E-Commerce Public Dataset on Kaggle. Prices in Brazilian reais (R$).")
