import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Olist E-Commerce Dashboard", layout="wide", initial_sidebar_state="expanded")

# Okabe-Ito blue and orange, checked for the common types of colour blindness
BLUE = "#0072B2"
ORANGE = "#D55E00"
GREY = "#D3D6DB"
DARK_GREY = "#3F4652"
TEXT = "#1B1F24"
MUTED = "#6B7280"
FONT = "Inter, -apple-system, Segoe UI, Arial, sans-serif"
blue_ramp = ["#E3EEF7", "#A9CBE6", "#5C9FD0", "#0072B2", "#00446B"]
orange_ramp = ["#FDEBDD", "#F8B98B", "#E8823F", "#C25400", "#7A3300"]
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
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select, textarea { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px; }
.eyebrow { font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #6B7280; margin-bottom: 0.2rem; }
.page-title { font-size: 1.9rem; font-weight: 700; color: #1B1F24; margin: 0 0 0.25rem 0; line-height: 1.2; text-wrap: balance; }
.page-sub { font-size: 0.95rem; color: #6B7280; margin-bottom: 1.4rem; max-width: 760px; text-wrap: pretty; }
.kpi-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 1.2rem; }
.kpi { border: 1px solid #E4E7EB; border-radius: 8px; padding: 14px 16px; background: #FFFFFF; }
.kpi-label { font-size: 0.78rem; color: #6B7280; font-weight: 500; }
.kpi-value { font-size: 1.65rem; font-weight: 650; color: #1B1F24; margin-top: 2px; font-variant-numeric: tabular-nums; }
.kpi-note { font-size: 0.75rem; color: #8A919B; margin-top: 2px; }
.chart-title { font-size: 1rem; font-weight: 600; color: #1B1F24; margin: 0.1rem 0 0 0; text-wrap: balance; }
.chart-sub { font-size: 0.82rem; color: #6B7280; margin: 0.1rem 0 0.4rem 0; text-wrap: pretty; }
.insight { font-size: 0.85rem; color: #4B5563; border-left: 3px solid #E4E7EB; padding: 2px 0 2px 10px; margin-top: 0.2rem; text-wrap: pretty; }
.side-note { font-size: 0.78rem; color: #6B7280; line-height: 1.5; }
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid #E4E7EB; }
.stTabs [data-baseweb="tab"] { padding: 0.6rem 0; font-weight: 500; }
[data-testid="stSidebar"] h3 { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; color: #6B7280; }
@media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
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
        margin=dict(l=8, r=24, t=36, b=8),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family=FONT, size=12.5, color=TEXT),
        hoverlabel=dict(bgcolor="white", font_size=12.5, font_family=FONT, bordercolor="#E4E7EB"),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None,
                    font=dict(color=MUTED)),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E4E7EB", ticks="", title=None, tickfont=dict(color=MUTED))
    fig.update_yaxes(showgrid=True, gridcolor="#F0F1F3", zeroline=False, title=None, tickfont=dict(color=MUTED))
    return fig


def bar_tidy(fig, height):
    # horizontal bars with labels at the ends, so the value axis can go
    fig = tidy(fig, height)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
    fig.update_layout(bargap=0.3, margin=dict(r=56))
    return fig


def chart_header(title, sub=None):
    st.markdown(f'<div class="chart-title">{title}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="chart-sub">{sub}</div>', unsafe_allow_html=True)


def insight(text):
    st.markdown(f'<div class="insight">{text}</div>', unsafe_allow_html=True)


orders = load_data()
geo, state_names = load_states()
months = sorted(orders["month"].unique())

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### Filters")
    start, end = st.select_slider("Purchase month", options=months, value=(months[0], months[-1]),
                                  format_func=lambda m: pd.Timestamp(m).strftime("%b %Y"))
    region_pick = st.multiselect("Region", list(regions), placeholder="All regions")
    pool = orders[orders["region"].isin(region_pick)] if region_pick else orders
    state_options = sorted(pool["state"].unique(), key=lambda s: state_names.get(s, s))
    state_pick = st.selectbox("State", ["All states"] + state_options,
                              format_func=lambda s: s if s == "All states" else f"{state_names.get(s, s)} ({s})")
    top_cats = orders["category"].value_counts().head(20).index.tolist()
    cat_pick = st.multiselect("Product category", sorted(top_cats), placeholder="All categories",
                              help="The 20 most ordered categories. Leave empty to include every category.")
    st.divider()
    st.markdown(
        '<div class="side-note"><b>Late</b> means the parcel arrived after the date Olist promised at '
        'checkout.<br><br><b>Came back</b> means the customer placed another order within 180 days of '
        'their first one.<br><br>Data: Olist Brazilian E-Commerce Public Dataset, via Kaggle. About 99,000 '
        'orders from Jan 2017 to Aug 2018. Prices are in Brazilian reais (R$).</div>', unsafe_allow_html=True)

data = pool[(pool["month"] >= start) & (pool["month"] <= end)]
if state_pick != "All states":
    data = data[data["state"] == state_pick]
if cat_pick:
    data = data[data["category"].isin(cat_pick)]

scope = state_names.get(state_pick, "Brazil") if state_pick != "All states" else (
    ", ".join(region_pick) if region_pick else "All of Brazil")
st.markdown(f'<div class="eyebrow">Olist marketplace · {scope}</div>', unsafe_allow_html=True)
st.markdown('<div class="page-title">What keeps online shoppers coming back?</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">About 99,000 orders from a Brazilian online marketplace, followed from '
            'checkout to delivery, review and the next purchase.</div>', unsafe_allow_html=True)

if data.empty:
    st.warning("No orders match these filters. Widen the date range or clear a filter.")
    st.stop()

delivered = data[data["status"] == "delivered"]
firsts = data[data["first_order"] & data["full_window"]]

# ---------- KPI row ----------
revenue = data["order_value"].sum()
late_share = delivered["late"].mean() if len(delivered) else float("nan")
avg_review = data["review_score"].mean()
came_back = firsts["came_back"].mean() if len(firsts) else float("nan")


def pct(v):
    return "–" if pd.isna(v) else f"{v:.1%}"


kpis = [
    ("Orders", f"{len(data):,}", f"from {data['customer_id'].nunique():,} customers"),
    ("Revenue", f"R$ {revenue / 1e6:,.1f}M", f"median order R$ {data['order_value'].median():,.0f}"),
    ("Late deliveries", pct(late_share), "of delivered orders"),
    ("Average review", f"{avg_review:.2f} / 5" if pd.notna(avg_review) else "–", "stars"),
    ("Came back", pct(came_back), "within 180 days of a first order"),
]
st.markdown('<div class="kpi-grid">' + "".join(
    f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
    f'<div class="kpi-note">{note}</div></div>' for label, value, note in kpis) + "</div>",
    unsafe_allow_html=True)

tab_map, tab_sales, tab_delivery, tab_repeat, tab_quality = st.tabs(
    ["Map", "Sales", "Delivery and reviews", "Repeat buyers", "Data quality"])

# ---------- Map ----------
map_metrics = {
    "Orders": ("orders", blue_ramp, ",.0f", "", "Number of orders"),
    "Delivery time": ("delivery_days", orange_ramp, ".1f", " days", "Median days from purchase to doorstep"),
    "Late share": ("late_share", orange_ramp, ".1%", "", "Share of delivered orders that arrived late"),
    "Review score": ("review", list(reversed(orange_ramp)), ".2f", " stars", "Average review score out of 5"),
}
with tab_map:
    with st.container(border=True):
        head, switch = st.columns([2, 3], vertical_alignment="center")
        metric = switch.segmented_control("Map measure", list(map_metrics), default="Delivery time",
                                          label_visibility="collapsed") or "Delivery time"
        col, ramp, fmt, suffix, label = map_metrics[metric]
        with head:
            chart_header(f"{metric} by customer state", label + (
                ". Darker means more orders" if metric == "Orders" else ". Darker means a worse experience"))

        by_state = data.groupby("state").agg(
            orders=("order_id", "size"), delivery_days=("delivery_days", "median"),
            late_share=("late", "mean"), review=("review_score", "mean")).reset_index()
        by_state["late_share"] = by_state["late_share"].astype(float)
        by_state["name"] = by_state["state"].map(state_names)

        map_col, rank_col = st.columns([3, 2], gap="medium")
        with map_col:
            fig = px.choropleth(by_state, geojson=geo, locations="state", color=col, hover_name="name",
                                color_continuous_scale=ramp, custom_data=["orders"])
            fig.update_traces(
                marker_line_color="white", marker_line_width=0.8,
                hovertemplate=f"<b>%{{hovertext}}</b><br>{metric}: %{{z:{fmt}}}{suffix}"
                              "<br>%{customdata[0]:,} orders<extra></extra>")
            fig.update_geos(fitbounds="geojson" if state_pick == "All states" and not region_pick else "locations",
                            visible=False, bgcolor="white")
            fig.update_coloraxes(colorbar=dict(title=None, tickformat={",.0f": ",", ".1f": ".0f"}.get(fmt, fmt),
                                               ticksuffix=suffix if suffix == " days" else "", thickness=10,
                                               len=0.5, x=0.98, xanchor="right", outlinewidth=0,
                                               tickfont=dict(color=MUTED)))
            fig.update_layout(height=470, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white",
                              font=dict(family=FONT, color=TEXT))
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        with rank_col:
            # the ranked bars stop big empty states like Amazonas from looking more important than they are
            ranked = by_state[by_state["orders"] >= 30].sort_values(col, ascending=metric == "Review score")
            ranked = ranked.head(12).iloc[::-1]
            worst = ranked[col].iloc[-1]
            fig = go.Figure(go.Bar(
                x=ranked[col], y=ranked["name"], orientation="h",
                marker_color=[(BLUE if metric == "Orders" else ORANGE) if v == worst else GREY for v in ranked[col]],
                text=[format(v, fmt) + (suffix if suffix != " stars" else "") for v in ranked[col]],
                textposition="outside", cliponaxis=False, textfont=dict(color=MUTED), customdata=ranked["orders"],
                hovertemplate=f"%{{y}}<br>%{{x:{fmt}}}{suffix}<br>%{{customdata:,}} orders<extra></extra>"))
            fig = bar_tidy(fig, 430)
            if metric == "Review score":
                fig.update_xaxes(range=[min(3.0, ranked[col].min() - 0.2), 5])
            st.markdown(f'<div class="chart-sub">{"Top" if metric == "Orders" else "Worst"} 12 states '
                        f'(30+ orders)</div>', unsafe_allow_html=True)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if metric == "Orders":
            insight("São Paulo alone places about four in ten orders. Large northern states such as Amazonas "
                    "cover a lot of the map but very few orders, so the ranked bars give the fairer comparison.")
        else:
            insight("Most sellers ship from São Paulo, so the further a customer lives from the Southeast, the "
                    "longer the wait and the worse the reviews. The North and Northeast fare worst.")

# ---------- Sales ----------
with tab_sales:
    with st.container(border=True):
        top_row = st.columns([3, 2], vertical_alignment="center")
        sales_measure = top_row[1].segmented_control("Sales measure", ["Orders", "Revenue"], default="Orders",
                                                     label_visibility="collapsed") or "Orders"
        with top_row[0]:
            chart_header(f"{sales_measure} per month", "Each point is one calendar month")
        monthly = data.groupby("month").agg(orders=("order_id", "size"), revenue=("order_value", "sum")).reset_index()
        y = monthly["orders"] if sales_measure == "Orders" else monthly["revenue"]
        fig = go.Figure(go.Scatter(
            x=monthly["month"], y=y, mode="lines+markers", line=dict(color=BLUE, width=2.4),
            marker=dict(size=6), hovertemplate="%{x|%b %Y}<br>" + (
                "%{y:,} orders" if sales_measure == "Orders" else "R$ %{y:,.0f}") + "<extra></extra>"))
        nov = monthly[monthly["month"] == pd.Timestamp("2017-11-01")]
        if not nov.empty:
            fig.add_annotation(x=nov["month"].iloc[0], y=float(y[nov.index[0]]), text="Black Friday",
                               showarrow=True, arrowhead=0, arrowcolor=MUTED, ax=0, ay=-30,
                               font=dict(size=11.5, color=DARK_GREY))
        fig = tidy(fig, 360)
        fig.update_yaxes(rangemode="tozero", tickformat="~s" if sales_measure == "Revenue" else ",",
                         tickprefix="R$ " if sales_measure == "Revenue" else "")
        fig.update_xaxes(dtick="M3", tickformat="%b\n%Y")
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        insight("Orders grew fast through 2017, peaked with Black Friday in November, then levelled off at about "
                "6,500 to 7,000 a month in 2018.")

    left, right = st.columns([3, 2], gap="medium")
    with left, st.container(border=True):
        chart_header("Top 12 categories by revenue", "Category of the most expensive item in each order")
        cats = data.groupby("category").agg(revenue=("order_value", "sum"), n=("order_id", "size"))
        cats = cats.sort_values("revenue", ascending=False).head(12).iloc[::-1]
        share = cats["revenue"] / data["order_value"].sum()
        fig = go.Figure(go.Bar(
            x=cats["revenue"], y=cats.index, orientation="h",
            marker_color=[BLUE if c == cats.index[-1] else GREY for c in cats.index],
            text=[f"{s:.0%}" if s >= 0.01 else "<1%" for s in share], textposition="outside", cliponaxis=False,
            textfont=dict(color=MUTED), customdata=cats["n"],
            hovertemplate="%{y}<br>R$ %{x:,.0f} from %{customdata:,} orders<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 430), width="stretch", config=no_toolbar)
        insight("No single category dominates. The top 12 together bring in about two thirds of revenue, "
                "with health and beauty in front.")
    with right, st.container(border=True):
        chart_header("How customers pay", "Share of orders by main payment method")
        pay = data["payment_type"].value_counts(normalize=True)
        pay = pay[pay > 0.001].iloc[::-1]
        fig = go.Figure(go.Bar(
            x=pay.values, y=pay.index, orientation="h",
            marker_color=[BLUE if p == pay.index[-1] else GREY for p in pay.index],
            text=[f"{v:.0%}" for v in pay.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=MUTED), hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
        st.plotly_chart(bar_tidy(fig, 260), width="stretch", config=no_toolbar)
        insight("Credit card leads by far. Boleto is a Brazilian bank slip paid in cash or online, and about "
                "one in five orders uses it.")

# ---------- Delivery and reviews ----------
with tab_delivery:
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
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
            textfont=dict(color=MUTED), customdata=tb["n"],
            hovertemplate="%{x}<br>%{y:.2f} stars from %{customdata:,} orders<extra></extra>"))
        fig = tidy(fig, 400)
        fig.update_yaxes(visible=False, range=[0, 5.4])
        fig.update_xaxes(tickfont=dict(color=TEXT, size=11.5))
        fig.update_layout(bargap=0.25)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        insight("Blue bars arrived on time, orange bars arrived late. Reviews hold steady above 4 stars until the "
                "promised date passes, then fall off a cliff.")
    with right, st.container(border=True):
        chart_header("Star ratings, on time vs late", "Share of reviews that are negative, neutral or positive")
        rated = delivered.dropna(subset=["late", "review_score"]).copy()
        rated["when"] = rated["late"].map({True: "Late", False: "On time"})
        rated["mood"] = pd.cut(rated["review_score"], [0, 2, 3, 5], labels=["1–2 stars", "3 stars", "4–5 stars"])
        mix = rated.groupby(["when", "mood"], observed=False).size().reset_index(name="n")
        mix["share"] = mix["n"] / mix.groupby("when")["n"].transform("sum")
        fig = px.bar(mix, x="share", y="when", color="mood", orientation="h",
                     color_discrete_map={"1–2 stars": ORANGE, "3 stars": GREY, "4–5 stars": BLUE},
                     category_orders={"when": ["Late", "On time"], "mood": ["1–2 stars", "3 stars", "4–5 stars"]},
                     text=mix["share"].map(lambda v: f"{v:.0%}" if v >= 0.08 else ""))
        fig.update_traces(marker_line_color="white", marker_line_width=2, textposition="inside",
                          insidetextanchor="middle", textfont_color="white", textangle=0,
                          hovertemplate="%{y}: %{x:.1%}<extra>%{fullData.name}</extra>")
        fig.update_traces(selector=dict(name="3 stars"), textfont_color=DARK_GREY)
        fig = tidy(fig, 260)
        fig.update_xaxes(showticklabels=False, linecolor="white")
        fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
        fig.update_layout(bargap=0.35)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if not rated.empty and rated["when"].eq("Late").any():
            neg = mix[(mix["mood"] == "1–2 stars")].set_index("when")["share"]
            insight(f"{neg.get('Late', 0):.0%} of late orders get 1 or 2 stars, against "
                    f"{neg.get('On time', 0):.0%} of on-time orders.")

# ---------- Repeat buyers ----------
with tab_repeat:
    if firsts.empty:
        st.info("Repeat buying is measured on first orders placed before March 2018, so each customer had 180 "
                "days to come back. Widen the date range to see it.")
    else:
        overall = firsts["came_back"].mean()
        left, right = st.columns(2, gap="medium")
        with left, st.container(border=True):
            chart_header("Came back, by review of the first order",
                         f"Share of first-time customers who ordered again within 180 days. "
                         f"Dotted line is the overall rate of {overall:.1%}")
            by_star = firsts.dropna(subset=["review_score"]).copy()
            by_star["stars"] = by_star["review_score"].round().astype(int).astype(str) + " ★"
            rs = by_star.groupby("stars").agg(rate=("came_back", "mean"), n=("order_id", "size")).reset_index()
            fig = go.Figure(go.Bar(
                x=rs["stars"], y=rs["rate"], marker_color=GREY,
                text=[f"{v:.1%}" for v in rs["rate"]], textposition="inside", insidetextanchor="start",
                textfont=dict(color=DARK_GREY), customdata=rs["n"],
                hovertemplate="%{x}<br>%{y:.1%} came back, of %{customdata:,} customers<extra></extra>"))
            fig.add_hline(y=overall, line_dash="dot", line_color=DARK_GREY, line_width=1.2)
            fig = tidy(fig, 380)
            fig.update_yaxes(visible=False, range=[0, max(rs["rate"].max(), overall) * 1.35])
            fig.update_xaxes(tickfont=dict(color=TEXT))
            fig.update_layout(bargap=0.35)
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
            insight("A happy first order barely changes the odds of a second one. Customers who gave 1 star come "
                    "back about as often as those who gave 5.")
        with right, st.container(border=True):
            chart_header("Came back, by first category",
                         "The 12 categories with the most first orders. Blue is above average")
            top12 = firsts["category"].value_counts().head(12).index
            cr = firsts[firsts["category"].isin(top12)].groupby("category").agg(
                rate=("came_back", "mean"), n=("order_id", "size")).sort_values("rate")
            fig = go.Figure(go.Bar(
                x=cr["rate"], y=cr.index, orientation="h",
                marker_color=[BLUE if v > overall else GREY for v in cr["rate"]],
                text=[f"{v:.1%}" for v in cr["rate"]], textposition="outside", cliponaxis=False,
                textfont=dict(color=MUTED), customdata=cr["n"],
                hovertemplate="%{y}<br>%{x:.1%} came back, of %{customdata:,} customers<extra></extra>"))
            st.plotly_chart(bar_tidy(fig, 380), width="stretch", config=no_toolbar)
            insight("What people buy matters more than how the order went. Home goods like bed and bath bring "
                    "people back. Gifts, toys and phones are mostly bought once.")
        late_rate = firsts[firsts["late"] == True]["came_back"].mean()  # noqa: E712
        ontime_rate = firsts[firsts["late"] == False]["came_back"].mean()  # noqa: E712
        st.caption(f"Based on {len(firsts):,} first orders placed before March 2018. Late first orders: "
                   f"{pct(late_rate)} came back. On-time first orders: {pct(ontime_rate)}.")

# ---------- Data quality ----------
with tab_quality:
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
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
        fig = tidy(fig, 380)
        fig.update_yaxes(visible=False)
        fig.update_xaxes(tickfont=dict(color=TEXT))
        fig.update_layout(bargap=0.3, bargroupgap=0.08)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        insight("Seven in ten orders ship from a São Paulo seller. Results reflect one marketplace that leans "
                "heavily on the Southeast, which is a selection bias.")
    with right, st.container(border=True):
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
        insight("Gaps are small. Missing delivery dates are mostly orders that were cancelled or never shipped, "
                "so they drop out of the delivery charts.")

    with st.container(border=True):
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
                "Reviews are only asked for after delivery, and most people who are happy leave 5 stars.\n"
                "- **Time window:** the data ends in August 2018, so only first orders up to February 2018 "
                "have the full 180 days to return. Later ones are left out of the repeat charts.")
