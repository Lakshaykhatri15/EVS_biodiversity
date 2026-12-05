"""
Phase 4: Streamlit Dashboard.
Reads pre-computed outputs only. Adds no new analysis.
Run: streamlit run app.py
"""

import json

import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="EVS Biodiversity Dashboard",
    page_icon="🌿",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PARK_COLOR = "#2E86AB"
URBAN_COLOR = "#E84855"
PLANTAE_COLOR = "#4CAF50"
INSECTA_COLOR = "#FF9800"
CAPTION = "Recorded species, not abundance."

LIMITATIONS = [
    "1. **Opportunistic data**, not standardised sampling.",
    "2. **Observer bias** towards accessible, charismatic taxa.",
    "3. **Detection bias**: small/nocturnal insects under-recorded.",
    "4. **Cultivated plants excluded** by Research Grade filter.",
    "5. **Obscured records removed**; some threatened species may be missing.",
    "6. **Records are presences, not abundances**; Shannon H' not used.",
    "7. **Results describe this window and these boundaries only.**",
]


# ---------------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/clean/clean_records.csv")
    df["observed_on"] = pd.to_datetime(df["observed_on"])
    df["year"] = df["observed_on"].dt.year

    df_ni = pd.read_csv("data/clean/clean_records_with_ni.csv")
    df_ni["observed_on"] = pd.to_datetime(df_ni["observed_on"])
    df_ni["year"] = df_ni["observed_on"].dt.year

    summary = pd.read_csv("outputs/summary_table.csv")
    sensitivity = pd.read_csv("outputs/sensitivity_checks.csv")
    rarefaction = pd.read_csv("outputs/rarefaction_data.csv")
    unique_sp = pd.read_csv("outputs/unique_species.csv")

    park_geo = gpd.read_file("geo/park.geojson")
    urban_geo = gpd.read_file("geo/urban.geojson")

    return df, df_ni, summary, sensitivity, rarefaction, unique_sp, park_geo, urban_geo


df, df_ni, summary, sensitivity, rarefaction, unique_sp, park_geo, urban_geo = load_data()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.title("Filters")

zone_filter = st.sidebar.selectbox("Zone", ["Both", "Park", "Urban"])
taxon_filter = st.sidebar.selectbox("Taxon Group", ["Both", "Plantae", "Insecta"])
year_range = st.sidebar.slider(
    "Year Range",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=(int(df["year"].min()), int(df["year"].max())),
)
quality_filter = st.sidebar.selectbox("Quality Grade", ["Research Grade only", "Research Grade + Needs ID"])


def apply_filters(data):
    filtered = data.copy()
    if zone_filter != "Both":
        filtered = filtered[filtered["zone"] == zone_filter.lower()]
    if taxon_filter != "Both":
        filtered = filtered[filtered["taxon_group"] == taxon_filter.lower()]
    filtered = filtered[
        (filtered["year"] >= year_range[0]) & (filtered["year"] <= year_range[1])
    ]
    return filtered


if quality_filter == "Research Grade + Needs ID":
    working_df = apply_filters(df_ni)
else:
    working_df = apply_filters(df)

# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
st.title("🌿 EVS Biodiversity Dashboard")
st.markdown(
    "**Plant and Insect Biodiversity Comparison:** Lalbagh Botanical Garden vs. Adjacent Urban Zone"
)
st.markdown(f"*Showing {len(working_df)} records after filters. {CAPTION}*")

# ---------------------------------------------------------------------------
# 1. Summary Panel
# ---------------------------------------------------------------------------
st.header("Summary Metrics")

col1, col2, col3, col4 = st.columns(4)

species_df = working_df[working_df["is_species"] == True]
col1.metric("Total Records", f"{len(working_df):,}")
col2.metric("Unique Observers", f"{working_df['user_login'].nunique():,}")
col3.metric("Observed Species (S)", f"{species_df['accepted_species'].nunique():,}")
col4.metric("Sources", f"iNat: {(working_df['source']=='inat').sum():,} | GBIF: {(working_df['source']=='gbif').sum():,}")

# Summary table
st.subheader("Metrics by Zone and Taxon Group")
st.caption(CAPTION)
display_summary = summary.copy()
display_summary.columns = [
    "Zone", "Taxon Group", "Records", "Observers", "Observed S",
    "Chao1", "Rarefied S (mean)", "Rarefied S (CI low)", "Rarefied S (CI high)",
    "Rarefied at n", "Jaccard"
]
st.dataframe(display_summary, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# 2. Map Panel
# ---------------------------------------------------------------------------
st.header("Observation Map")
st.caption(CAPTION)

map_df = working_df[working_df["latitude"].notna()].copy()
map_df["color"] = map_df["zone"].map({"park": PARK_COLOR, "urban": URBAN_COLOR})
map_df["zone_label"] = map_df["zone"].str.capitalize()

fig_map = px.scatter_mapbox(
    map_df,
    lat="latitude",
    lon="longitude",
    color="zone_label",
    color_discrete_map={"Park": PARK_COLOR, "Urban": URBAN_COLOR},
    hover_data=["accepted_species", "taxon_group", "observed_on", "source"],
    zoom=13,
    height=500,
    opacity=0.6,
)

# Add polygon outlines
for geo, name, color in [
    (park_geo, "Park boundary", PARK_COLOR),
    (urban_geo, "Urban boundary", URBAN_COLOR),
]:
    geom = geo.geometry.iloc[0]
    coords = list(geom.exterior.coords)
    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    fig_map.add_trace(go.Scattermapbox(
        lat=lats, lon=lons,
        mode="lines",
        line=dict(width=2, color=color),
        name=name,
        showlegend=True,
    ))

fig_map.update_layout(
    mapbox_style="open-street-map",
    mapbox_center={"lat": map_df["latitude"].mean(), "lon": map_df["longitude"].mean()},
    margin=dict(l=0, r=0, t=0, b=0),
    legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
)
st.plotly_chart(fig_map, use_container_width=True)

# ---------------------------------------------------------------------------
# 3. Bar Chart Panel — Observed S per zone and taxon group
# ---------------------------------------------------------------------------
st.header("Species Richness Comparison")
st.caption(CAPTION)

bar_data = []
for _, row in summary.iterrows():
    bar_data.append({
        "Zone": row["zone"].capitalize(),
        "Taxon": row["taxon_group"].capitalize(),
        "Observed S": int(row["observed_S"]),
        "Rarefied S": round(row["rarefied_S_mean"], 1),
    })
bar_df = pd.DataFrame(bar_data)

col_bar1, col_bar2 = st.columns(2)

with col_bar1:
    st.subheader("Observed Richness")
    fig_obs = px.bar(
        bar_df, x="Zone", y="Observed S", color="Taxon",
        barmode="group",
        color_discrete_map={"Plantae": PLANTAE_COLOR, "Insecta": INSECTA_COLOR},
        text="Observed S",
    )
    fig_obs.update_layout(yaxis_title="Species Richness (S)")
    st.plotly_chart(fig_obs, use_container_width=True)

with col_bar2:
    st.subheader("Rarefied Richness (at equal effort)")
    fig_rare = px.bar(
        bar_df, x="Zone", y="Rarefied S", color="Taxon",
        barmode="group",
        color_discrete_map={"Plantae": PLANTAE_COLOR, "Insecta": INSECTA_COLOR},
        text="Rarefied S",
    )
    fig_rare.update_layout(yaxis_title="Rarefied Species Richness")
    st.plotly_chart(fig_rare, use_container_width=True)

# ---------------------------------------------------------------------------
# 4. Rarefaction Panel
# ---------------------------------------------------------------------------
st.header("Rarefaction Curves")
st.caption(f"95% confidence interval shaded. {CAPTION}")

col_r1, col_r2 = st.columns(2)

for col, taxon in [(col_r1, "plantae"), (col_r2, "insecta")]:
    with col:
        st.subheader(taxon.capitalize())
        fig_rf = go.Figure()
        for zone, color, label in [("park", PARK_COLOR, "Park"), ("urban", URBAN_COLOR, "Urban")]:
            rd = rarefaction[(rarefaction["zone"] == zone) & (rarefaction["taxon_group"] == taxon)]
            if len(rd) == 0:
                continue
            fig_rf.add_trace(go.Scatter(
                x=rd["n"], y=rd["ci_high"], mode="lines", line=dict(width=0),
                showlegend=False, hoverinfo="skip",
            ))
            fig_rf.add_trace(go.Scatter(
                x=rd["n"], y=rd["ci_low"], mode="lines", line=dict(width=0),
                fill="tonexty", fillcolor=color.replace(")", ",0.2)").replace("rgb", "rgba") if "rgb" in color else f"rgba{tuple(list(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)) + [0.2])}",
                showlegend=False, hoverinfo="skip",
            ))
            fig_rf.add_trace(go.Scatter(
                x=rd["n"], y=rd["mean_S"], mode="lines",
                line=dict(color=color, width=2), name=label,
            ))
        fig_rf.update_layout(
            xaxis_title="Number of Records",
            yaxis_title="Species Richness (S)",
            height=400,
        )
        st.plotly_chart(fig_rf, use_container_width=True)

# ---------------------------------------------------------------------------
# 5. Monthly Panel
# ---------------------------------------------------------------------------
st.header("Monthly Record Coverage")
st.caption(CAPTION)

monthly_df = working_df.copy()
monthly_df["month"] = monthly_df["observed_on"].dt.to_period("M").dt.to_timestamp()
monthly_agg = monthly_df.groupby(["month", "zone"]).size().reset_index(name="records")
monthly_agg["Zone"] = monthly_agg["zone"].str.capitalize()

fig_monthly = px.line(
    monthly_agg, x="month", y="records", color="Zone",
    color_discrete_map={"Park": PARK_COLOR, "Urban": URBAN_COLOR},
    markers=True,
)
fig_monthly.update_layout(
    xaxis_title="Month", yaxis_title="Number of Records", height=400,
)
st.plotly_chart(fig_monthly, use_container_width=True)

# ---------------------------------------------------------------------------
# 6. Species Table Panel
# ---------------------------------------------------------------------------
st.header("Species Table")
st.caption(f"Searchable. Click the URL to view the source record. {CAPTION}")

search_term = st.text_input("Search species", "")

species_table = working_df[working_df["is_species"] == True][[
    "accepted_species", "taxon_family_name", "zone", "taxon_group",
    "observed_on", "user_login", "source", "url"
]].copy()
species_table.columns = [
    "Species", "Family", "Zone", "Taxon Group",
    "Date", "Observer", "Source", "URL"
]
species_table = species_table.sort_values(["Species", "Date"]).reset_index(drop=True)

if search_term:
    mask = species_table.apply(
        lambda row: search_term.lower() in str(row).lower(), axis=1
    )
    species_table = species_table[mask]

st.markdown(f"*Showing {len(species_table)} species-level records*")

st.dataframe(
    species_table,
    use_container_width=True,
    hide_index=True,
    column_config={
        "URL": st.column_config.LinkColumn("Source URL", display_text="View"),
    },
    height=400,
)

# ---------------------------------------------------------------------------
# 7. Sensitivity Checks
# ---------------------------------------------------------------------------
st.header("Sensitivity Checks")

sens_display = sensitivity.copy()
sens_display.columns = [c.replace("_", " ").title() for c in sens_display.columns]
st.dataframe(sens_display, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# 8. Limitations Panel (ALWAYS VISIBLE)
# ---------------------------------------------------------------------------
st.divider()
st.warning("**⚠️ Limitations — Read Before Interpreting Results**\n\n" + "\n".join(LIMITATIONS))

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.markdown(
    "*BMSIT&M, Dept. of CSE, V Sem Mini Project (BCS506). "
    "Data: iNaturalist & GBIF (2020–2025). Secondary data only, no fieldwork.*"
)
