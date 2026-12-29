
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

ANNUAL_FILE = DATA_DIR / "statewise_unemployment_annual.csv"
MONTHLY_FILE = DATA_DIR / "plfs_monthly_2025_2026_cleaned.csv"


# ============================================================
# HELPER FUNCTION
# ============================================================

@st.cache_data
def load_data(file_path):

    if not file_path.exists():
        return None

    return pd.read_csv(file_path)


# ============================================================
# MAIN FUNCTION
# ============================================================

def render_advanced_trends():

    st.title("Advanced Unemployment Trend Analysis")

    st.write(
        "Explore long-term annual patterns and recent monthly "
        "unemployment movements using official PLFS data."
    )

    annual_df = load_data(ANNUAL_FILE)
    monthly_df = load_data(MONTHLY_FILE)

    if annual_df is None or monthly_df is None:
        st.error(
            "Required PLFS datasets are missing. "
            "Check the files inside data/processed."
        )
        return

    # ========================================================
    # VALIDATE DATA
    # ========================================================

    annual_required = [
        "State",
        "Survey_Period",
        "Survey_Start_Year",
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person"
    ]

    monthly_required = [
        "Month",
        "Sector",
        "Person"
    ]

    missing_annual = [
        col for col in annual_required
        if col not in annual_df.columns
    ]

    missing_monthly = [
        col for col in monthly_required
        if col not in monthly_df.columns
    ]

    if missing_annual:
        st.error(
            "Annual dataset is missing columns: "
            + ", ".join(missing_annual)
        )
        return

    if missing_monthly:
        st.error(
            "Monthly dataset is missing columns: "
            + ", ".join(missing_monthly)
        )
        return

    if annual_df.empty or monthly_df.empty:
        st.warning("One or both PLFS datasets contain no records.")
        return

    # Convert annual numeric columns

    annual_df["Survey_Start_Year"] = pd.to_numeric(
        annual_df["Survey_Start_Year"],
        errors="coerce"
    )

    annual_numeric_columns = [
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person"
    ]

    for col in annual_numeric_columns:
        annual_df[col] = pd.to_numeric(
            annual_df[col],
            errors="coerce"
        )

    # Keep the complete annual dataset available.
    # Do not remove rows with missing combined rates here,
    # because rural or urban values may still be available.

    annual_df = annual_df.dropna(
        subset=["Survey_Start_Year"]
    ).copy()

    annual_df = annual_df.sort_values(
        "Survey_Start_Year"
    )

    # ========================================================
    # 1. ANNUAL TREND ANALYSIS
    # ========================================================

    st.header("1. Annual Unemployment Trends")

    national_df = annual_df[
        annual_df["State"].astype(str).str.strip() == "All India"
    ].copy()

    national_df = national_df.dropna(
        subset=["Rural_Urban_Person"]
    )

    if national_df.empty:

        st.warning("All India annual records are unavailable.")

    else:

        national_df = national_df.drop_duplicates(
            subset=["Survey_Period"]
        )

        national_df = national_df.sort_values(
            "Survey_Start_Year"
        )

        national_df["Rolling Average"] = (
            national_df["Rural_Urban_Person"]
            .rolling(window=3, min_periods=1)
            .mean()
        )

        # Annual trend and rolling average

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=national_df["Survey_Period"],
                y=national_df["Rural_Urban_Person"],
                mode="lines+markers",
                name="Annual Unemployment Rate"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=national_df["Survey_Period"],
                y=national_df["Rolling Average"],
                mode="lines+markers",
                name="3-Period Rolling Average",
                line=dict(dash="dash", width=3)
            )
        )

        fig.update_layout(
            title=(
                "India: Annual Unemployment Trend "
                "and Rolling Average"
            ),
            template="plotly_dark",
            height=450,
            xaxis_title="Survey Period",
            yaxis_title="Unemployment Rate (%)",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "The rolling average smooths fluctuations across up to "
            "three consecutive annual survey periods. It is a "
            "descriptive measure, not a forecast."
        )

        # ----------------------------------------------------
        # ANNUAL CHANGE
        # ----------------------------------------------------

        national_df["Change (Percentage Points)"] = (
            national_df["Rural_Urban_Person"].diff()
        )

        st.subheader("Annual Change in Unemployment")

        change_df = national_df.dropna(
            subset=["Change (Percentage Points)"]
        )

        if not change_df.empty:

            fig = px.bar(
                change_df,
                x="Survey_Period",
                y="Change (Percentage Points)",
                color="Change (Percentage Points)",
                color_continuous_scale="RdYlGn_r",
                title="Year-on-Year Change in National Unemployment",
                template="plotly_dark"
            )

            fig.add_hline(
                y=0,
                line_dash="dash"
            )

            fig.update_layout(
                height=380,
                xaxis_title="Survey Period",
                yaxis_title="Change (Percentage Points)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "At least two annual observations are needed "
                "to calculate annual changes."
            )

        st.dataframe(
            national_df[
                [
                    "Survey_Period",
                    "Rural_Urban_Person",
                    "Rolling Average",
                    "Change (Percentage Points)"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # 2. RURAL VS URBAN TREND
    # ========================================================

    st.header("2. Rural vs Urban Unemployment Trends")

    sector_columns = {
        "Rural": "Rural_Person",
        "Urban": "Urban_Person",
        "Rural + Urban": "Rural_Urban_Person"
    }

    national_sector = annual_df[
        annual_df["State"].astype(str).str.strip() == "All India"
    ].copy()

    available_columns = [
        col for col in sector_columns.values()
        if col in national_sector.columns
    ]

    if national_sector.empty:

        st.warning(
            "National annual sector records are unavailable."
        )

    elif not available_columns:

        st.warning(
            "Rural and urban unemployment columns are unavailable."
        )

    else:

        national_sector = national_sector.sort_values(
            "Survey_Start_Year"
        )

        national_sector = national_sector.drop_duplicates(
            subset=["Survey_Period"]
        )

        sector_df = national_sector.melt(
            id_vars=[
                "Survey_Period",
                "Survey_Start_Year"
            ],
            value_vars=available_columns,
            var_name="Sector",
            value_name="Unemployment Rate"
        )

        sector_df["Sector"] = sector_df["Sector"].map(
            {
                "Rural_Person": "Rural",
                "Urban_Person": "Urban",
                "Rural_Urban_Person": "Rural + Urban"
            }
        )

        sector_df = sector_df.dropna(
            subset=["Unemployment Rate"]
        )

        if not sector_df.empty:

            fig = px.line(
                sector_df,
                x="Survey_Period",
                y="Unemployment Rate",
                color="Sector",
                markers=True,
                title="National Rural vs Urban Unemployment",
                template="plotly_dark"
            )

            fig.update_layout(
                height=450,
                xaxis_title="Survey Period",
                yaxis_title="Unemployment Rate (%)",
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.warning(
                "No valid rural or urban unemployment values are available."
            )

    # ========================================================
    # PREPARE MONTHLY DATA
    # ========================================================

    monthly_df["Month"] = pd.to_datetime(
        monthly_df["Month"],
        errors="coerce"
    )

    monthly_df["Person"] = pd.to_numeric(
        monthly_df["Person"],
        errors="coerce"
    )

    monthly_df = monthly_df.dropna(
        subset=["Month", "Person", "Sector"]
    ).copy()

    monthly_df = monthly_df.sort_values(
        "Month"
    )

    if monthly_df.empty:

        st.warning(
            "No valid monthly PLFS observations are available."
        )
        return

    # ========================================================
    # 3. MONTHLY ROLLING AVERAGE
    # ========================================================

    st.header("3. Monthly Rolling Average")

    available_sectors = sorted(
        monthly_df["Sector"].dropna().unique().tolist()
    )

    if not available_sectors:

        st.warning("No monthly sector values are available.")
        return

    selected_sector = st.selectbox(
        "Select sector for rolling average",
        available_sectors,
        key="advanced_rolling_sector"
    )

    selected_monthly = monthly_df[
        monthly_df["Sector"] == selected_sector
    ].copy()

    monthly_person = (
        selected_monthly
        .groupby("Month", as_index=False)["Person"]
        .mean()
        .sort_values("Month")
    )

    if monthly_person.empty:

        st.warning(
            "No monthly observations are available for this sector."
        )

    else:

        monthly_person["3-Month Rolling Average"] = (
            monthly_person["Person"]
            .rolling(window=3, min_periods=1)
            .mean()
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=monthly_person["Month"],
                y=monthly_person["Person"],
                mode="lines+markers",
                name="Monthly Rate"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=monthly_person["Month"],
                y=monthly_person["3-Month Rolling Average"],
                mode="lines",
                name="3-Month Rolling Average",
                line=dict(dash="dash", width=3)
            )
        )

        fig.update_layout(
            title=(
                f"{selected_sector}: Monthly Trend "
                "and Rolling Average"
            ),
            template="plotly_dark",
            height=420,
            xaxis_title="Month",
            yaxis_title="Unemployment Rate (%)",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Monthly values are calculated as the unweighted mean "
            "across available age-group observations within the "
            "selected sector. The rolling average smooths the "
            "monthly series and is not a forecast."
        )

        # ====================================================
        # 4. MONTH-TO-MONTH CHANGE
        # ====================================================

        st.header("4. Month-to-Month Change")

        monthly_person["Monthly Change"] = (
            monthly_person["Person"].diff()
        )

        monthly_change_df = monthly_person.dropna(
            subset=["Monthly Change"]
        )

        if not monthly_change_df.empty:

            fig = px.bar(
                monthly_change_df,
                x="Month",
                y="Monthly Change",
                color="Monthly Change",
                color_continuous_scale="RdYlGn_r",
                title="Month-to-Month Change in Unemployment",
                template="plotly_dark"
            )

            fig.add_hline(
                y=0,
                line_dash="dash"
            )

            fig.update_layout(
                height=380,
                xaxis_title="Month",
                yaxis_title="Change (Percentage Points)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.caption(
                "Positive values indicate an increase in the "
                "unemployment rate compared with the previous "
                "available month. Negative values indicate a decrease."
            )

        else:

            st.info(
                "At least two monthly observations are needed "
                "to calculate month-to-month changes."
            )

    # ========================================================
    # 5. METHODOLOGY AND LIMITATIONS
    # ========================================================

    st.header("5. Methodology and Interpretation")

    st.info(
        """
        **Methodology**

        - Annual analysis uses official state-wise PLFS data.
        - Monthly analysis uses official monthly PLFS data.
        - Rolling averages smooth fluctuations across consecutive
          observations.
        - Percentage-point changes measure differences between
          consecutive observations.

        **Important limitations**

        - Annual and monthly datasets are analysed separately.
        - Rolling averages are descriptive, not forecasts.
        - State comparisons elsewhere in the dashboard use reported
          unemployment rates, not population-weighted averages.
        - Monthly sector values in this section are unweighted
          averages across available age groups.
        - Changes in unemployment do not establish their causes.
        """
    )
