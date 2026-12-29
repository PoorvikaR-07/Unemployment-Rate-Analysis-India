
import pandas as pd
import streamlit as st


def render_interactive_exploration(annual_df):

    st.subheader("Interactive Data Exploration")

    st.write(
        "Explore, filter and download India's annual "
        "unemployment statistics across states and survey periods."
    )

    # ---------------------------------------------
    # VALIDATE DATA
    # ---------------------------------------------

    required_columns = [
        "Survey_Period",
        "State",
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    missing = [
        col for col in required_columns
        if col not in annual_df.columns
    ]

    if missing:
        st.error("Missing columns: " + ", ".join(missing))
        return

    if annual_df.empty:
        st.warning("No annual data available.")
        return

    df = annual_df.copy()

    numeric_columns = [
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # ---------------------------------------------
    # SURVEY PERIOD ORDER
    # ---------------------------------------------

    period_order = [
        "2018-2019",
        "2019-2020",
        "2020-2021",
        "2021-2022",
        "2022-2023",
        "2023-2024",
        "2024-2025"
    ]

    available_periods = (
        df["Survey_Period"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    periods = [
        p for p in period_order
        if p in available_periods
    ]

    periods += sorted([
        p for p in available_periods
        if p not in periods
    ])

    if not periods:
        st.warning("No valid survey periods are available.")
        return

    # ---------------------------------------------
    # FILTER SECTION
    # ---------------------------------------------

    st.markdown("---")
    st.markdown("### Explore Your Data")

    col1, col2 = st.columns(2)

    with col1:
        selected_periods = st.multiselect(
            "Select Survey Periods",
            periods,
            default=periods,
            key="explore_periods"
        )

    with col2:

        state_options = sorted(
            df.loc[
                df["State"].astype(str).str.strip() != "All India",
                "State"
            ]
            .dropna()
            .unique()
            .tolist()
        )

        selected_states = st.multiselect(
            "Select States/UTs",
            state_options,
            default=state_options,
            key="explore_states"
        )

    col3, col4 = st.columns(2)

    with col3:
        selected_sector = st.selectbox(
            "Select Sector",
            ["Combined", "Rural", "Urban"],
            key="explore_sector"
        )

    with col4:
        selected_group = st.selectbox(
            "Select Demographic Group",
            ["Person", "Male", "Female"],
            key="explore_group"
        )

    # ---------------------------------------------
    # SELECT APPROPRIATE DATA COLUMN
    # ---------------------------------------------

    column_mapping = {
        ("Combined", "Person"): "Rural_Urban_Person",
        ("Rural", "Person"): "Rural_Person",
        ("Urban", "Person"): "Urban_Person",
        ("Combined", "Male"): "Rural_Urban_Male",
        ("Combined", "Female"): "Rural_Urban_Female"
    }

    if (selected_sector, selected_group) not in column_mapping:

        st.warning(
            "Gender-wise rural and urban breakdown is not "
            "available in the current annual dataset. "
            "Please select Combined for gender comparisons."
        )
        return

    selected_column = column_mapping[
        (selected_sector, selected_group)
    ]

    # ---------------------------------------------
    # FILTER DATA
    # ---------------------------------------------

    if not selected_periods:
        st.warning("Please select at least one survey period.")
        return

    if not selected_states:
        st.warning("Please select at least one state or UT.")
        return

    df["Survey_Period"] = df["Survey_Period"].astype(str)

    filtered_df = df[
        (df["Survey_Period"].isin(selected_periods))
        &
        (df["State"].isin(selected_states))
    ].copy()

    filtered_df = filtered_df.dropna(
        subset=[selected_column]
    )

    if filtered_df.empty:

        st.warning(
            "No data matches your selected filters. "
            "Please change your selections."
        )
        return

    filtered_df = filtered_df.rename(
        columns={
            selected_column: "Unemployment Rate (%)"
        }
    )

    filtered_df["Survey_Period"] = pd.Categorical(
        filtered_df["Survey_Period"],
        categories=periods,
        ordered=True
    )

    filtered_df = filtered_df.sort_values(
        ["Survey_Period", "State"]
    )

    filtered_df["Survey_Period"] = (
        filtered_df["Survey_Period"].astype(str)
    )

    # ---------------------------------------------
    # SUMMARY METRICS
    # ---------------------------------------------

    st.markdown("---")
    st.markdown("### Filtered Data Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "States/UTs Selected",
            filtered_df["State"].nunique()
        )

    with col2:
        st.metric(
            "Survey Periods",
            filtered_df["Survey_Period"].nunique()
        )

    with col3:
        average_rate = filtered_df[
            "Unemployment Rate (%)"
        ].mean()

        st.metric(
            "Average Unemployment",
            f"{average_rate:.2f}%"
        )

    st.caption(
        "The average is an unweighted mean of the available "
        "state-period observations in the filtered dataset. "
        "It is not a population-weighted national estimate."
    )

    # ---------------------------------------------
    # DATA TABLE
    # ---------------------------------------------

    st.markdown("---")
    st.markdown("### Filtered Unemployment Records")

    display_df = filtered_df[
        [
            "Survey_Period",
            "State",
            "Unemployment Rate (%)"
        ]
    ].copy()

    display_df["Unemployment Rate (%)"] = (
        display_df["Unemployment Rate (%)"].round(2)
    )

    st.dataframe(
        display_df.reset_index(drop=True),
        hide_index=True,
        use_container_width=True
    )

    # ---------------------------------------------
    # DOWNLOAD FILTERED DATA
    # ---------------------------------------------

    st.markdown("---")
    st.markdown("### Download Filtered Data")

    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_data,
        file_name="filtered_unemployment_analysis.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.caption(
        "Source: Annual Periodic Labour Force Survey (PLFS) data. "
        "Only available observations matching the selected filters "
        "are included."
    )
