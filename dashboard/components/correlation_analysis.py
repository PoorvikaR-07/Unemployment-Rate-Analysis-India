
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "ml_training_data.csv"
)

NUMERIC_COLUMNS = [
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)"
]

REQUIRED_COLUMNS = NUMERIC_COLUMNS + ["Region", "Area", "Date"]


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_correlation_data(file_path):

    df = pd.read_csv(file_path)

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    df = df.dropna(
        subset=REQUIRED_COLUMNS
    ).copy()

    return df


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def correlation_strength(value):

    if pd.isna(value):
        return "Cannot be calculated"

    absolute_value = abs(value)

    if absolute_value < 0.30:
        return "Weak"

    elif absolute_value < 0.70:
        return "Moderate"

    return "Strong"


def correlation_direction(value):

    if pd.isna(value):
        return "No valid correlation"

    if value > 0:
        return "Positive"

    elif value < 0:
        return "Negative"

    return "No linear association"


def calculate_correlation(data, column1, column2):

    valid_data = data[
        [column1, column2]
    ].dropna()

    if len(valid_data) < 3:
        return np.nan

    if (
        valid_data[column1].nunique() < 2
        or valid_data[column2].nunique() < 2
    ):
        return np.nan

    return valid_data[column1].corr(
        valid_data[column2],
        method="pearson"
    )


# ============================================================
# MAIN FUNCTION
# ============================================================

def render_correlation_analysis():

    st.title("Correlation and Relationship Analysis")

    st.write(
        "Explore statistical relationships between "
        "unemployment, employment and labour-force participation "
        "across Indian regions."
    )

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    if not DATA_FILE.exists():

        st.error(
            "The cleaned Kaggle dataset could not be found."
        )
        return

    try:

        df = load_correlation_data(
            str(DATA_FILE)
        )

    except Exception as error:

        st.error(
            f"Unable to load correlation data: {error}"
        )
        return

    if len(df) < 3:

        st.warning(
            "Not enough valid records for correlation analysis."
        )
        return

    # --------------------------------------------------------
    # DATASET SUMMARY
    # --------------------------------------------------------

    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Valid Records",
        f"{len(df):,}"
    )

    col2.metric(
        "Regions",
        df["Region"].nunique()
    )

    col3.metric(
        "Areas",
        df["Area"].nunique()
    )

    st.caption(
        f"Data period: {df['Date'].min():%B %Y} "
        f"to {df['Date'].max():%B %Y}"
    )

    # --------------------------------------------------------
    # SECTION 1: CORRELATION MATRIX
    # --------------------------------------------------------

    st.subheader("1. Correlation Matrix")

    corr_df = df[NUMERIC_COLUMNS].corr(
        method="pearson"
    )

    fig = px.imshow(
        corr_df,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="Correlation Between Economic Indicators"
    )

    fig.update_layout(
        template="plotly_dark",
        height=480,
        coloraxis_colorbar_title="Correlation"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Pearson correlation measures the strength and direction "
        "of a linear relationship. Values range from -1 to +1."
    )

    # --------------------------------------------------------
    # SECTION 2: CORRELATION VALUES
    # --------------------------------------------------------

    st.subheader("2. Correlation Strength")

    correlation_pairs = [
        (
            "Unemployment vs Employment",
            calculate_correlation(
                df,
                NUMERIC_COLUMNS[0],
                NUMERIC_COLUMNS[1]
            )
        ),
        (
            "Unemployment vs Labour Participation",
            calculate_correlation(
                df,
                NUMERIC_COLUMNS[0],
                NUMERIC_COLUMNS[2]
            )
        ),
        (
            "Employment vs Labour Participation",
            calculate_correlation(
                df,
                NUMERIC_COLUMNS[1],
                NUMERIC_COLUMNS[2]
            )
        )
    ]

    cols = st.columns(3)

    for col, (name, value) in zip(
        cols,
        correlation_pairs
    ):

        col.metric(
            name,
            f"{value:.3f}" if pd.notna(value) else "N/A"
        )

        if pd.notna(value):

            col.caption(
                f"{correlation_strength(value)} "
                f"{correlation_direction(value).lower()} relationship"
            )

    # --------------------------------------------------------
    # SECTION 3: UNEMPLOYMENT VS EMPLOYMENT
    # --------------------------------------------------------

    st.subheader("3. Unemployment vs Employment")

    fig = px.scatter(
        df,
        x="Estimated Employed",
        y="Estimated Unemployment Rate (%)",
        color="Area",
        hover_name="Region",
        hover_data=["Date"],
        opacity=0.7,
        title="Relationship Between Employment and Unemployment",
        template="plotly_dark"
    )

    fig.update_layout(
        height=480,
        xaxis_title="Estimated Employed",
        yaxis_title="Unemployment Rate (%)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Employment is an absolute estimated count. Differences "
        "in regional population and labour-market size can affect "
        "this relationship."
    )

    # --------------------------------------------------------
    # SECTION 4: UNEMPLOYMENT VS LABOUR PARTICIPATION
    # --------------------------------------------------------

    st.subheader(
        "4. Unemployment vs Labour-Force Participation"
    )

    fig = px.scatter(
        df,
        x="Estimated Labour Participation Rate (%)",
        y="Estimated Unemployment Rate (%)",
        color="Area",
        hover_name="Region",
        hover_data=[
            "Date",
            "Estimated Employed"
        ],
        opacity=0.7,
        title="Labour Participation and Unemployment",
        template="plotly_dark"
    )

    fig.update_layout(
        height=480,
        xaxis_title="Labour-Force Participation Rate (%)",
        yaxis_title="Unemployment Rate (%)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # SECTION 5: AREA-WISE CORRELATION
    # --------------------------------------------------------

    st.subheader("5. Rural vs Urban Correlation")

    area_correlations = []

    for area in sorted(df["Area"].unique()):

        area_df = df[
            df["Area"] == area
        ]

        corr_value = calculate_correlation(
            area_df,
            NUMERIC_COLUMNS[0],
            NUMERIC_COLUMNS[1]
        )

        area_correlations.append({
            "Area": area,
            "Correlation": corr_value,
            "Records": len(area_df),
            "Strength": correlation_strength(corr_value)
        })

    area_corr_df = pd.DataFrame(
        area_correlations
    )

    valid_area_corr = area_corr_df.dropna(
        subset=["Correlation"]
    )

    if not valid_area_corr.empty:

        fig = px.bar(
            valid_area_corr,
            x="Area",
            y="Correlation",
            text_auto=".3f",
            title="Unemployment-Employment Correlation by Area",
            template="plotly_dark",
            color="Correlation",
            color_continuous_scale="RdBu_r",
            range_color=[-1, 1]
        )

        fig.update_layout(
            height=400,
            yaxis_title="Correlation Coefficient"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "Insufficient variation to calculate area-wise correlations."
        )

    st.dataframe(
        area_corr_df.round(3),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # SECTION 6: REGION-WISE CORRELATION
    # --------------------------------------------------------

    st.subheader("6. Region-wise Correlation")

    region_correlations = []

    for region in sorted(df["Region"].unique()):

        region_df = df[
            df["Region"] == region
        ]

        corr_value = calculate_correlation(
            region_df,
            NUMERIC_COLUMNS[0],
            NUMERIC_COLUMNS[1]
        )

        region_correlations.append({
            "Region": region,
            "Correlation": corr_value,
            "Records": len(region_df),
            "Strength": correlation_strength(corr_value)
        })

    region_corr_df = pd.DataFrame(
        region_correlations
    )

    valid_region_corr = region_corr_df.dropna(
        subset=["Correlation"]
    ).sort_values(
        "Correlation",
        ascending=False
    )

    if not valid_region_corr.empty:

        fig = px.bar(
            valid_region_corr,
            x="Correlation",
            y="Region",
            orientation="h",
            color="Correlation",
            color_continuous_scale="RdBu_r",
            range_color=[-1, 1],
            title="Regional Unemployment-Employment Correlation",
            template="plotly_dark"
        )

        fig.update_layout(
            height=650,
            yaxis={
                "categoryorder": "total ascending"
            },
            xaxis_title="Correlation Coefficient"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            valid_region_corr.round(3),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Regional correlations are calculated from observations "
            "within each region over time. The limited number of "
            "monthly observations means these estimates may be unstable."
        )

    else:

        st.info(
            "Not enough variation or observations for regional correlations."
        )

    # --------------------------------------------------------
    # SECTION 7: INTERACTIVE AREA FILTER
    # --------------------------------------------------------

    st.subheader("7. Explore Correlations by Area")

    selected_area = st.selectbox(
        "Select Area",
        ["All Areas"] + sorted(
            df["Area"].unique().tolist()
        ),
        key="correlation_area_filter"
    )

    if selected_area == "All Areas":

        filtered_df = df.copy()

    else:

        filtered_df = df[
            df["Area"] == selected_area
        ].copy()

    st.caption(
        f"Records included in this analysis: {len(filtered_df):,}"
    )

    if len(filtered_df) >= 3:

        filtered_corr = filtered_df[
            NUMERIC_COLUMNS
        ].corr(method="pearson")

        fig = px.imshow(
            filtered_corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
            title=f"Correlation Matrix: {selected_area}"
        )

        fig.update_layout(
            template="plotly_dark",
            height=420,
            coloraxis_colorbar_title="Correlation"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.warning(
            "Not enough valid observations for this correlation matrix."
        )

    # --------------------------------------------------------
    # SECTION 8: INTERPRETATION AND LIMITATIONS
    # --------------------------------------------------------

    st.subheader("8. Interpretation and Limitations")

    unemployment_employment = correlation_pairs[0][1]

    unemployment_participation = correlation_pairs[1][1]

    if pd.notna(unemployment_employment):

        employment_text = (
            f"{correlation_direction(unemployment_employment)} "
            f"and {correlation_strength(unemployment_employment).lower()}"
        )

    else:

        employment_text = "not calculable"

    if pd.notna(unemployment_participation):

        participation_text = (
            f"{correlation_direction(unemployment_participation)} "
            f"and {correlation_strength(unemployment_participation).lower()}"
        )

    else:

        participation_text = "not calculable"

    st.info(
        f"""
        **Key findings**

        - Unemployment and employment show a {employment_text}
          linear relationship (correlation: {
              f"{unemployment_employment:.3f}"
              if pd.notna(unemployment_employment)
              else "N/A"
          }).

        - Unemployment and labour-force participation show a
          {participation_text} linear relationship (correlation: {
              f"{unemployment_participation:.3f}"
              if pd.notna(unemployment_participation)
              else "N/A"
          }).

        - Rural and urban observations can exhibit different
          relationships between labour-market indicators.

        **Important limitations**

        - Correlation does not establish causation.
        - The dataset covers May 2019 to June 2020.
        - The observations include the COVID-19 disruption.
        - Regional correlations are based on a limited number
          of monthly observations.
        - Employment counts are affected by differences in
          regional population and labour-market size.
        - The results are not population-weighted national estimates.
        - Employment, unemployment and labour-force participation
          are related labour-market measures.
        - Correlation values describe linear relationships and
          do not establish the direction of influence.
        """
    )
