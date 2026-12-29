
import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path


def render_covid_analysis():

    # ------------------------------------------------
    # PAGE HEADER
    # ------------------------------------------------

    st.markdown("---")
    st.title("COVID-19 Impact Analysis")

    st.write(
        "This analysis explores unemployment rate patterns "
        "before and during the COVID-19 period using historical "
        "data from the Kaggle dataset."
    )

    # ------------------------------------------------
    # LOAD DATA
    # ------------------------------------------------

    BASE_DIR = Path(__file__).resolve().parents[2]

    DATA_PATH = (
        BASE_DIR / "data" / "raw" / "Unemployment in India.csv"
    )

    if not DATA_PATH.exists():
        st.error(f"Dataset not found: {DATA_PATH}")
        return

    df = pd.read_csv(
        DATA_PATH,
        encoding="utf-8-sig"
    )

    df.columns = df.columns.str.strip()

    required_columns = [
        "Date",
        "Estimated Unemployment Rate (%)"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            f"Missing columns: {missing_columns}"
        )
        return

    # ------------------------------------------------
    # DATA CLEANING
    # ------------------------------------------------

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce",
        dayfirst=True
    )

    df["Estimated Unemployment Rate (%)"] = pd.to_numeric(
        df["Estimated Unemployment Rate (%)"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Date",
            "Estimated Unemployment Rate (%)"
        ]
    )

    if df.empty:
        st.warning("No valid unemployment records available.")
        return

    # ------------------------------------------------
    # MONTHLY AGGREGATION
    # ------------------------------------------------

    monthly_data = (
        df.groupby(
            pd.Grouper(key="Date", freq="MS")
        )["Estimated Unemployment Rate (%)"]
        .mean()
        .reset_index()
    )

    monthly_data = monthly_data.dropna(
        subset=["Estimated Unemployment Rate (%)"]
    )

    monthly_data = monthly_data.sort_values("Date")

    if monthly_data.empty:
        st.warning("Monthly unemployment data is unavailable.")
        return

    rate_column = "Estimated Unemployment Rate (%)"

    # ------------------------------------------------
    # DEFINE COVID PERIODS
    # ------------------------------------------------

    covid_start = pd.Timestamp("2020-03-01")
    covid_end = pd.Timestamp("2020-06-30")

    pre_covid = monthly_data[
        monthly_data["Date"] < covid_start
    ]

    covid_period = monthly_data[
        (monthly_data["Date"] >= covid_start) &
        (monthly_data["Date"] <= covid_end)
    ]

    if pre_covid.empty or covid_period.empty:

        st.warning(
            "Insufficient data to compare the pre-COVID "
            "and COVID periods."
        )
        return

    pre_average = pre_covid[rate_column].mean()

    covid_average = covid_period[rate_column].mean()

    difference = covid_average - pre_average

    if pre_average != 0:
        percentage_change = (
            difference / pre_average
        ) * 100
    else:
        percentage_change = None

    # ------------------------------------------------
    # KPI METRICS
    # ------------------------------------------------

    st.markdown("### Pre-COVID vs COVID Comparison")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Pre-COVID Average",
            f"{pre_average:.2f}%"
        )

    with col2:
        st.metric(
            "COVID-19 Average",
            f"{covid_average:.2f}%"
        )

    with col3:
        st.metric(
            "Difference",
            f"{difference:+.2f} pp",
            delta_color="inverse"
        )

    if percentage_change is not None:

        st.metric(
            "Relative Percentage Change",
            f"{percentage_change:+.2f}%"
        )

    # ------------------------------------------------
    # AUTOMATIC INTERPRETATION
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Automatic Observations")

    if difference > 0:

        st.warning(
            f"The average unemployment rate increased by "
            f"{difference:.2f} percentage points during "
            f"March–June 2020 compared with the pre-COVID "
            f"period. This represents a relative change of "
            f"{percentage_change:.2f}%."
        )

    elif difference < 0:

        st.info(
            f"The average unemployment rate decreased by "
            f"{abs(difference):.2f} percentage points during "
            f"March–June 2020 compared with the pre-COVID "
            f"period."
        )

    else:

        st.info(
            "The average unemployment rate remained unchanged "
            "between the two comparison periods."
        )

    # ------------------------------------------------
    # HIGHEST UNEMPLOYMENT MONTH
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Highest Unemployment Observations")

    highest_month = monthly_data.loc[
        monthly_data[rate_column].idxmax()
    ]

    highest_covid = covid_period.loc[
        covid_period[rate_column].idxmax()
    ]

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Highest Recorded Monthly Average",
            f"{highest_month[rate_column]:.2f}%"
        )

        st.caption(
            highest_month["Date"].strftime("%B %Y")
        )

    with col2:

        st.metric(
            "Highest COVID-Period Average",
            f"{highest_covid[rate_column]:.2f}%"
        )

        st.caption(
            highest_covid["Date"].strftime("%B %Y")
        )

    st.info(
        f"Within the selected COVID comparison window, "
        f"{highest_covid['Date']:%B %Y} recorded the highest "
        f"monthly average unemployment rate."
    )

    # ------------------------------------------------
    # MONTHLY TREND CHART
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Unemployment Trend Around COVID-19")

    chart_data = monthly_data.copy()

    chart_data["Month"] = (
        chart_data["Date"].dt.strftime("%b %Y")
    )

    chart_data = chart_data.rename(
        columns={
            rate_column: "Unemployment Rate"
        }
    )

    fig = px.line(
        chart_data,
        x="Date",
        y="Unemployment Rate",
        markers=True,
        title="Monthly Unemployment Trend",
        labels={
            "Date": "Month",
            "Unemployment Rate": "Unemployment Rate (%)"
        },
        template="plotly_white"
    )

    fig.add_vrect(
        x0=covid_start,
        x1=covid_end + pd.offsets.MonthBegin(1),
        fillcolor="red",
        opacity=0.12,
        line_width=0,
        annotation_text="COVID comparison period",
        annotation_position="top left"
    )

    fig.update_traces(
        line=dict(width=3)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ------------------------------------------------
    # MONTHLY DATA TABLE
    # ------------------------------------------------

    st.markdown("### Monthly Unemployment Details")

    display_data = monthly_data.copy()

    display_data["Month"] = (
        display_data["Date"].dt.strftime("%B %Y")
    )

    display_data = display_data.rename(
        columns={
            rate_column: "Unemployment Rate (%)"
        }
    )

    st.dataframe(
        display_data[
            ["Month", "Unemployment Rate (%)"]
        ].round(2),
        hide_index=True,
        use_container_width=True
    )

    # ------------------------------------------------
    # COMPARISON PERIOD DETAILS
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Comparison Period Details")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Pre-COVID Period**")

        st.write(
            f"{pre_covid['Date'].min():%B %Y} "
            f"to {pre_covid['Date'].max():%B %Y}"
        )

        st.write(
            f"Available monthly observations: "
            f"{len(pre_covid)}"
        )

    with col2:

        st.markdown("**COVID-19 Comparison Period**")

        st.write("March 2020 to June 2020")

        st.write(
            f"Available monthly observations: "
            f"{len(covid_period)}"
        )

    # ------------------------------------------------
    # METHODOLOGY
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Methodology and Limitations")

    st.write(
        """
        - The pre-COVID period includes all available monthly
          observations before March 2020.
        - The COVID comparison period covers March 2020
          to June 2020.
        - Monthly unemployment rates are calculated by taking
          the unweighted average of available regional records.
        - Percentage-point change is calculated by subtracting
          the pre-COVID average from the COVID-period average.
        - Relative percentage change is calculated using the
          pre-COVID average as the baseline.
        - These comparisons are descriptive and do not establish
          that COVID-19 alone caused the observed changes.
        """
    )

    st.caption(
        "Source: Unemployment in India — Kaggle dataset."
    )
