
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform

# Locate project folders
BASE_DIR = Path(__file__).resolve().parents[2]
GEOJSON_PATH = BASE_DIR / "data" / "geo" / "india_states.geojson"


# Match dataset names with GeoJSON names
STATE_MAPPING = {
    "Andaman and Nicobar Islands": "Andaman & Nicobar Island",
    "Arunachal Pradesh": "Arunanchal Pradesh",
    "Dadra & Nagar Haveli & Daman & Diu":
        "Dadra & Nagar Havelli and Daman & Diu"
}



@st.cache_data(show_spinner="Optimising India map boundaries...")
def load_geojson():

    # Load original GeoJSON
    with open(GEOJSON_PATH, "r", encoding="utf-8") as file:
        geojson = json.load(file)

    # Coordinate conversion: EPSG:7755 to EPSG:4326
    transformer = Transformer.from_crs(
        "EPSG:7755",
        "EPSG:4326",
        always_xy=True
    )

    # Simplify boundaries and convert coordinates
    for feature in geojson["features"]:

        geometry = shape(feature["geometry"])

        # Reduce unnecessary boundary points.
        # Tolerance is in metres because the original CRS is projected.
        simplified = geometry.simplify(
            tolerance=1000,
            preserve_topology=True
        )

        # Convert to longitude and latitude
        converted = transform(
            transformer.transform,
            simplified
        )

        feature["geometry"] = mapping(converted)

    # Remove old CRS information
    geojson.pop("crs", None)

    return geojson


def render_state_heatmap(annual_df):

    st.subheader("India State-wise Unemployment Heatmap")

    st.write(
        "Explore unemployment rates across Indian states "
        "and Union Territories."
    )

    # Select survey year
    periods = sorted(
        annual_df["Survey_Period"].dropna().unique()
    )

    selected_period = st.selectbox(
        "Select Survey Period",
        periods,
        index=len(periods) - 1,
        key="heatmap_period"
    )

    # Select geographical category
    metric_options = {
        "Overall (Rural + Urban)": "Rural_Urban_Person",
        "Rural": "Rural_Person",
        "Urban": "Urban_Person"
    }

    selected_metric = st.selectbox(
        "Select Area",
        list(metric_options.keys()),
        key="heatmap_metric"
    )

    column = metric_options[selected_metric]

    # Filter selected survey period
    df = annual_df[
        (annual_df["Survey_Period"] == selected_period) &
        (annual_df["State"] != "All India")
    ].copy()

    # Remove unnecessary records
    df["GeoJSON_State"] = df["State"].replace(STATE_MAPPING)

    # Convert unemployment values to numeric
    df[column] = pd.to_numeric(df[column], errors="coerce")

    # Load geographical boundaries
    geojson = load_geojson()

    # Prepare map data
    map_data = df.dropna(subset=[column]).copy()

    # Create interactive map
    fig = go.Figure(
        go.Choropleth(
            geojson=geojson,
            locations=map_data["GeoJSON_State"],
            z=map_data[column],
            featureidkey="properties.state_name",
            colorscale="YlOrRd",
            marker_line_color="white",
            marker_line_width=0.7,
            colorbar_title="Unemployment (%)",
            customdata=map_data[["State"]],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Unemployment Rate: %{z:.2f}%"
                "<extra></extra>"
            )
        )
    )
    fig.update_geos(
        fitbounds="locations",
        visible=True,
        showland=True,
        showcoastlines=True,
        showcountries=True,
        showframe=False,
        projection_type="mercator",
        landcolor="lightgray",
        bgcolor="white"
    )

    fig.update_layout(
        height=650,
        margin={"r": 0, "t": 20, "l": 0, "b": 0},
        template="plotly_white"
    )

    st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "displayModeBar": False,
        "scrollZoom": False,
        "responsive": True
    }
    )
    st.write("Number of states plotted:", len(map_data))

    # Display missing data
    missing_states = df[df[column].isna()]["State"].tolist()

    if missing_states:
        st.warning(
            "No data available for: " + ", ".join(missing_states)
        )

    st.caption(
        "Source: Periodic Labour Force Survey (PLFS), "
        "Current Weekly Status (CWS). "
        "Rates are percentages."
    )
