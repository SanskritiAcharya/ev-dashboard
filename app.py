import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Global Power Plants", layout="wide", initial_sidebar_state="expanded")

# Okabe-Ito based colours, checked for the common types of colour blindness
family_colors = {"Fossil": "#D55E00", "Renewable": "#0072B2", "Nuclear": "#CC79A7", "Other": "#9AA0A6"}
family_order = ["Fossil", "Renewable", "Nuclear", "Other"]
GREY = "#D3D6DB"
DARK_GREY = "#3F4652"
TEXT = "#1B1F24"
MUTED = "#6B7280"
FONT = "Inter, -apple-system, Segoe UI, Arial, sans-serif"
fossil_ramp = ["#FDEBDD", "#F8B98B", "#E8823F", "#C25400", "#7A3300"]
no_toolbar = {"displayModeBar": False}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select, textarea { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px; }
h1, h2, h3 { font-family: 'Inter', sans-serif !important; letter-spacing: -0.01em; }
.eyebrow { font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #6B7280; margin-bottom: 0.2rem; }
.page-title { font-size: 1.9rem; font-weight: 700; color: #1B1F24; margin: 0 0 0.25rem 0; line-height: 1.2; }
.page-sub { font-size: 0.95rem; color: #6B7280; margin-bottom: 1.4rem; max-width: 760px; }
.kpi-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 1.2rem; }
.kpi { border: 1px solid #E4E7EB; border-radius: 8px; padding: 14px 16px; background: #FFFFFF; }
.kpi-label { font-size: 0.78rem; color: #6B7280; font-weight: 500; }
.kpi-value { font-size: 1.65rem; font-weight: 650; color: #1B1F24; margin-top: 2px; font-variant-numeric: tabular-nums; }
.kpi-note { font-size: 0.75rem; color: #8A919B; margin-top: 2px; }
.chart-title { font-size: 1rem; font-weight: 600; color: #1B1F24; margin: 0.1rem 0 0 0; }
.chart-sub { font-size: 0.82rem; color: #6B7280; margin: 0.1rem 0 0.4rem 0; }
.insight { font-size: 0.85rem; color: #4B5563; border-left: 3px solid #E4E7EB; padding: 2px 0 2px 10px; margin-top: 0.2rem; }
.side-note { font-size: 0.78rem; color: #6B7280; line-height: 1.5; }
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid #E4E7EB; }
.stTabs [data-baseweb="tab"] { padding: 0.6rem 0; font-weight: 500; }
[data-testid="stSidebar"] h3 { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; color: #6B7280; }
@media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_csv("data/power_plants.csv")
    df["capacity_gw"] = df["capacity_mw"] / 1000
    return df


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


def chart_header(title, sub=None):
    st.markdown(f'<div class="chart-title">{title}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="chart-sub">{sub}</div>', unsafe_allow_html=True)


def insight(text):
    st.markdown(f'<div class="insight">{text}</div>', unsafe_allow_html=True)


plants = load_data()

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### Filters")
    continents = sorted(c for c in plants["continent"].unique() if c not in ("Other", "Antarctica"))
    continent_pick = st.multiselect("Continent", continents, placeholder="All continents")
    pool = plants[plants["continent"].isin(continent_pick)] if continent_pick else plants
    country_pick = st.selectbox("Country", ["All countries"] + sorted(pool["country_name"].unique()))
    family_pick = st.multiselect("Energy group", family_order, default=family_order)
    min_mw = st.select_slider("Minimum plant size (MW)", options=[1, 5, 10, 50, 100, 500], value=1,
                              help="The database only lists grid-scale plants of 1 MW and up.")
    st.markdown("### Measure")
    measure = st.segmented_control(
        "Measure charts by", ["Capacity", "Plant count"], default="Capacity", label_visibility="collapsed",
        help="Counting plants and adding up their capacity tell very different stories.") or "Capacity"
    st.divider()
    st.markdown(
        '<div class="side-note"><b>Capacity</b> is the most power a plant can produce at once, '
        'shown in gigawatts (GW).<br><br>Data: World Resources Institute, Global Power Plant Database v1.2 '
        '(2019), via Kaggle. Covers about 82% of world capacity.</div>', unsafe_allow_html=True)

by_capacity = measure == "Capacity"
unit = "GW" if by_capacity else "plants"

data = pool[pool["family"].isin(family_pick) & (pool["capacity_mw"] >= min_mw)]
if country_pick != "All countries":
    data = data[data["country_name"] == country_pick]

scope = country_pick if country_pick != "All countries" else (", ".join(continent_pick) if continent_pick else "World")
st.markdown(f'<div class="eyebrow">Global Power Plant Database · {scope}</div>', unsafe_allow_html=True)
st.markdown('<div class="page-title">Where the world\'s electricity comes from</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Explore about 30,000 grid-scale power plants by place, fuel and age, '
            'and see where the underlying data is thin.</div>', unsafe_allow_html=True)

if data.empty:
    st.warning("No plants match these filters. Add an energy group or lower the minimum plant size.")
    st.stop()

# ---------- KPI row ----------
total_gw = data["capacity_gw"].sum()
fam_gw = data.groupby("family")["capacity_gw"].sum()
fossil_share = fam_gw.get("Fossil", 0) / total_gw
renew_share = fam_gw.get("Renewable", 0) / total_gw
reported_share = data["has_reported_gen"].mean()
top_fuel = data.groupby("fuel")["capacity_gw"].sum().sort_values(ascending=False)

kpis = [
    ("Power plants", f"{len(data):,}", f"in {data['country'].nunique():,} countries"),
    ("Total capacity", f"{total_gw:,.0f} GW", f"largest source: {top_fuel.index[0].lower()}"),
    ("Fossil share", f"{fossil_share:.0%}", "of capacity"),
    ("Renewable share", f"{renew_share:.0%}", "of capacity"),
    ("Measured output", f"{reported_share:.0%}", "of plants report real data"),
]
st.markdown('<div class="kpi-grid">' + "".join(
    f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
    f'<div class="kpi-note">{note}</div></div>' for label, value, note in kpis) + "</div>",
    unsafe_allow_html=True)

tab_map, tab_fuel, tab_country, tab_time, tab_quality = st.tabs(
    ["Map", "Energy mix", "Countries", "Build timeline", "Data quality"])

# ---------- Map ----------
with tab_map:
    with st.container(border=True):
        head, switch = st.columns([3, 2], vertical_alignment="center")
        view = switch.segmented_control("Map view", ["Fossil share by country", "Individual plants"],
                                        default="Fossil share by country", label_visibility="collapsed") \
            or "Fossil share by country"
        with head:
            if view == "Fossil share by country":
                chart_header("Fossil fuel share of capacity, by country",
                             "Darker orange means more of a country's capacity burns coal, gas or oil")
            else:
                chart_header("Every power plant, sized by capacity", "Hover a bubble for the plant name and size")

        if view == "Fossil share by country":
            by_country = data.groupby(["country", "country_name"]).agg(
                total_gw=("capacity_gw", "sum"), plants=("plant_name", "size")).reset_index()
            fossil_gw = data[data["family"] == "Fossil"].groupby("country")["capacity_gw"].sum()
            by_country["fossil_share"] = by_country["country"].map(fossil_gw).fillna(0) / by_country["total_gw"]
            fig = px.choropleth(by_country, locations="country", color="fossil_share", hover_name="country_name",
                                color_continuous_scale=fossil_ramp, range_color=(0, 1),
                                custom_data=["total_gw", "plants"])
            fig.update_traces(
                marker_line_color="white", marker_line_width=0.5,
                hovertemplate="<b>%{hovertext}</b><br>Fossil share %{z:.0%}<br>"
                              "%{customdata[0]:,.1f} GW from %{customdata[1]:,} plants<extra></extra>")
            fig.update_coloraxes(colorbar=dict(title=None, tickformat=".0%", thickness=10, len=0.5,
                                               x=1.0, xanchor="right", y=0.5, yanchor="middle",
                                               outlinewidth=0, tickfont=dict(color=MUTED)))
        else:
            fig = px.scatter_geo(
                data.sort_values("capacity_mw", ascending=False), lat="lat", lon="lon", color="family",
                size="capacity_mw", size_max=20, hover_name="plant_name",
                color_discrete_map=family_colors, category_orders={"family": family_order},
                custom_data=["fuel", "capacity_mw", "country_name"])
            fig.update_traces(
                marker=dict(opacity=0.6, line=dict(width=0)),
                hovertemplate="<b>%{hovertext}</b><br>%{customdata[2]}<br>%{customdata[0]}, "
                              "%{customdata[1]:,.0f} MW<extra></extra>")
        fig.update_geos(projection_type="natural earth", showframe=False, showcoastlines=False,
                        showcountries=True, countrycolor="#FFFFFF", landcolor="#ECEEF1",
                        showland=True, showocean=False, lataxis_range=[-58, 85], bgcolor="white")
        if country_pick != "All countries" or continent_pick:
            fig.update_geos(fitbounds="locations")
        fig.update_layout(height=500, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white",
                          legend=dict(orientation="h", y=0.02, x=0, title=None, font=dict(color=MUTED)),
                          font=dict(family=FONT, color=TEXT))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        if view == "Fossil share by country":
            insight("Large countries such as Russia and Australia dominate the eye on a choropleth. Switch to "
                    "individual plants to see where capacity actually sits. Grey means no plants in the filter.")
        else:
            insight("Big orange bubbles are coal and gas, big blue ones are mostly hydro dams. Africa looks sparse, "
                    "which partly reflects gaps in the database rather than a lack of plants.")

# ---------- Energy mix ----------
with tab_fuel:
    left, right = st.columns([3, 2], gap="medium")
    with left, st.container(border=True):
        chart_header(f"Energy sources by {measure.lower()}", "Colour shows the group each source belongs to")
        fuel = data.groupby(["fuel", "family"]).agg(gw=("capacity_gw", "sum"), n=("plant_name", "size")).reset_index()
        fuel["value"] = fuel["gw"] if by_capacity else fuel["n"]
        fuel = fuel.sort_values("value")
        fuel["share"] = fuel["value"] / fuel["value"].sum()
        fig = go.Figure()
        for fam in family_order:
            part = fuel[fuel["family"] == fam]
            if part.empty:
                continue
            fig.add_trace(go.Bar(
                x=part["value"], y=part["fuel"], orientation="h", name=fam, marker_color=family_colors[fam],
                text=[f"{s:.0%}" if s >= 0.005 else "<1%" for s in part["share"]],
                textposition="outside", cliponaxis=False, textfont=dict(color=MUTED),
                customdata=part[["gw", "n"]],
                hovertemplate="%{y}<br>%{customdata[0]:,.0f} GW<br>%{customdata[1]:,} plants<extra></extra>"))
        fig = tidy(fig, 470)
        fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=fuel["fuel"].tolist(),
                         tickfont=dict(color=TEXT))
        fig.update_xaxes(visible=False)
        fig.update_layout(bargap=0.3, margin=dict(r=48))
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
    with right, st.container(border=True):
        chart_header("Same plants, two different answers", "Share of all plants vs share of all capacity")
        fam = data.groupby("family").agg(gw=("capacity_gw", "sum"), n=("plant_name", "size"))
        fam = fam.reindex([f for f in family_order if f in fam.index])
        compare = pd.DataFrame({
            "family": list(fam.index) * 2,
            "basis": ["Plants"] * len(fam) + ["Capacity"] * len(fam),
            "share": list(fam["n"] / fam["n"].sum()) + list(fam["gw"] / fam["gw"].sum()),
        })
        fig = px.bar(compare, x="share", y="basis", color="family", orientation="h",
                     color_discrete_map=family_colors,
                     category_orders={"family": family_order, "basis": ["Plants", "Capacity"]},
                     text=compare["share"].map(lambda v: f"{v:.0%}" if v >= 0.1 else ""))
        fig.update_traces(marker_line_color="white", marker_line_width=2, textposition="inside",
                          insidetextanchor="middle", textfont_color="white", textangle=0,
                          hovertemplate="%{y}: %{x:.1%}<extra>%{fullData.name}</extra>")
        fig = tidy(fig, 260)
        fig.update_xaxes(tickformat=".0%", showticklabels=False, linecolor="white")
        fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
        fig.update_layout(bargap=0.35)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        plant_r = fam["n"].get("Renewable", 0) / fam["n"].sum()
        cap_r = fam["gw"].get("Renewable", 0) / fam["gw"].sum()
        insight(f"Renewables are {plant_r:.0%} of plants but only {cap_r:.0%} of capacity, because solar and wind "
                "farms are small next to coal, gas and nuclear plants. Reading just one bar invites confirmation bias.")

# ---------- Countries ----------
with tab_country:
    with st.container(border=True):
        chart_header(f"Top 15 countries by {measure.lower()}", "Split by energy group")
        totals = data.groupby("country_name").agg(gw=("capacity_gw", "sum"), n=("plant_name", "size"))
        totals["value"] = totals["gw"] if by_capacity else totals["n"]
        top = totals.sort_values("value", ascending=False).head(15).index.tolist()
        stack = data[data["country_name"].isin(top)].groupby(["country_name", "family"]).agg(
            gw=("capacity_gw", "sum"), n=("plant_name", "size")).reset_index()
        stack["value"] = stack["gw"] if by_capacity else stack["n"]
        fig = px.bar(stack, x="value", y="country_name", color="family", orientation="h",
                     color_discrete_map=family_colors,
                     category_orders={"family": family_order, "country_name": top}, custom_data=["gw", "n"])
        fig.update_traces(marker_line_color="white", marker_line_width=1.5,
                          hovertemplate="%{y}<br>%{fullData.name}: %{customdata[0]:,.1f} GW from "
                                        "%{customdata[1]:,} plants<extra></extra>")
        fig = tidy(fig, 500)
        fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
        fig.update_xaxes(showgrid=True, gridcolor="#F0F1F3", ticksuffix=" GW" if by_capacity else "")
        fig.update_layout(bargap=0.3)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        insight("By capacity, China and the US lead by far. Switch the measure to plant count and the US, UK, "
                "France and Brazil jump up, mostly because they report many small plants to the database.")

# ---------- Build timeline ----------
with tab_time:
    with st.container(border=True):
        chart_header(f"New {unit} added per five-year period", "Plants with a known commissioning year, 1950 onward")
        dated = data.dropna(subset=["commissioning_year"])
        dated = dated[dated["commissioning_year"] >= 1950].copy()
        # five-year bins smooth out the noise from a few huge plants in single years
        dated["period"] = (dated["commissioning_year"] // 5 * 5).astype(int)
        periods = dated.groupby(["period", "family"]).agg(gw=("capacity_gw", "sum"), n=("plant_name", "size")).reset_index()
        periods["value"] = periods["gw"] if by_capacity else periods["n"]
        fig = go.Figure()
        for fam in family_order:
            part = periods[periods["family"] == fam]
            if part.empty:
                continue
            fig.add_trace(go.Scatter(
                x=part["period"], y=part["value"], name=fam, mode="lines+markers",
                line=dict(color=family_colors[fam], width=2.2), marker=dict(size=7),
                customdata=part["period"] + 4,
                hovertemplate=f"{fam}<br>%{{x}}–%{{customdata}}: %{{y:,.0f}} {unit}<extra></extra>"))
        fig.add_vrect(x0=2012.5, x1=2017.5, fillcolor="#F4F5F7", line_width=0, layer="below")
        fig.add_annotation(x=2015, y=1, yref="paper", text="incomplete", showarrow=False, yanchor="top",
                           font=dict(size=11, color=MUTED))
        fig = tidy(fig, 420)
        fig.update_xaxes(dtick=10, range=[1948, 2018])
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        missing = data["commissioning_year"].isna().mean()
        insight(f"{missing:.0%} of plants in this view have no commissioning year and are left out. "
                "The last period is low because the data ends in 2018, not because building stopped.")

# ---------- Data quality ----------
with tab_quality:
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        chart_header("Missing build year, by source", "Share of plants with no commissioning year")
        gap = data.groupby("fuel").agg(missing=("commissioning_year", lambda s: s.isna().mean()),
                                       n=("plant_name", "size")).reset_index()
        gap = gap[gap["n"] >= 20].sort_values("missing")
        fig = go.Figure(go.Bar(
            x=gap["missing"], y=gap["fuel"], orientation="h",
            marker_color=[DARK_GREY if v >= 0.5 else GREY for v in gap["missing"]],
            text=[f"{v:.0%}" for v in gap["missing"]], textposition="outside", cliponaxis=False,
            textfont=dict(color=MUTED), customdata=gap["n"],
            hovertemplate="%{y}<br>%{x:.0%} missing of %{customdata:,} plants<extra></extra>"))
        fig = tidy(fig, 420)
        fig.update_xaxes(visible=False, range=[0, 1.12])
        fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
        fig.update_layout(bargap=0.3)
        st.plotly_chart(fig, width="stretch", config=no_toolbar)
        insight("Dark bars are sources where half or more of the plants have no build year. "
                "Solar and wind are hit hardest, so the timeline undercounts them.")
    with right, st.container(border=True):
        chart_header("Where measured output comes from", "Plants that report real generation, by country")
        rep = data[data["has_reported_gen"]]
        if rep.empty:
            st.info("No plants in this view report measured generation.")
        else:
            src = rep["country_name"].value_counts()
            src = pd.concat([src.head(5), pd.Series({"All other countries": src.iloc[5:].sum()})])
            src = src[src > 0].iloc[::-1]
            lead = src.drop("All other countries", errors="ignore").idxmax()
            fig = go.Figure(go.Bar(
                x=src.values, y=src.index, orientation="h",
                marker_color=[DARK_GREY if c == lead else GREY for c in src.index],
                text=[f"{v / src.sum():.0%}" for v in src.values], textposition="outside", cliponaxis=False,
                textfont=dict(color=MUTED),
                hovertemplate="%{y}<br>%{x:,} plants with measured output<extra></extra>"))
            fig = tidy(fig, 420)
            fig.update_xaxes(visible=False)
            fig.update_yaxes(showgrid=False, tickfont=dict(color=TEXT))
            fig.update_layout(bargap=0.3, margin=dict(r=48))
            st.plotly_chart(fig, width="stretch", config=no_toolbar)
            insight(f"{lead} supplies most measured generation figures. For most other countries output is a "
                    "model estimate, which is a measurement bias.")

    with st.container(border=True):
        chart_header("Records", "The plants behind every chart, filtered by the sidebar")
        show = data[["plant_name", "country_name", "continent", "fuel", "family", "capacity_mw",
                     "commissioning_year", "has_reported_gen"]].sort_values("capacity_mw", ascending=False)
        st.dataframe(
            show, width="stretch", height=340, hide_index=True,
            column_config={
                "plant_name": "Plant", "country_name": "Country", "continent": "Continent", "fuel": "Source",
                "family": "Group",
                "capacity_mw": st.column_config.NumberColumn("Capacity (MW)", format="%,.0f"),
                "commissioning_year": st.column_config.NumberColumn("Built", format="%d"),
                "has_reported_gen": st.column_config.CheckboxColumn("Measured output"),
            })
        st.download_button("Download CSV", show.to_csv(index=False), file_name="power_plants_filtered.csv",
                           mime="text/csv")
        with st.expander("Known limits of this data"):
            st.markdown(
                "- **Selection bias:** coverage is about 82% of world capacity and uneven. Countries with open data "
                "(US, UK, France, Brazil) list many small plants, while all of Africa has a few hundred.\n"
                "- **Measurement bias:** only about a third of plants report measured generation, mostly in the US. "
                "Build year is missing for 45% of plants.\n"
                "- **Snapshot:** released in 2019 with data to about 2018, so recent solar and wind growth is missing.")
