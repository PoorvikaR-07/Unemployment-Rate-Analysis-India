
import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path


def render_demographic_analysis():

    st.markdown("---")
    st.title("Gender and Age Group Analysis")

    st.write(
        "Explore unemployment differences across gender, "
        "age groups and rural-urban sectors using monthly PLFS data."
    )

    # ------------------------------------------------
    # LOAD DATA
    # ------------------------------------------------

    BASE_DIR = Path(__file__).resolve().parents[2]

    DATA_PATH = (
        BASE_DIR
        / "data"
        / "processed"
        / "plfs_monthly_2025_2026_cleaned.csv"
    )

    if not DATA_PATH.exists():
        st.error("Monthly PLFS dataset not found.")
        return

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "Month", "Sector", "Age Group",
        "Male", "Female", "Person"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        st.error(f"Missing columns: {missing}")
        return

    # ------------------------------------------------
    # DATA CLEANING
    # ------------------------------------------------

    df["Month"] = pd.to_datetime(
        df["Month"], errors="coerce"
    )

    for col in ["Male", "Female", "Person"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df["Sector"] = df["Sector"].astype(str).str.strip()
    df["Age Group"] = df["Age Group"].astype(str).str.strip()

    df = df.dropna(
        subset=["Month", "Age Group", "Sector"]
    )

    if df.empty:
        st.warning("No valid demographic data is available.")
        return

    # ------------------------------------------------
    # FILTERS
    # ------------------------------------------------

    st.markdown("### Select Analysis Filters")

    col1, col2 = st.columns(2)

    age_groups = sorted(df["Age Group"].unique())
    sectors = sorted(df["Sector"].unique())

    with col1:
        selected_age = st.selectbox(
            "Select Age Group",
            age_groups
        )

    with col2:
        selected_sector = st.selectbox(
            "Select Sector",
            sectors
        )

    filtered_df = df[
        (df["Age Group"] == selected_age) &
        (df["Sector"] == selected_sector)
    ].copy()

    if filtered_df.empty:
        st.warning("No data available for these filters.")
        return

    filtered_df = filtered_df.sort_values("Month")

    latest = filtered_df.iloc[-1]
    latest_month = latest["Month"]

    # ------------------------------------------------
    # LATEST UNEMPLOYMENT RATES
    # ------------------------------------------------

    st.markdown("### Latest Unemployment Rates")

    st.caption(
        f"Age Group: {selected_age} | "
        f"Sector: {selected_sector} | "
        f"Latest available month: {latest_month.strftime('%B %Y')}"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Male",
            f"{latest['Male']:.2f}%"
            if pd.notna(latest["Male"]) else "N/A"
        )

    with col2:
        st.metric(
            "Female",
            f"{latest['Female']:.2f}%"
            if pd.notna(latest["Female"]) else "N/A"
        )

    with col3:
        st.metric(
            "Overall",
            f"{latest['Person']:.2f}%"
            if pd.notna(latest["Person"]) else "N/A"
        )

    # Calculate latest gender gap
    if pd.notna(latest["Male"]) and pd.notna(latest["Female"]):

        gender_gap = latest["Female"] - latest["Male"]

        with col4:
            st.metric(
                "Gender Gap",
                f"{abs(gender_gap):.2f} pp",
                help="Absolute difference between female and male unemployment rates."
            )

    else:
        with col4:
            st.metric("Gender Gap", "N/A")

    # ------------------------------------------------
    # GENDER COMPARISON
    # ------------------------------------------------

    st.markdown("### Male vs Female Unemployment Trend")

    gender_data = filtered_df[
        ["Month", "Male", "Female"]
    ].melt(
        id_vars="Month",
        var_name="Gender",
        value_name="Unemployment Rate"
    )

    fig = px.line(
        gender_data,
        x="Month",
        y="Unemployment Rate",
        color="Gender",
        markers=True,
        title="Monthly Gender-wise Unemployment"
    )

    fig.update_layout(
        template="plotly_dark",
        height=450,
        xaxis_title="Month",
        yaxis_title="Unemployment Rate (%)",
        legend_title="Gender",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Gender interpretation
    avg_male = filtered_df["Male"].mean()
    avg_female = filtered_df["Female"].mean()

    if pd.notna(avg_male) and pd.notna(avg_female):

        average_gap = avg_female - avg_male

        st.markdown("#### Gender Analysis")

        if average_gap > 0:
            st.info(
                f"Across the available monthly observations, "
                f"the average female unemployment rate was "
                f"{average_gap:.2f} percentage points higher "
                f"than the male rate."
            )

        elif average_gap < 0:
            st.info(
                f"Across the available monthly observations, "
                f"the average male unemployment rate was "
                f"{abs(average_gap):.2f} percentage points higher "
                f"than the female rate."
            )

        else:
            st.info(
                "The average male and female unemployment rates "
                "were equal across the available observations."
            )

        st.caption(
            "The averages are calculated across monthly observations "
            "for the selected age group and sector."
        )

    # ------------------------------------------------
    # GENDER GAP TREND
    # ------------------------------------------------

    st.markdown("### Gender Unemployment Gap Trend")

    gap_df = filtered_df[
        ["Month", "Male", "Female"]
    ].copy()

    gap_df["Gender Gap"] = (
        gap_df["Female"] - gap_df["Male"]
    )

    fig_gap = px.line(
        gap_df,
        x="Month",
        y="Gender Gap",
        markers=True,
        title="Female minus Male Unemployment Rate"
    )

    fig_gap.add_hline(
        y=0,
        line_dash="dash",
        annotation_text="Equal unemployment rates"
    )

    fig_gap.update_layout(
        template="plotly_dark",
        height=400,
        xaxis_title="Month",
        yaxis_title="Difference (Percentage Points)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_gap,
        use_container_width=True
    )

    st.caption(
        "Positive values indicate a higher female unemployment rate. "
        "Negative values indicate a higher male unemployment rate."
    )

    # ------------------------------------------------
    # OVERALL UNEMPLOYMENT TREND
    # ------------------------------------------------

    st.markdown("### Overall Unemployment Trend")

    fig2 = px.line(
        filtered_df,
        x="Month",
        y="Person",
        markers=True,
        title="Monthly Overall Unemployment"
    )

    fig2.update_layout(
        template="plotly_dark",
        height=400,
        xaxis_title="Month",
        yaxis_title="Unemployment Rate (%)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # ------------------------------------------------
    # AGE GROUP COMPARISON
    # ------------------------------------------------

    st.markdown("### Age Group Comparison")

    age_comparison = df[
        (df["Sector"] == selected_sector) &
        (df["Month"] == latest_month)
    ].copy()

    age_comparison = age_comparison.dropna(
        subset=["Person"]
    )

    if not age_comparison.empty:

        age_comparison = age_comparison.sort_values(
            "Person", ascending=False
        )

        fig3 = px.bar(
            age_comparison,
            x="Age Group",
            y="Person",
            color="Person",
            text="Person",
            title=(
                f"Unemployment Rate Across Age Groups "
                f"({latest_month.strftime('%B %Y')})"
            ),
            color_continuous_scale="Purples"
        )

        fig3.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside"
        )

        fig3.update_layout(
            template="plotly_dark",
            height=450,
            xaxis_title="Age Group",
            yaxis_title="Unemployment Rate (%)",
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        highest_age = age_comparison.iloc[0]
        lowest_age = age_comparison.iloc[-1]

        st.markdown("#### Age Group Insights")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Highest Unemployment",
                f"{highest_age['Person']:.2f}%",
                help=f"Age group: {highest_age['Age Group']}"
            )
            st.caption(
                f"Age group: {highest_age['Age Group']}"
            )

        with col2:
            st.metric(
                "Lowest Unemployment",
                f"{lowest_age['Person']:.2f}%",
                help=f"Age group: {lowest_age['Age Group']}"
            )
            st.caption(
                f"Age group: {lowest_age['Age Group']}"
            )

    else:
        st.warning(
            "Age-group comparison is unavailable for this month."
        )

    # ------------------------------------------------
    # FILTERED DATA TABLE
    # ------------------------------------------------

    with st.expander("View Filtered Data"):

        st.dataframe(
            filtered_df,
            use_container_width=True
        )

    # ------------------------------------------------
    # METHODOLOGY
    # ------------------------------------------------

    st.markdown("### Understanding This Analysis")

    st.write(
        """
        - **Gender comparison:** Examines monthly unemployment
          differences between male and female populations.

        - **Gender gap:** Measures the difference between female
          and male unemployment rates in percentage points.

        - **Age-group comparison:** Compares overall unemployment
          rates across age groups for the selected sector and
          latest available month.

        - **Overall trend:** Shows how the overall unemployment
          rate changes over the selected period.
        """
    )

    st.caption(
        "Source: Official PLFS monthly data. "
        "Comparisons are descriptive and depend on the selected "
        "age group, sector and available observations. "
        "Monthly averages are not population-weighted."
    )
