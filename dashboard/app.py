
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="India Unemployment Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

ANNUAL_FILE = DATA_DIR / "statewise_unemployment_annual.csv"
MONTHLY_FILE = DATA_DIR / "plfs_monthly_2025_2026_cleaned.csv"

sys.path.append(str(Path(__file__).resolve().parent))

from components.explanations import EXPLANATIONS
from components.state_heatmap import render_state_heatmap
from components.automatic_insights import render_automatic_insights
from components.covid_analysis import render_covid_analysis
from components.demographic_analysis import render_demographic_analysis
from components.data_export import render_data_export
from components.methodology import render_methodology
from components.interactive_exploration import render_interactive_exploration
from components.model_evaluation import render_model_evaluation
from components.correlation_analysis import render_correlation_analysis
from components.advanced_trends import render_advanced_trends


# ==================================================
# GLOBAL DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #09090f;
    --sidebar: #10101a;
    --card: #171724;
    --purple: #9b5cff;
    --blue: #4f8cff;
    --pink: #e45bda;
    --text: #f5f3ff;
    --muted: #9292aa;
    --border: rgba(255,255,255,0.08);
}

/* APPLICATION */

.stApp {
    background:
        radial-gradient(
            ellipse at 85% 0%,
            rgba(102,55,180,0.18),
            transparent 38%
        ),
        radial-gradient(
            ellipse at 10% 90%,
            rgba(49,89,180,0.10),
            transparent 35%
        ),
        var(--bg);

    color: var(--text);
    font-family: 'Inter', sans-serif;
}

/* MAIN CONTENT */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

/* STREAMLIT HEADER */

header[data-testid="stHeader"] {
    background: transparent;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #12111d,
        #0c0c14
    );

    border-right: 1px solid var(--border);

    min-width: 290px;
    width: 290px !important;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
    width: 290px !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: white;
}

[data-testid="stSidebar"] p {
    color: var(--muted);
}

/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] [data-testid="stRadio"] {
    width: 100%;
}

/* Individual clickable navigation boxes */

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    display: flex;
    align-items: center;

    width: 100%;
    box-sizing: border-box;

    padding: 13px 16px;
    margin-bottom: 9px;

    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.07);

    background: rgba(255,255,255,0.025);

    transition: all 0.2s ease;
    cursor: pointer;
}

/* Hide radio circles */

[data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child {
    display: none !important;
}

/* Navigation text */

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #c7c5d8 !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    margin: 0 !important;
}

/* Hover effect */

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(155,92,255,0.13);
    border-color: rgba(155,92,255,0.4);
    transform: translateX(3px);
}

/* Selected navigation box */

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(
        110deg,
        rgba(128,81,232,0.30),
        rgba(163,79,224,0.16)
    );

    border: 1px solid rgba(155,92,255,0.65);

    box-shadow: 0 4px 15px rgba(155,92,255,0.10);
}

/* Selected navigation text */

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* HEADINGS */

h1, h2, h3, h4 {
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    letter-spacing: -0.5px;
}

h1 {
    font-weight: 800 !important;
}

h2, h3 {
    font-weight: 700 !important;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(35,31,55,0.95),
        rgba(22,22,36,0.95)
    );

    border: 1px solid rgba(155,92,255,0.20);
    border-radius: 17px;
    padding: 22px 20px;

    box-shadow: 0 8px 30px rgba(0,0,0,0.22);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: rgba(155,92,255,0.65);
    box-shadow: 0 12px 35px rgba(155,92,255,0.12);
}

[data-testid="stMetricLabel"] p {
    color: #aaa5c5 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: white !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

/* CHARTS */

div[data-testid="stPlotlyChart"] {
    background: rgba(23,23,36,0.8);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 12px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
}

/* TABLES */

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
}

/* FEATURE CARDS */

.feature-card {
    min-height: 150px;
    padding: 23px;
    border-radius: 17px;

    background: linear-gradient(
        145deg,
        rgba(37,32,57,0.95),
        rgba(21,21,34,0.95)
    );

    border: 1px solid rgba(255,255,255,0.07);
    margin-bottom: 14px;
    transition: all 0.25s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: rgba(155,92,255,0.55);
    box-shadow: 0 12px 30px rgba(155,92,255,0.10);
}

.feature-card h4 {
    color: white;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 12px;
}

.feature-card p {
    color: #aaa8bd;
    font-size: 12px;
    line-height: 1.7;
}

/* BUTTONS */

.stButton > button {
    background: linear-gradient(
        110deg,
        #8051e8,
        #a34fe0
    );

    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(
        110deg,
        #986aff,
        #c064ed
    );

    color: white;
    box-shadow: 0 5px 20px rgba(155,92,255,0.25);
    border: none;
}

/* INPUTS */

[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background: #1b1a29;
    border-color: rgba(255,255,255,0.12);
    border-radius: 10px;
    color: white;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* DIVIDERS */

hr {
    border-color: rgba(255,255,255,0.09);
}

/* CAPTIONS */

[data-testid="stCaptionContainer"] {
    color: #9292aa;
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: rgba(25,24,39,0.75);
    border: 1px solid var(--border);
    border-radius: 12px;
}

/* FOOTER */

.custom-footer {
    text-align: center;
    padding: 25px 10px;
    color: #77758b;
    font-size: 11px;
    border-top: 1px solid rgba(255,255,255,0.08);
    margin-top: 35px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD AND VALIDATE DATA
# ==================================================

@st.cache_data
def load_data():

    if not ANNUAL_FILE.exists():
        raise FileNotFoundError(
            f"Annual dataset not found: {ANNUAL_FILE}"
        )

    if not MONTHLY_FILE.exists():
        raise FileNotFoundError(
            f"Monthly dataset not found: {MONTHLY_FILE}"
        )

    annual = pd.read_csv(ANNUAL_FILE)
    monthly = pd.read_csv(MONTHLY_FILE)

    annual_required = [
        "State",
        "Survey_Period",
        "Survey_Start_Year",
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    monthly_required = [
        "Month",
        "Sector",
        "Age Group",
        "Male",
        "Female",
        "Person"
    ]

    missing_annual = [
        col for col in annual_required
        if col not in annual.columns
    ]

    missing_monthly = [
        col for col in monthly_required
        if col not in monthly.columns
    ]

    if missing_annual:
        raise ValueError(
            f"Annual dataset is missing columns: {missing_annual}"
        )

    if missing_monthly:
        raise ValueError(
            f"Monthly dataset is missing columns: {missing_monthly}"
        )

    # Convert annual numerical columns
    annual_numeric = [
        "Survey_Start_Year",
        "Rural_Urban_Person",
        "Rural_Person",
        "Urban_Person",
        "Rural_Urban_Male",
        "Rural_Urban_Female"
    ]

    for col in annual_numeric:
        annual[col] = pd.to_numeric(
            annual[col],
            errors="coerce"
        )

    # Convert monthly numerical columns
    monthly["Month"] = pd.to_datetime(
        monthly["Month"],
        errors="coerce"
    )

    for col in ["Male", "Female", "Person"]:
        monthly[col] = pd.to_numeric(
            monthly[col],
            errors="coerce"
        )

    return annual, monthly


try:

    annual_df, monthly_df = load_data()

except Exception as error:

    st.error(f"Could not load datasets: {error}")
    st.stop()


# ==================================================
# NAVIGATION STATE
# ==================================================

if "navigation_request" in st.session_state:

    st.session_state["main_navigation"] = (
        st.session_state.pop("navigation_request")
    )


# ==================================================
# SIDEBAR BRANDING
# ==================================================

st.sidebar.html("""
<div style="padding: 8px 0 25px 0;">

    <div style="
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 10px;
    ">

        <div style="
            background: linear-gradient(135deg,#9b5cff,#e45bda);
            width: 42px;
            height: 42px;
            border-radius: 13px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 21px;
            font-weight: 800;
        ">
            ◈
        </div>

        <div>

            <div style="
                color: white;
                font-size: 18px;
                font-weight: 800;
            ">
                INDIA ANALYTICS
            </div>

            <div style="
                color: #9292aa;
                font-size: 10px;
                letter-spacing: 1px;
                margin-top: 3px;
            ">
                INTELLIGENCE PLATFORM
            </div>

        </div>

    </div>

    <div style="
        background: linear-gradient(90deg,#9b5cff,#e45bda);
        height: 2px;
        border-radius: 5px;
        margin-top: 22px;
    "></div>

</div>
""")


st.sidebar.markdown(
    """
    <p style="
        color:#77758b;
        font-size:11px;
        font-weight:700;
        letter-spacing:2px;
    ">
        WORKSPACE
    </p>
    """,
    unsafe_allow_html=True
)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

pages = [
    "Overview",
    "Annual Analysis",
    "Monthly Analysis",
    "State-wise Analysis",
    "Automatic Insights",
    "Interactive Exploration",
    "Model Evaluation",
    "Correlation Analysis",
    "Advanced Trend Analysis",
    "COVID-19 Analysis",
    "Demographic Analysis",
    "Data Export",
    "Methodology"
]

page_icons = {
    "Overview": "⌂  Overview",
    "Annual Analysis": "◷  Annual Analysis",
    "Monthly Analysis": "▤  Monthly Analysis",
    "State-wise Analysis": "◈  State-wise Analysis",
    "Automatic Insights": "✧  Automatic Insights",
    "Interactive Exploration": "✦  Interactive Exploration",
    "Model Evaluation": "⚙  Model Evaluation",
    "Correlation Analysis": "⚛  Correlation Analysis",
    "Advanced Trend Analysis": "⤴  Advanced Trend Analysis",
    "COVID-19 Analysis": "◉  COVID-19 Analysis",
    "Demographic Analysis": "♙  Demographic Analysis",
    "Data Export": "⇩  Data Export",
    "Methodology": "▧  Methodology"
}

page = st.sidebar.radio(
    "Navigation",
    pages,
    key="main_navigation",
    format_func=lambda x: page_icons[x]
)

st.sidebar.markdown("---")


# ==================================================
# SIDEBAR DATA STATUS
# ==================================================

st.sidebar.html("""
<div style="
    padding: 14px;
    background: rgba(155,92,255,0.08);
    border: 1px solid rgba(155,92,255,0.18);
    border-radius: 12px;
">

    <div style="
        color: #a98aff;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
    ">
        DATA STATUS
    </div>

    <div style="
        color: #e8e5f5;
        font-size: 12px;
        margin-top: 10px;
    ">
        ● Annual PLFS data loaded
    </div>

    <div style="
        color: #e8e5f5;
        font-size: 12px;
        margin-top: 7px;
    ">
        ● Monthly PLFS data loaded
    </div>

</div>
""")


# ==================================================
# PAGE HEADER
# ==================================================

st.html("""
<div class="hero" style="
    position: relative;
    overflow: hidden;
    padding: 38px;
    border-radius: 22px;
    background: linear-gradient(
        115deg,
        rgba(102,60,190,0.30),
        rgba(35,75,160,0.18),
        rgba(20,20,35,0.9)
    );
    border: 1px solid rgba(155,92,255,0.28);
    margin-bottom: 30px;
    box-shadow: 0 15px 45px rgba(0,0,0,0.25);
">

    <div style="
        color: #b99aff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
    ">
        INDIA · LABOUR MARKET INTELLIGENCE
    </div>

    <div style="
        color: white;
        font-size: 36px;
        font-weight: 800;
        margin-top: 13px;
        letter-spacing: -1.5px;
    ">
        India Unemployment Analytics
    </div>

    <div style="
        color: #c2bfd5;
        font-size: 14px;
        margin-top: 10px;
        max-width: 700px;
        line-height: 1.7;
    ">
        An interactive intelligence platform exploring
        unemployment trends, regional differences and
        demographic patterns across India.
    </div>

</div>
""")


# ==================================================
# OVERVIEW
# ==================================================

if page == "Overview":

    st.markdown("""
    <div style="
        color:#b99aff;
        font-size:11px;
        font-weight:800;
        letter-spacing:2px;
        margin-bottom:10px;
    ">
        DASHBOARD OVERVIEW
    </div>
    """, unsafe_allow_html=True)

    st.header("Your Labour Market Intelligence")

    st.write(
        "Explore India's unemployment patterns through "
        "historical observations and official PLFS datasets. "
        "Annual and monthly sources are analysed separately "
        "because their methodologies differ."
    )

    latest_annual = annual_df[
        annual_df["State"] == "All India"
    ].sort_values("Survey_Start_Year")

    monthly_valid = monthly_df.dropna(
        subset=["Month"]
    )

    st.markdown("### Key Performance Indicators")

    col1, col2, col3 = st.columns(3)

    if not latest_annual.empty:

        latest = latest_annual.iloc[-1]

        rate = latest["Rural_Urban_Person"]

        col1.metric(
            "National Unemployment Rate",
            f"{rate:.1f}%" if pd.notna(rate) else "N/A"
        )

        col2.metric(
            "Latest Survey Period",
            str(latest["Survey_Period"])
        )

    else:

        col1.metric("National Unemployment Rate", "N/A")
        col2.metric("Latest Survey Period", "N/A")

    col3.metric(
        "Monthly Data Records",
        f"{len(monthly_valid):,}"
    )

    if not monthly_valid.empty:

        st.caption(
            "Monthly data covers "
            f"{monthly_valid['Month'].min():%B %Y} to "
            f"{monthly_valid['Month'].max():%B %Y}."
        )

    st.markdown("---")

    st.markdown("### Explore Your Workspace")

    st.caption(
        "Select an analytical module to explore the data."
    )

    feature_rows = [
        [
            (
                "Annual Analysis",
                "Explore national unemployment trends and state-level comparisons."
            ),
            (
                "Monthly Analysis",
                "Examine recent monthly unemployment patterns and sector-wise trends."
            ),
            (
                "State-wise Analysis",
                "Visualise unemployment distribution across Indian states and union territories."
            )
        ],
        [
            (
                "Automatic Insights",
                "Discover automatically generated statistical observations from annual PLFS data."
            ),
            (
                "COVID-19 Analysis",
                "Explore historical unemployment patterns before and during the pandemic."
            ),
            (
                "Demographic Analysis",
                "Compare unemployment across gender, age groups and sectors."
            )
        ],
        [
            (
                "Data Export",
                "Download project datasets for further analysis and research."
            ),
            (
                "Methodology",
                "Understand data sources, cleaning methods and analytical limitations."
            )
        ]
    ]

    for row in feature_rows:

        columns = st.columns(3)

        for column, item in zip(columns, row):

            title, description = item

            with column:

                st.markdown(
                    f"""
                    <div class="feature-card">
                        <h4>{title}</h4>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button(
                    "Open Module →",
                    key=f"open_{title}",
                    use_container_width=True
                ):

                    st.session_state["navigation_request"] = title
                    st.rerun()

    st.markdown("---")

    st.info(
        "Data integrity note: Official PLFS and Kaggle datasets "
        "have different sources and methodologies. Their rates "
        "are not combined into one continuous series."
    )


# ==================================================
# ANNUAL ANALYSIS
# ==================================================

elif page == "Annual Analysis":

    st.header("Annual Unemployment Analysis")

    periods = (
        annual_df[["Survey_Period", "Survey_Start_Year"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Survey_Start_Year")
    )

    period_options = periods["Survey_Period"].tolist()

    selected_periods = st.sidebar.multiselect(
        "Select survey periods",
        period_options,
        default=period_options
    )

    selected_data = annual_df[
        annual_df["Survey_Period"].isin(selected_periods)
    ].copy()

    if selected_data.empty:

        st.warning("Select at least one survey period.")
    
    else:

        india_data = selected_data[
            selected_data["State"] == "All India"
        ].sort_values("Survey_Start_Year")

        if not india_data.empty:

            latest = india_data.iloc[-1]

            col1, col2, col3 = st.columns(3)

            rate = latest["Rural_Urban_Person"]

            col1.metric(
                "Latest Unemployment Rate",
                f"{rate:.1f}%" if pd.notna(rate) else "N/A"
            )

            col2.metric(
                "Survey Period",
                latest["Survey_Period"]
            )

            col3.metric(
                "States / UTs in dataset",
                selected_data[
                    selected_data["State"] != "All India"
                ]["State"].nunique()
            )

        st.subheader("Annual Unemployment Trend")

        with st.expander("What does this graph mean?"):
            st.write(
                EXPLANATIONS["annual_trend"]["description"]
            )

        if not india_data.empty:

            fig = px.line(
                india_data,
                x="Survey_Period",
                y="Rural_Urban_Person",
                markers=True,
                title="India's Annual Unemployment Rate",
                labels={
                    "Survey_Period": "Survey Period",
                    "Rural_Urban_Person": "Unemployment Rate (%)"
                },
                template="plotly_dark"
            )

            fig.update_traces(line=dict(width=3))

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.warning(
                "No All India records for the selected periods."
            )

        state_data = selected_data[
            selected_data["State"] != "All India"
        ].copy()

        if not state_data.empty:

            st.subheader("State-wise Unemployment Comparison")

            with st.expander("What does this graph mean?"):
                st.write(
                    EXPLANATIONS["state_comparison"]["description"]
                )

            available_periods = (
                state_data[["Survey_Period", "Survey_Start_Year"]]
                .drop_duplicates()
                .sort_values("Survey_Start_Year")["Survey_Period"]
                .tolist()
            )

            chosen_period = st.selectbox(
                "Choose a survey period for state comparison",
                available_periods,
                key="state_period"
            )

            comparison = state_data[
                state_data["Survey_Period"] == chosen_period
            ].dropna(
                subset=["Rural_Urban_Person"]
            ).sort_values(
                "Rural_Urban_Person",
                ascending=False
            )

            if not comparison.empty:

                fig = px.bar(
                    comparison,
                    x="State",
                    y="Rural_Urban_Person",
                    color="Rural_Urban_Person",
                    color_continuous_scale="Viridis",
                    title=f"State-wise Unemployment: {chosen_period}",
                    labels={
                        "State": "State / UT",
                        "Rural_Urban_Person": "Unemployment Rate (%)"
                    },
                    template="plotly_dark"
                )

                fig.update_layout(
                    xaxis_tickangle=-45,
                    coloraxis_showscale=False
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.caption(
                    "States and union territories are compared using "
                    "their reported Rural + Urban Person unemployment rates."
                )

                # Rural and Urban comparison

                st.subheader("Rural vs Urban Unemployment")

                with st.expander("What does this graph mean?"):
                    st.write(
                        EXPLANATIONS["rural_urban"]["description"]
                    )

                rural_urban = state_data[
                    state_data["Survey_Period"] == chosen_period
                ]

                comparison_area = rural_urban.melt(
                    id_vars=["State"],
                    value_vars=[
                        "Rural_Urban_Person",
                        "Rural_Person",
                        "Urban_Person"
                    ],
                    var_name="Area",
                    value_name="Unemployment Rate"
                ).dropna()

                comparison_area["Area"] = comparison_area["Area"].map({
                    "Rural_Urban_Person": "Rural + Urban",
                    "Rural_Person": "Rural",
                    "Urban_Person": "Urban"
                })

                fig = px.bar(
                    comparison_area,
                    x="Area",
                    y="Unemployment Rate",
                    color="Area",
                    barmode="group",
                    title=f"Rural and Urban Comparison: {chosen_period}",
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.caption(
                    "Each bar represents an unweighted average of "
                    "available state and union territory estimates."
                )

                # Gender comparison

                st.subheader("Male vs Female Unemployment")

                with st.expander("What does this graph mean?"):
                    st.write(
                        EXPLANATIONS["gender"]["description"]
                    )

                gender_data = state_data[
                    state_data["Survey_Period"] == chosen_period
                ]

                gender_comparison = gender_data.melt(
                    id_vars=["State"],
                    value_vars=[
                        "Rural_Urban_Male",
                        "Rural_Urban_Female"
                    ],
                    var_name="Gender",
                    value_name="Unemployment Rate"
                ).dropna()

                gender_comparison["Gender"] = gender_comparison[
                    "Gender"
                ].map({
                    "Rural_Urban_Male": "Male",
                    "Rural_Urban_Female": "Female"
                })

                fig = px.bar(
                    gender_comparison,
                    x="State",
                    y="Unemployment Rate",
                    color="Gender",
                    barmode="group",
                    title=f"Gender-wise Unemployment: {chosen_period}",
                    template="plotly_dark"
                )

                fig.update_layout(
                    xaxis_tickangle=-45
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.caption(
                    "Gender comparisons use the reported Rural + Urban "
                    "estimates for each state and union territory."
                )

            else:

                st.warning(
                    "No state-level unemployment values are available "
                    "for this survey period."
                )


# ==================================================
# MONTHLY ANALYSIS
# ==================================================

elif page == "Monthly Analysis":

    st.header("Monthly Unemployment Analysis")

    st.write(
        "Explore recent monthly unemployment patterns "
        "across rural and urban sectors using official PLFS data."
    )

    monthly_view = monthly_df.dropna(
        subset=["Month", "Person"]
    ).copy()

    if monthly_view.empty:

        st.warning("No valid monthly observations are available.")

    else:

        min_date = monthly_view["Month"].min().date()
        max_date = monthly_view["Month"].max().date()

        date_range = st.sidebar.date_input(
            "Select date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if len(date_range) == 2:

            start_date, end_date = date_range

            if start_date > end_date:

                st.warning(
                    "The start date must be earlier than the end date."
                )

            else:

                filtered = monthly_view[
                    (monthly_view["Month"].dt.date >= start_date)
                    &
                    (monthly_view["Month"].dt.date <= end_date)
                ].copy()

                if not filtered.empty:

                    # ----------------------------------
                    # SUMMARY METRICS
                    # ----------------------------------

                    col1, col2, col3 = st.columns(3)

                    average_rate = filtered["Person"].mean()

                    col1.metric(
                        "Average Unemployment",
                        f"{average_rate:.2f}%"
                    )

                    col2.metric(
                        "Months Available",
                        filtered["Month"].nunique()
                    )

                    col3.metric(
                        "Sectors Available",
                        filtered["Sector"].nunique()
                    )

                    st.caption(
                        "The displayed average is an unweighted mean "
                        "of available monthly sector and age-group records."
                    )

                    # ----------------------------------
                    # MONTHLY SECTOR TREND
                    # ----------------------------------

                    st.subheader("Monthly Unemployment Trend")

                    sector_monthly = (
                        filtered.groupby(
                            ["Month", "Sector"],
                            as_index=False
                        )["Person"]
                        .mean()
                        .sort_values("Month")
                    )

                    fig = px.line(
                        sector_monthly,
                        x="Month",
                        y="Person",
                        color="Sector",
                        markers=True,
                        title="Monthly Unemployment Rate by Sector",
                        labels={
                            "Person": "Unemployment Rate (%)",
                            "Month": "Month"
                        },
                        template="plotly_dark"
                    )

                    fig.update_layout(
                        hovermode="x unified",
                        height=450
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.caption(
                        "Monthly sector values are averaged across "
                        "available age groups. These are descriptive, "
                        "unweighted averages and should not be treated "
                        "as official population-weighted estimates."
                    )

                    # ----------------------------------
                    # DATA TABLE
                    # ----------------------------------

                    st.subheader("Explore Monthly Data")

                    display_monthly = filtered.copy()

                    display_monthly["Month"] = (
                        display_monthly["Month"].dt.strftime("%B %Y")
                    )

                    st.dataframe(
                        display_monthly.reset_index(drop=True),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        "No records found for this date range."
                    )

        else:

            st.info(
                "Select both a start date and an end date."
            )


# ==================================================
# STATE-WISE ANALYSIS
# ==================================================

elif page == "State-wise Analysis":

    st.header("State-wise Unemployment Analysis")

    st.write(
        "Explore the geographical distribution of unemployment "
        "across Indian states and union territories."
    )

    render_state_heatmap(annual_df)


# ==================================================
# AUTOMATIC INSIGHTS
# ==================================================

elif page == "Automatic Insights":

    render_automatic_insights(annual_df)

# ==================================================
# INTERACTIVE EXPLORATION
# ==================================================

elif page == "Interactive Exploration":
    render_interactive_exploration(annual_df)

# ==================================================
# MODEL EVALUATION
# ==================================================

elif page == "Model Evaluation":
    render_model_evaluation()

# ==================================================
# CORRELATION ANALYSIS
# ==================================================

elif page == "Correlation Analysis":
    render_correlation_analysis()

# ==================================================
# ADVANCED TREND ANALYSIS
# ==================================================

elif page == "Advanced Trend Analysis":
    render_advanced_trends()

# ==================================================
# COVID-19 ANALYSIS
# ==================================================

elif page == "COVID-19 Analysis":

    render_covid_analysis()


# ==================================================
# DEMOGRAPHIC ANALYSIS
# ==================================================

elif page == "Demographic Analysis":

    render_demographic_analysis()


# ==================================================
# DATA EXPORT
# ==================================================

elif page == "Data Export":

    render_data_export()


# ==================================================
# METHODOLOGY
# ==================================================

elif page == "Methodology":

    render_methodology()


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<div class="custom-footer">
    India Unemployment Analytics |
    Data sources: MoSPI PLFS and Kaggle
    <br>
    Annual and monthly datasets are analysed separately.
</div>
""", unsafe_allow_html=True)
