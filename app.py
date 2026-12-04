import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Washington EV Dashboard", page_icon="🔌", layout="wide")

# Okabe-Ito colours, picked because they stay apart for the common types of colour blindness
BEV_BLUE = "#0072B2"
PHEV_ORANGE = "#E69F00"
GREY = "#C9CCD1"
DARK_GREY = "#3F4652"
TEXT = "#2B2F36"
type_colors = {"BEV": BEV_BLUE, "PHEV": PHEV_ORANGE}


@st.cache_data
def load_data():
    df = pd.read_csv("data/ev_population.csv")
    df = df.rename(columns={
        "Model Year": "model_year",
        "Make": "make",
        "Model": "model",
        "County": "county",
        "City": "city",
        "State": "state",
        "Electric Vehicle Type": "ev_type_long",
        "Clean Alternative Fuel Vehicle (CAFV) Eligibility": "cafv",
        "Electric Range": "range_miles",
        "Base MSRP": "msrp",
        "Vehicle Location": "location",
    })
    df["ev_type"] = df["ev_type_long"].str.extract(r"\((BEV|PHEV)\)")
    df["make"] = df["make"].str.title().replace({"Bmw": "BMW"})
    df["cafv_short"] = df["cafv"].map({
        "Clean Alternative Fuel Vehicle Eligible": "Eligible",
        "Not eligible due to low battery range": "Not eligible",
        "Eligibility unknown as battery range has not been researched": "Range not researched",
    })
    # range = 0 means the state never looked the range up, not that the car has no range
    df["range_known"] = df["range_miles"] > 0
    coords = df["location"].str.extract(r"POINT \(([-\d.]+) ([-\d.]+)\)").astype(float)
    df["lon"], df["lat"] = coords[0], coords[1]
    return df


def tidy(fig, height=380):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=30, t=40, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color=TEXT),
        hoverlabel=dict(bgcolor="white", font_size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D0D3D8", ticks="", title=None)
    fig.update_yaxes(showgrid=True, gridcolor="#EEF0F2", zeroline=False, title=None)
    return fig


ev = load_data()

# ---------- sidebar filters ----------
st.sidebar.header("Filters")
wa_only = st.sidebar.checkbox("Washington State only", value=True,
                              help="A few hundred cars are registered in WA but owners live out of state.")
year_min, year_max = st.sidebar.slider("Model year", 2010, 2023, (2011, 2023))
type_pick = st.sidebar.multiselect("Vehicle type", ["BEV", "PHEV"], default=["BEV", "PHEV"])
county_list = ev[ev["state"] == "WA"]["county"].value_counts().index.tolist()
county_pick = st.sidebar.multiselect("County (leave empty for all)", county_list)
st.sidebar.markdown("---")
st.sidebar.caption(
    "**BEV** = battery electric vehicle (runs on battery only).  \n"
    "**PHEV** = plug-in hybrid (battery plus a petrol engine).  \n"
    "Source: Washington State Department of Licensing, via Kaggle (snapshot Dec 2022)."
)

data = ev[ev["model_year"].between(year_min, year_max) & ev["ev_type"].isin(type_pick)]
if wa_only:
    data = data[data["state"] == "WA"]
if county_pick:
    data = data[data["county"].isin(county_pick)]

st.title("Electric Vehicles in Washington State")
st.caption("Who is driving electric, what they drive, and how far it goes. "
           "Use the filters on the left. Hover over any chart for exact values.")

if data.empty:
    st.warning("No vehicles match these filters. Try widening the year range or clearing the county filter.")
    st.stop()

# ---------- KPI row ----------
total = len(data)
bev_share = (data["ev_type"] == "BEV").mean()
top_make = data["make"].value_counts()
top_make_name, top_make_share = top_make.index[0], top_make.iloc[0] / total
known_bev = data[(data["ev_type"] == "BEV") & data["range_known"]]
median_bev_range = known_bev["range_miles"].median() if len(known_bev) else float("nan")
unknown_range_share = (~data["range_known"]).mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Registered EVs", f"{total:,}")
k2.metric("Battery-only share", f"{bev_share:.0%}")
k3.metric(f"Top brand: {top_make_name}", f"{top_make_share:.0%} of EVs")
k4.metric("Median BEV range", "n/a" if pd.isna(median_bev_range) else f"{median_bev_range:.0f} mi",
          help="Only vehicles whose range was actually researched (range > 0).")
k5.metric("Range not on record", f"{unknown_range_share:.0%}",
          help="Share of vehicles listed with a range of 0 miles. These are missing values, not real zeros.")

tab_trend, tab_brand, tab_map, tab_range, tab_data = st.tabs(
    ["📈 Adoption over time", "🚗 Brands", "🗺️ Where", "🔋 Range & data quality", "📄 Data"])

# ---------- Tab 1: adoption trend ----------
with tab_trend:
    st.subheader("New EVs by model year")
    by_year = data.groupby(["model_year", "ev_type"]).size().reset_index(name="vehicles")
    fig = go.Figure()
    for t in type_pick:
        part = by_year[by_year["ev_type"] == t]
        if part.empty:
            continue
        fig.add_trace(go.Scatter(
            x=part["model_year"], y=part["vehicles"], name=t, mode="lines+markers",
            line=dict(color=type_colors[t], width=2.5), marker=dict(size=8),
            hovertemplate=f"{t}<br>Model year %{{x}}<br>%{{y:,}} vehicles<extra></extra>"))
        last = part.iloc[-1]
        fig.add_annotation(x=last["model_year"], y=last["vehicles"], text=f"<b>{t}</b>",
                           showarrow=False, xanchor="left", xshift=8, font=dict(color=TEXT))
    if year_max == 2023:
        fig.add_vrect(x0=2022.5, x1=2023.5, fillcolor="#F2F3F5", line_width=0, layer="below")
        fig.add_annotation(x=2023, y=1, yref="paper", text="2023 is a<br>partial year",
                           showarrow=False, font=dict(size=11, color="#5B616B"), yanchor="top")
    fig.update_yaxes(tickformat=",")
    st.plotly_chart(tidy(fig, 400), width="stretch")
    st.caption("Battery-only cars took off after 2017 while plug-in hybrids grew slowly. "
               "The drop at 2023 is not a real decline. The snapshot was taken in Dec 2022, "
               "so most 2023 models had not been sold yet.")

# ---------- Tab 2: brands ----------
with tab_brand:
    left, right = st.columns(2)
    top10 = data["make"].value_counts().head(10).reset_index()
    top10.columns = ["make", "vehicles"]
    top10["share"] = top10["vehicles"] / total
    top10 = top10.iloc[::-1]
    lead = top10["make"].iloc[-1]
    bar_colors = [BEV_BLUE if m == lead else GREY for m in top10["make"]]

    with left:
        st.subheader("Top 10 brands")
        fig = go.Figure(go.Bar(
            x=top10["vehicles"], y=top10["make"], orientation="h", marker_color=bar_colors,
            text=[f"{v:,}  ({s:.0%})" for v, s in zip(top10["vehicles"], top10["share"])],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>%{x:,} vehicles<extra></extra>"))
        fig = tidy(fig, 420)
        fig.update_xaxes(visible=False)
        fig.update_yaxes(showgrid=False)
        fig.update_layout(bargap=0.25, margin=dict(r=90))
        st.plotly_chart(fig, width="stretch")
        st.caption(f"{lead} is highlighted because it leads by a wide margin. All other brands are grey on purpose.")

    with right:
        st.subheader("Battery-only vs plug-in hybrid mix")
        mix = (data[data["make"].isin(top10["make"])]
               .groupby(["make", "ev_type"]).size().reset_index(name="vehicles"))
        mix["share"] = mix["vehicles"] / mix.groupby("make")["vehicles"].transform("sum")
        fig = px.bar(mix, x="share", y="make", color="ev_type", orientation="h",
                     color_discrete_map=type_colors,
                     category_orders={"make": top10["make"].tolist()[::-1], "ev_type": ["BEV", "PHEV"]},
                     custom_data=["vehicles"])
        fig.update_traces(marker_line_color="white", marker_line_width=2,
                          hovertemplate="%{y}<br>%{x:.0%} of this brand<br>%{customdata[0]:,} vehicles<extra></extra>")
        fig = tidy(fig, 420)
        fig.update_xaxes(tickformat=".0%")
        fig.update_yaxes(showgrid=False)
        fig.update_layout(bargap=0.25)
        st.plotly_chart(fig, width="stretch")
        st.caption("Same colours as the trend chart: blue is always BEV and orange is always PHEV.")

# ---------- Tab 3: geography ----------
with tab_map:
    left, right = st.columns([3, 2])
    with left:
        st.subheader("EVs by city")
        cities = (data.dropna(subset=["lat"]).groupby(["city", "county"])
                  .agg(vehicles=("make", "size"), lat=("lat", "median"), lon=("lon", "median"))
                  .reset_index())
        fig = px.scatter_map(cities, lat="lat", lon="lon", size="vehicles", size_max=40,
                             hover_name="city", hover_data={"county": True, "vehicles": ":,", "lat": False, "lon": False},
                             zoom=5.6, center={"lat": 47.35, "lon": -120.6}, map_style="carto-positron")
        fig.update_traces(marker=dict(color=BEV_BLUE, opacity=0.55))
        fig.update_layout(height=430, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, width="stretch")
        st.caption("Bubble size = number of registered EVs. The Seattle area around Puget Sound dominates.")
    with right:
        st.subheader("Top 10 counties")
        counties = data["county"].value_counts().head(10).reset_index()
        counties.columns = ["county", "vehicles"]
        counties["share"] = counties["vehicles"] / total
        counties = counties.iloc[::-1]
        lead_county = counties["county"].iloc[-1]
        fig = go.Figure(go.Bar(
            x=counties["vehicles"], y=counties["county"], orientation="h",
            marker_color=[BEV_BLUE if c == lead_county else GREY for c in counties["county"]],
            text=[f"{s:.0%}" for s in counties["share"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y} County<br>%{x:,} vehicles<extra></extra>"))
        fig = tidy(fig, 430)
        fig.update_xaxes(visible=False)
        fig.update_yaxes(showgrid=False)
        fig.update_layout(bargap=0.25, margin=dict(r=50))
        st.plotly_chart(fig, width="stretch")
        st.caption("Labels show each county's share of all EVs in the current filter.")

# ---------- Tab 4: range and data quality ----------
with tab_range:
    left, right = st.columns(2)
    with left:
        st.subheader("Median electric range by model year")
        known = data[data["range_known"]]
        rng = known.groupby(["model_year", "ev_type"])["range_miles"].median().reset_index()
        counts = known.groupby(["model_year", "ev_type"]).size().reset_index(name="n")
        rng = rng.merge(counts)
        rng = rng[rng["n"] >= 30]
        fig = go.Figure()
        for t in type_pick:
            part = rng[rng["ev_type"] == t]
            if part.empty:
                continue
            fig.add_trace(go.Scatter(
                x=part["model_year"], y=part["range_miles"], name=t, mode="lines+markers",
                line=dict(color=type_colors[t], width=2.5), marker=dict(size=8),
                customdata=part["n"],
                hovertemplate=f"{t}<br>Model year %{{x}}<br>Median %{{y:.0f}} mi<br>based on %{{customdata:,}} cars<extra></extra>"))
            last = part.iloc[-1]
            fig.add_annotation(x=last["model_year"], y=last["range_miles"], text=f"<b>{t}</b>",
                               showarrow=False, xanchor="left", xshift=8)
        fig.update_yaxes(rangemode="tozero", ticksuffix=" mi")
        st.plotly_chart(tidy(fig, 400), width="stretch")
        st.caption("Only cars with a researched range are used, and years with fewer than 30 such cars are hidden. "
                   "Keeping the zeros would make range look like it crashed after 2020.")
    with right:
        st.subheader("Share of cars with no range on record")
        gap = data.groupby("model_year")["range_known"].apply(lambda s: 1 - s.mean()).reset_index(name="missing")
        gap["n"] = data.groupby("model_year").size().values
        fig = go.Figure(go.Bar(
            x=gap["model_year"], y=gap["missing"],
            marker_color=[DARK_GREY if v > 0.5 else GREY for v in gap["missing"]],
            customdata=gap["n"],
            hovertemplate="Model year %{x}<br>%{y:.0%} missing<br>out of %{customdata:,} cars<extra></extra>"))
        fig.update_yaxes(tickformat=".0%", range=[0, 1.05])
        fig = tidy(fig, 400)
        fig.update_layout(bargap=0.2)
        st.plotly_chart(fig, width="stretch")
        st.caption("Dark bars mark years where more than half the range values are missing. "
                   "This is a measurement gap in the source data, not a property of the cars.")

# ---------- Tab 5: data table ----------
with tab_data:
    st.subheader("Filtered records")
    show_cols = ["model_year", "make", "model", "ev_type", "range_miles", "cafv_short", "county", "city"]
    st.dataframe(data[show_cols].rename(columns={
        "model_year": "Model year", "make": "Make", "model": "Model", "ev_type": "Type",
        "range_miles": "Range (mi, 0 = unknown)", "cafv_short": "Clean-fuel eligibility",
        "county": "County", "city": "City"}), width="stretch", height=380, hide_index=True)
    st.download_button("Download filtered data as CSV", data[show_cols].to_csv(index=False),
                       file_name="ev_filtered.csv", mime="text/csv")
    with st.expander("Known limits of this data"):
        st.markdown(
            "- **Selection bias:** only cars registered in Washington and still on the books in Dec 2022 are counted. "
            "Older EVs that were scrapped or moved away are missing.\n"
            "- **Measurement bias:** range is stored as 0 when it was never researched, which affects most 2021+ cars. "
            "Base MSRP is 0 for about 97% of rows, so price is left out of the dashboard.\n"
            "- **Partial year:** 2023 model-year cars were only starting to sell when the snapshot was taken.")
