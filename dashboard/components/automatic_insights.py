
import pandas as pd
import streamlit as st


def render_automatic_insights(annual_df):

    # ------------------------------------------------
    # PAGE STYLING
    # ------------------------------------------------

    st.markdown("""
        <style>
        div[data-testid="stMetric"] {
            background-color: #262730;
            border: 1px solid #41424b;
            padding: 15px;
            border-radius: 10px;
        }

        div[data-testid="stMetricLabel"] p {
            color: #FAFAFA !important;
        }

        div[data-testid="stMetricValue"] {
            color: #FAFAFA !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.subheader("Automatic Insights")

    st.write(
        "Explore automatically generated insights from "
        "India's annual unemployment statistics."
    )

    # ------------------------------------------------
    # VALIDATE DATA
    # ------------------------------------------------

    required_columns = [
        "Survey_Period",
        "State",
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in annual_df.columns
    ]

    if missing_columns:
        st.error(
            "Required columns are missing: "
            + ", ".join(missing_columns)
        )
        return

    if annual_df.empty:
        st.warning("No annual unemployment data available.")
        return

    # ------------------------------------------------
    # CHRONOLOGICAL SURVEY PERIOD ORDER
    # ------------------------------------------------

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
        annual_df["Survey_Period"]
        .dropna()
        .unique()
    )

    periods = [
        period for period in period_order
        if period in available_periods
    ]

    # Include any additional periods not in the predefined list.
    additional_periods = [
        period for period in available_periods
        if period not in periods
    ]

    periods.extend(sorted(additional_periods))

    if not periods:
        st.warning("No survey period data available.")
        return

    # ------------------------------------------------
    # SELECT SURVEY PERIOD
    # ------------------------------------------------

    selected_period = st.selectbox(
        "Select Survey Period for Insights",
        periods,
        index=len(periods) - 1,
        key="insight_period"
    )

    period_data = annual_df[
        annual_df["Survey_Period"] == selected_period
    ].copy()

    # Convert numerical columns
    numeric_columns = [
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    for col in numeric_columns:
        period_data[col] = pd.to_numeric(
            period_data[col],
            errors="coerce"
        )

    metric = "Rural_Urban_Person"

    # ------------------------------------------------
    # SEPARATE NATIONAL AND STATE DATA
    # ------------------------------------------------

    india_data = period_data[
        period_data["State"] == "All India"
    ]

    state_data = period_data[
        period_data["State"] != "All India"
    ].dropna(subset=[metric])

    if state_data.empty:
        st.warning(
            "No state-wise unemployment data available "
            "for this survey period."
        )
        return

    # ------------------------------------------------
    # NATIONAL UNEMPLOYMENT RATE
    # ------------------------------------------------

    st.markdown("### National Unemployment Overview")

    col1, col2 = st.columns(2)

    if not india_data.empty:

        national_rate = india_data.iloc[0][metric]

        with col1:
            if pd.notna(national_rate):
                st.metric(
                    "All India Unemployment Rate",
                    f"{national_rate:.1f}%"
                )
            else:
                st.metric(
                    "All India Unemployment Rate",
                    "N/A"
                )

        with col2:
            st.metric(
                "Survey Period",
                selected_period
            )

    else:
        national_rate = None

        st.warning(
            "All India unemployment data is unavailable "
            "for this survey period."
        )

    # ------------------------------------------------
    # HIGHEST AND LOWEST UNEMPLOYMENT
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### State-wise Highlights")

    highest = state_data.loc[
        state_data[metric].idxmax()
    ]

    lowest = state_data.loc[
        state_data[metric].idxmin()
    ]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Highest Unemployment",
            f"{highest[metric]:.1f}%"
        )
        st.caption(highest["State"])

    with col2:
        st.metric(
            "Lowest Unemployment",
            f"{lowest[metric]:.1f}%"
        )
        st.caption(lowest["State"])

    with col3:
        average_rate = state_data[metric].mean()

        st.metric(
            "State-wise Average",
            f"{average_rate:.2f}%"
        )

    st.info(
        f"{highest['State']} recorded the highest unemployment "
        f"rate at {highest[metric]:.1f}%, while "
        f"{lowest['State']} recorded the lowest rate at "
        f"{lowest[metric]:.1f}% during {selected_period}."
    )

    # ------------------------------------------------
    # TOP 5 AND BOTTOM 5 STATES
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Top 5 and Bottom 5 States/UTs")

    top_5 = state_data.nlargest(5, metric)[
        ["State", metric]
    ].reset_index(drop=True)

    bottom_5 = state_data.nsmallest(5, metric)[
        ["State", metric]
    ].reset_index(drop=True)

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Highest Unemployment Rates")

        top_5_display = top_5.rename(
            columns={
                "State": "State/UT",
                metric: "Unemployment Rate (%)"
            }
        )

        st.dataframe(
            top_5_display,
            hide_index=True,
            use_container_width=True
        )

    with col2:

        st.markdown("#### Lowest Unemployment Rates")

        bottom_5_display = bottom_5.rename(
            columns={
                "State": "State/UT",
                metric: "Unemployment Rate (%)"
            }
        )

        st.dataframe(
            bottom_5_display,
            hide_index=True,
            use_container_width=True
        )

    # ------------------------------------------------
    # RURAL VS URBAN COMPARISON
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Rural vs Urban Comparison")

    if not india_data.empty:

        india_row = india_data.iloc[0]

        rural = india_row["Rural_Person"]
        urban = india_row["Urban_Person"]

        if pd.notna(rural) and pd.notna(urban):

            difference = abs(rural - urban)

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Rural Unemployment",
                    f"{rural:.1f}%"
                )

            with col2:
                st.metric(
                    "Urban Unemployment",
                    f"{urban:.1f}%"
                )

            if rural > urban:

                st.info(
                    f"Rural unemployment was {difference:.1f} "
                    f"percentage points higher than urban "
                    f"unemployment in {selected_period}."
                )

            elif urban > rural:

                st.info(
                    f"Urban unemployment was {difference:.1f} "
                    f"percentage points higher than rural "
                    f"unemployment in {selected_period}."
                )

            else:

                st.info(
                    "Rural and urban unemployment rates "
                    "were equal during this period."
                )

        else:
            st.warning(
                "Rural or urban unemployment data is unavailable."
            )

    else:
        st.warning(
            "National rural and urban data is unavailable."
        )

    # ------------------------------------------------
    # GENDER COMPARISON
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Gender-wise Comparison")

    if not india_data.empty:

        male = india_row["Rural_Urban_Male"]
        female = india_row["Rural_Urban_Female"]

        if pd.notna(male) and pd.notna(female):

            gender_gap = abs(female - male)

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Male Unemployment",
                    f"{male:.1f}%"
                )

            with col2:
                st.metric(
                    "Female Unemployment",
                    f"{female:.1f}%"
                )

            if female > male:

                st.info(
                    f"Female unemployment was {gender_gap:.1f} "
                    f"percentage points higher than male "
                    f"unemployment during {selected_period}."
                )

            elif male > female:

                st.info(
                    f"Male unemployment was {gender_gap:.1f} "
                    f"percentage points higher than female "
                    f"unemployment during {selected_period}."
                )

            else:

                st.info(
                    "Male and female unemployment rates "
                    "were equal during this period."
                )

        else:
            st.warning(
                "Male or female unemployment data is unavailable."
            )

    else:
        st.warning(
            "National gender-wise data is unavailable."
        )

    # ------------------------------------------------
    # STATE-WISE AVERAGE EXPLANATION
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### State-wise Average Analysis")

    st.metric(
        "Average Across Available States/UTs",
        f"{average_rate:.2f}%"
    )

    st.caption(
        "This is an unweighted average of available state/UT "
        "unemployment rates. It is not the population-weighted "
        "All India unemployment estimate."
    )

    # ------------------------------------------------
    # NATIONAL YEAR-ON-YEAR TREND
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Year-on-Year Unemployment Trend")

    trend_data = annual_df[
        annual_df["State"] == "All India"
    ].copy()

    trend_data["Rate"] = pd.to_numeric(
        trend_data["Rural_Urban_Person"],
        errors="coerce"
    )

    trend_data = trend_data.dropna(
        subset=["Rate"]
    )

    # Apply chronological order
    trend_data["Survey_Period"] = pd.Categorical(
        trend_data["Survey_Period"],
        categories=periods,
        ordered=True
    )

    trend_data = trend_data.sort_values(
        "Survey_Period"
    )

    trend_data["Survey_Period"] = (
        trend_data["Survey_Period"].astype(str)
    )

    st.markdown("#### India's Unemployment Trend")

    if not trend_data.empty:

        st.line_chart(
            trend_data,
            x="Survey_Period",
            y="Rate",
            y_label="Unemployment Rate (%)",
            x_label="Survey Period"
        )

    else:

        st.warning(
            "National trend data is unavailable."
        )

    # ------------------------------------------------
    # PREVIOUS PERIOD COMPARISON
    # ------------------------------------------------

    st.markdown("#### Previous Survey Period Comparison")

    valid_trend = trend_data[
        trend_data["Rate"].notna()
    ].copy()

    current_data = valid_trend[
        valid_trend["Survey_Period"] == selected_period
    ]

    previous_data = valid_trend[
        valid_trend["Survey_Period"] != selected_period
    ]

    if not current_data.empty and not previous_data.empty:

        current_rate = current_data.iloc[0]["Rate"]

        previous_periods = [
            p for p in periods
            if p in previous_data["Survey_Period"].values
            and periods.index(p) < periods.index(selected_period)
        ]

        if previous_periods:

            previous_period = previous_periods[-1]

            previous_rate = previous_data[
                previous_data["Survey_Period"] == previous_period
            ]["Rate"].iloc[0]

            change = current_rate - previous_rate

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Current Period",
                    f"{current_rate:.1f}%"
                )

            with col2:
                st.metric(
                    "Previous Period",
                    f"{previous_rate:.1f}%"
                )

            with col3:
                st.metric(
                    "Change",
                    f"{change:+.1f} pp",
                    delta_color="inverse"
                )

            if change > 0:

                st.warning(
                    f"Unemployment increased by {change:.1f} "
                    f"percentage points from {previous_period} "
                    f"to {selected_period}."
                )

            elif change < 0:

                st.success(
                    f"Unemployment decreased by "
                    f"{abs(change):.1f} percentage points from "
                    f"{previous_period} to {selected_period}."
                )

            else:

                st.info(
                    "The unemployment rate remained unchanged "
                    "compared with the previous available period."
                )

        else:

            st.info(
                "No earlier survey period with valid national "
                "data is available for comparison."
            )

    elif not current_data.empty:

        st.info(
            "No previous survey period with valid national data "
            "is available for comparison."
        )

    else:

        st.warning(
            "National unemployment data for the selected period "
            "is unavailable, so a period comparison cannot be made."
        )

    
    # ------------------------------------------------
    # PHASE 3: STATE-WISE YEAR-ON-YEAR ANALYSIS
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Advanced State-wise Year-on-Year Analysis")

    # Find the previous available survey period
    previous_periods = [
        p for p in periods
        if periods.index(p) < periods.index(selected_period)
    ]

    if previous_periods:

        previous_period = previous_periods[-1]

        # Current period state data
        current_states = annual_df[
            (annual_df["Survey_Period"] == selected_period) &
            (annual_df["State"] != "All India")
        ][["State", "Rural_Urban_Person"]].copy()

        # Previous period state data
        previous_states = annual_df[
            (annual_df["Survey_Period"] == previous_period) &
            (annual_df["State"] != "All India")
        ][["State", "Rural_Urban_Person"]].copy()

        # Convert values to numeric
        current_states["Rural_Urban_Person"] = pd.to_numeric(
            current_states["Rural_Urban_Person"],
            errors="coerce"
        )

        previous_states["Rural_Urban_Person"] = pd.to_numeric(
            previous_states["Rural_Urban_Person"],
            errors="coerce"
        )

        # Rename columns
        current_states = current_states.rename(
            columns={
                "Rural_Urban_Person": "Current Rate (%)"
            }
        )

        previous_states = previous_states.rename(
            columns={
                "Rural_Urban_Person": "Previous Rate (%)"
            }
        )

        # Match states present in both periods
        comparison = pd.merge(
            current_states,
            previous_states,
            on="State",
            how="inner"
        )

        comparison = comparison.dropna(
            subset=["Current Rate (%)", "Previous Rate (%)"]
        )

        # Calculate percentage-point change
        comparison["Change (pp)"] = (
            comparison["Current Rate (%)"] -
            comparison["Previous Rate (%)"]
        )

        if not comparison.empty:

            comparison = comparison.sort_values(
                "Change (pp)",
                ascending=False
            )

            increased = comparison[
                comparison["Change (pp)"] > 0
            ]

            decreased = comparison[
                comparison["Change (pp)"] < 0
            ]

            unchanged = comparison[
                comparison["Change (pp)"] == 0
            ]

            # Summary metrics
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "States with Increased Unemployment",
                    len(increased)
                )

            with col2:
                st.metric(
                    "States with Decreased Unemployment",
                    len(decreased)
                )

            with col3:
                st.metric(
                    "States with No Change",
                    len(unchanged)
                )

            st.caption(
                f"Comparison: {previous_period} vs {selected_period}. "
                "Only states with valid data in both periods are included."
            )

            # Highest increase and decrease
            st.markdown("#### Biggest Changes Across States")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Largest Increase**")

                if not increased.empty:

                    highest_increase = increased.iloc[0]

                    st.metric(
                        highest_increase["State"],
                        f"{highest_increase['Change (pp)']:+.2f} pp"
                    )

                else:
                    st.info("No increase recorded.")

            with col2:

                st.markdown("**Largest Decrease**")

                if not decreased.empty:

                    highest_decrease = decreased.iloc[-1]

                    st.metric(
                        highest_decrease["State"],
                        f"{highest_decrease['Change (pp)']:+.2f} pp"
                    )

                else:
                    st.info("No decrease recorded.")

            # Top increasing states
            st.markdown("#### Top 5 States with Increasing Unemployment")

            if not increased.empty:

                st.dataframe(
                    increased.sort_values(
                        "Change (pp)",
                        ascending=False
                    ).head(5).reset_index(drop=True),
                    hide_index=True,
                    use_container_width=True
                )

            else:
                st.info("No states experienced an increase.")

            # Top decreasing states
            st.markdown("#### Top 5 States with Decreasing Unemployment")

            if not decreased.empty:

                st.dataframe(
                    decreased.sort_values(
                        "Change (pp)",
                        ascending=True
                    ).head(5).reset_index(drop=True),
                    hide_index=True,
                    use_container_width=True
                )

            else:
                st.info("No states experienced a decrease.")

            # Full comparison chart
            st.markdown("#### State-wise Unemployment Change")

            chart_data = comparison.sort_values(
                "Change (pp)",
                ascending=True
            )

            st.bar_chart(
                chart_data,
                x="State",
                y="Change (pp)",
                horizontal=True,
                x_label="State/UT",
                y_label="Change in Percentage Points"
            )

            # Complete comparison table
            st.markdown("#### Complete State-wise Comparison")

            st.dataframe(
                comparison.sort_values(
                    "Change (pp)",
                    ascending=False
                ).reset_index(drop=True),
                hide_index=True,
                use_container_width=True
            )

            st.caption(
                "Positive values indicate an increase in unemployment. "
                "Negative values indicate a decrease. "
                "Changes are measured in percentage points (pp), "
                "not percentage change."
            )

        else:

            st.warning(
                "No comparable state-wise records were found "
                "for these two survey periods."
            )

    else:

        st.info(
            "Select a later survey period to compare state-wise "
            "unemployment changes with an earlier period."
        )

    
    # ------------------------------------------------
    # PHASE 3: STATE-WISE RURAL-URBAN AND GENDER GAP
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### State-wise Rural–Urban and Gender Gap Analysis")

    # Prepare state-wise data for the selected period
    gap_data = period_data[
        period_data["State"] != "All India"
    ].copy()

    gap_columns = [
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    for col in gap_columns:
        gap_data[col] = pd.to_numeric(
            gap_data[col],
            errors="coerce"
        )

    # ------------------------------------------------
    # RURAL-URBAN GAP
    # ------------------------------------------------

    st.markdown("#### 1. State-wise Rural vs Urban Unemployment")

    rural_urban = gap_data[
        ["State", "Rural_Person", "Urban_Person"]
    ].dropna(
        subset=["Rural_Person", "Urban_Person"]
    ).copy()

    if not rural_urban.empty:

        rural_urban["Rural-Urban Gap (pp)"] = (
            rural_urban["Rural_Person"] -
            rural_urban["Urban_Person"]
        )

        rural_urban["Absolute Gap (pp)"] = (
            rural_urban["Rural-Urban Gap (pp)"].abs()
        )

        largest_gap = rural_urban.loc[
            rural_urban["Absolute Gap (pp)"].idxmax()
        ]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "States with Higher Rural Rate",
                int((rural_urban["Rural-Urban Gap (pp)"] > 0).sum())
            )

        with col2:
            st.metric(
                "States with Higher Urban Rate",
                int((rural_urban["Rural-Urban Gap (pp)"] < 0).sum())
            )

        with col3:
            st.metric(
                "Largest Absolute Gap",
                f"{largest_gap['Absolute Gap (pp)']:.2f} pp"
            )

        st.caption(
            f"Largest gap: {largest_gap['State']}. "
            "Positive values mean rural unemployment is higher; "
            "negative values mean urban unemployment is higher."
        )

        st.markdown("**Rural and Urban Unemployment Comparison**")

        rural_urban_chart = rural_urban[
            ["State", "Rural_Person", "Urban_Person"]
        ].melt(
            id_vars="State",
            var_name="Sector",
            value_name="Unemployment Rate (%)"
        )

        rural_urban_chart["Sector"] = (
            rural_urban_chart["Sector"].map({
                "Rural_Person": "Rural",
                "Urban_Person": "Urban"
            })
        )

        import plotly.express as px

        fig = px.bar(
            rural_urban_chart,
            x="State",
            y="Unemployment Rate (%)",
            color="Sector",
            barmode="group",
            title="Rural vs Urban Unemployment Across States",
            color_discrete_sequence=["#60A5FA", "#A78BFA"]
        )

        fig.update_layout(
            xaxis_title="State/UT",
            yaxis_title="Unemployment Rate (%)",
            xaxis_tickangle=-45,
            template="plotly_dark",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.markdown("**States Ranked by Rural–Urban Gap**")

        st.dataframe(
            rural_urban.sort_values(
                "Absolute Gap (pp)",
                ascending=False
            )[
                [
                    "State",
                    "Rural_Person",
                    "Urban_Person",
                    "Rural-Urban Gap (pp)"
                ]
            ].rename(
                columns={
                    "Rural_Person": "Rural Rate (%)",
                    "Urban_Person": "Urban Rate (%)"
                }
            ).reset_index(drop=True),
            hide_index=True,
            use_container_width=True
        )

    else:

        st.warning(
            "Insufficient rural and urban data for state-wise comparison."
        )

    # ------------------------------------------------
    # GENDER GAP
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("#### 2. State-wise Male vs Female Unemployment")

    gender_data = gap_data[
        ["State", "Rural_Urban_Male", "Rural_Urban_Female"]
    ].dropna(
        subset=["Rural_Urban_Male", "Rural_Urban_Female"]
    ).copy()

    if not gender_data.empty:

        gender_data["Gender Gap (pp)"] = (
            gender_data["Rural_Urban_Female"] -
            gender_data["Rural_Urban_Male"]
        )

        gender_data["Absolute Gap (pp)"] = (
            gender_data["Gender Gap (pp)"].abs()
        )

        largest_gender_gap = gender_data.loc[
            gender_data["Absolute Gap (pp)"].idxmax()
        ]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "States with Higher Female Rate",
                int((gender_data["Gender Gap (pp)"] > 0).sum())
            )

        with col2:
            st.metric(
                "States with Higher Male Rate",
                int((gender_data["Gender Gap (pp)"] < 0).sum())
            )

        with col3:
            st.metric(
                "Largest Absolute Gender Gap",
                f"{largest_gender_gap['Absolute Gap (pp)']:.2f} pp"
            )

        st.caption(
            f"Largest gender gap: {largest_gender_gap['State']}. "
            "Positive values mean female unemployment is higher; "
            "negative values mean male unemployment is higher."
        )

        st.markdown("**Male and Female Unemployment Comparison**")

        gender_chart = gender_data[
            ["State", "Rural_Urban_Male", "Rural_Urban_Female"]
        ].melt(
            id_vars="State",
            var_name="Gender",
            value_name="Unemployment Rate (%)"
        )

        gender_chart["Gender"] = gender_chart["Gender"].map({
            "Rural_Urban_Male": "Male",
            "Rural_Urban_Female": "Female"
        })

        fig = px.bar(
            gender_chart,
            x="State",
            y="Unemployment Rate (%)",
            color="Gender",
            barmode="group",
            title="Male vs Female Unemployment Across States",
            color_discrete_sequence=["#60A5FA", "#F472B6"]
        )

        fig.update_layout(
            xaxis_title="State/UT",
            yaxis_title="Unemployment Rate (%)",
            xaxis_tickangle=-45,
            template="plotly_dark",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.markdown("**States Ranked by Gender Gap**")

        st.dataframe(
            gender_data.sort_values(
                "Absolute Gap (pp)",
                ascending=False
            )[
                [
                    "State",
                    "Rural_Urban_Male",
                    "Rural_Urban_Female",
                    "Gender Gap (pp)"
                ]
            ].rename(
                columns={
                    "Rural_Urban_Male": "Male Rate (%)",
                    "Rural_Urban_Female": "Female Rate (%)"
                }
            ).reset_index(drop=True),
            hide_index=True,
            use_container_width=True
        )

    else:

        st.warning(
            "Insufficient male and female data for state-wise comparison."
        )

    st.caption(
        "Gap calculations use percentage-point differences. "
        "Only states with valid values for both groups are included. "
        "These comparisons describe differences and do not establish causes."
    )


    # ------------------------------------------------
    # PHASE 3: INTERACTIVE STATE TREND ANALYSIS
    # ------------------------------------------------

    st.markdown("---")
    st.markdown("### Interactive State Trend Analysis")

    st.write(
        "Select a state or Union Territory to explore its "
        "unemployment trends across different survey periods."
    )

    # ------------------------------------------------
    # STATE SELECTION
    # ------------------------------------------------

    state_options = sorted(
        annual_df.loc[
            annual_df["State"] != "All India",
            "State"
        ].dropna().unique().tolist()
    )

    if state_options:

        selected_state = st.selectbox(
            "Select State/UT",
            state_options,
            key="advanced_selected_state"
        )

        # ------------------------------------------------
        # FILTER SELECTED STATE DATA
        # ------------------------------------------------

        state_trend = annual_df[
            annual_df["State"] == selected_state
        ].copy()

        state_numeric_columns = [
            "Rural_Urban_Person",
            "Rural_Person",
            "Urban_Person",
            "Rural_Urban_Male",
            "Rural_Urban_Female"
        ]

        for col in state_numeric_columns:
            state_trend[col] = pd.to_numeric(
                state_trend[col],
                errors="coerce"
            )

        # Apply chronological ordering
        state_trend["Survey_Period"] = pd.Categorical(
            state_trend["Survey_Period"],
            categories=periods,
            ordered=True
        )

        state_trend = state_trend.sort_values(
            "Survey_Period"
        ).copy()

        state_trend["Survey_Period"] = (
            state_trend["Survey_Period"].astype(str)
        )

        state_trend = state_trend.reset_index(drop=True)

        # ------------------------------------------------
        # OVERALL UNEMPLOYMENT TREND
        # ------------------------------------------------

        st.markdown("#### Overall Unemployment Trend")

        valid_state_data = state_trend.dropna(
            subset=["Rural_Urban_Person"]
        )

        if not valid_state_data.empty:

            latest_row = valid_state_data.iloc[-1]

            highest_row = valid_state_data.loc[
                valid_state_data["Rural_Urban_Person"].idxmax()
            ]

            lowest_row = valid_state_data.loc[
                valid_state_data["Rural_Urban_Person"].idxmin()
            ]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Latest Unemployment Rate",
                    f"{latest_row['Rural_Urban_Person']:.1f}%"
                )
                st.caption(latest_row["Survey_Period"])

            with col2:
                st.metric(
                    "Highest Recorded Rate",
                    f"{highest_row['Rural_Urban_Person']:.1f}%"
                )
                st.caption(highest_row["Survey_Period"])

            with col3:
                st.metric(
                    "Lowest Recorded Rate",
                    f"{lowest_row['Rural_Urban_Person']:.1f}%"
                )
                st.caption(lowest_row["Survey_Period"])

            import plotly.express as px

            fig = px.line(
                valid_state_data,
                x="Survey_Period",
                y="Rural_Urban_Person",
                markers=True,
                title=f"Unemployment Trend - {selected_state}"
            )

            fig.update_layout(
                xaxis_title="Survey Period",
                yaxis_title="Unemployment Rate (%)",
                template="plotly_dark",
                height=420
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # ------------------------------------------------
            # YEAR-ON-YEAR CHANGE
            # ------------------------------------------------

            st.markdown("#### Year-on-Year Unemployment Changes")

            state_change = valid_state_data[
                ["Survey_Period", "Rural_Urban_Person"]
            ].copy()

            state_change["Previous Rate (%)"] = (
                state_change["Rural_Urban_Person"].shift(1)
            )

            state_change["Change (pp)"] = (
                state_change["Rural_Urban_Person"] -
                state_change["Previous Rate (%)"]
            )

            state_change = state_change.rename(
                columns={
                    "Survey_Period": "Survey Period",
                    "Rural_Urban_Person": "Current Rate (%)"
                }
            )

            st.dataframe(
                state_change[
                    [
                        "Survey Period",
                        "Previous Rate (%)",
                        "Current Rate (%)",
                        "Change (pp)"
                    ]
                ].round(2),
                hide_index=True,
                use_container_width=True
            )

        else:

            st.warning(
                "Overall unemployment data is unavailable "
                "for this state."
            )

        # ------------------------------------------------
        # RURAL VS URBAN TREND
        # ------------------------------------------------

        st.markdown("---")
        st.markdown("#### Rural vs Urban Unemployment Trend")

        rural_urban_trend = state_trend[
            [
                "Survey_Period",
                "Rural_Person",
                "Urban_Person"
            ]
        ].melt(
            id_vars="Survey_Period",
            var_name="Sector",
            value_name="Unemployment Rate (%)"
        )

        rural_urban_trend["Sector"] = (
            rural_urban_trend["Sector"].map({
                "Rural_Person": "Rural",
                "Urban_Person": "Urban"
            })
        )

        rural_urban_trend = rural_urban_trend.dropna(
            subset=["Unemployment Rate (%)"]
        )

        if not rural_urban_trend.empty:

            fig = px.line(
                rural_urban_trend,
                x="Survey_Period",
                y="Unemployment Rate (%)",
                color="Sector",
                markers=True,
                title=f"Rural vs Urban - {selected_state}",
                color_discrete_sequence=[
                    "#60A5FA",
                    "#A78BFA"
                ]
            )

            fig.update_layout(
                xaxis_title="Survey Period",
                yaxis_title="Unemployment Rate (%)",
                template="plotly_dark",
                height=420
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "Rural and urban trend data is unavailable."
            )

        # ------------------------------------------------
        # MALE VS FEMALE TREND
        # ------------------------------------------------

        st.markdown("---")
        st.markdown("#### Male vs Female Unemployment Trend")

        gender_trend = state_trend[
            [
                "Survey_Period",
                "Rural_Urban_Male",
                "Rural_Urban_Female"
            ]
        ].melt(
            id_vars="Survey_Period",
            var_name="Gender",
            value_name="Unemployment Rate (%)"
        )

        gender_trend["Gender"] = gender_trend["Gender"].map({
            "Rural_Urban_Male": "Male",
            "Rural_Urban_Female": "Female"
        })

        gender_trend = gender_trend.dropna(
            subset=["Unemployment Rate (%)"]
        )

        if not gender_trend.empty:

            fig = px.line(
                gender_trend,
                x="Survey_Period",
                y="Unemployment Rate (%)",
                color="Gender",
                markers=True,
                title=f"Male vs Female - {selected_state}",
                color_discrete_sequence=[
                    "#60A5FA",
                    "#F472B6"
                ]
            )

            fig.update_layout(
                xaxis_title="Survey Period",
                yaxis_title="Unemployment Rate (%)",
                template="plotly_dark",
                height=420
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "Gender-wise trend data is unavailable."
            )

    else:

        st.warning(
            "No state or Union Territory data is available."
        )


    # ------------------------------------------------
    # DATA INTERPRETATION AND SOURCE
    # ------------------------------------------------

    st.markdown("---")

    st.caption(
        "Interpretation: These insights describe observed "
        "unemployment patterns and differences across states, "
        "regions and gender groups. They do not establish "
        "causation."
    )

    st.caption(
        "Source: Period-wise PLFS annual data. "
        "State-wise averages are unweighted."
    )
