
import streamlit as st


def render_methodology():

    st.markdown("---")
    st.title("Methodology and Data Sources")

    st.write(
        "This section explains the data sources, cleaning procedures, "
        "analytical methods, machine-learning approach and limitations "
        "of the Unemployment Rate Analysis in India project."
    )

    # ========================================================
    # 1. DATA SOURCES
    # ========================================================

    st.markdown("## 1. Data Sources")

    with st.expander(
        "Kaggle - Unemployment in India",
        expanded=True
    ):

        st.write(
            "**Source:** Kaggle"
        )

        st.write(
            "**Dataset:** Unemployment in India"
        )

        st.write(
            "**Coverage:** May 2019 to June 2020."
        )

        st.write(
            "**Purpose:** Historical unemployment analysis, "
            "COVID-19 comparison, correlation analysis and "
            "machine-learning evaluation."
        )

        st.write(
            "**Processed dataset:** 740 records after cleaning."
        )

        st.markdown(
            "[View Kaggle Dataset]"
            "(https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india)"
        )

    with st.expander("Official PLFS - MoSPI"):

        st.write(
            "**Source:** Ministry of Statistics and Programme "
            "Implementation (MoSPI), Government of India."
        )

        st.write(
            "**Dataset:** Periodic Labour Force Survey (PLFS)."
        )

        st.write(
            "**Annual coverage:** 2018–19 to 2024–25."
        )

        st.write(
            "**Monthly coverage:** April 2025 to October 2026."
        )

        st.write(
            "**Annual data:** State and UT unemployment "
            "observations, including rural, urban and combined "
            "gender-wise estimates."
        )

        st.write(
            "**Monthly data:** Unemployment observations "
            "categorised by sector, age group and gender."
        )

        st.write(
            "**Purpose:** Analyse recent unemployment patterns "
            "and compare states, sectors, genders and age groups."
        )

    # ========================================================
    # 2. DATA CLEANING
    # ========================================================

    st.markdown("## 2. Data Cleaning and Processing")

    steps = [
        (
            "Data Import",
            "Imported the original CSV and Excel datasets "
            "using Pandas."
        ),
        (
            "Data Standardisation",
            "Standardised column names, state names, "
            "survey-period labels and date formats."
        ),
        (
            "Data Type Conversion",
            "Converted unemployment rates, employment counts "
            "and labour-force participation values into "
            "appropriate numeric formats."
        ),
        (
            "Missing Value Handling",
            "Identified missing and invalid observations. "
            "Missing values were retained where appropriate "
            "instead of automatically replacing them with zero."
        ),
        (
            "Duplicate Validation",
            "Checked duplicate observations and state-wise "
            "survey-period consistency."
        ),
        (
            "Dataset Preparation",
            "Created separate cleaned datasets for annual PLFS, "
            "monthly PLFS and historical Kaggle analysis."
        ),
    ]

    for title, description in steps:

        with st.expander(title):

            st.write(description)

    # ========================================================
    # 3. ANALYTICAL METHODS
    # ========================================================

    st.markdown("## 3. Analytical Methods")

    methods = {
        "Descriptive Statistical Analysis": (
            "Used averages, minimum values, maximum values "
            "and summary statistics to understand unemployment "
            "patterns across different groups."
        ),

        "Annual Time-Series Analysis": (
            "Examined unemployment trends across annual PLFS "
            "survey periods and calculated changes in "
            "percentage points between consecutive periods."
        ),

        "Monthly Trend Analysis": (
            "Examined monthly unemployment patterns by sector, "
            "age group and gender using the available monthly "
            "PLFS observations."
        ),

        "Geographical Analysis": (
            "Used an interactive India state map to visualise "
            "state-wise unemployment rates."
        ),

        "Rural and Urban Comparison": (
            "Compared rural and urban unemployment observations "
            "to identify differences across sectors."
        ),

        "Gender and Age-Group Analysis": (
            "Compared male, female and person-level unemployment "
            "observations across available age groups."
        ),

        "COVID-19 Analysis": (
            "Compared historical unemployment observations "
            "before and during the selected COVID-19 period "
            "using the Kaggle dataset."
        ),

        "Correlation Analysis": (
            "Used Pearson correlation to examine linear "
            "relationships between unemployment rate, "
            "estimated employment and labour-force "
            "participation rate."
        ),

        "Machine-Learning Analysis": (
            "Prepared historical data for regression-based "
            "unemployment estimation and compared model "
            "performance using MAE, RMSE and R-squared."
        ),
    }

    for method, description in methods.items():

        with st.expander(method):

            st.write(description)

    # ========================================================
    # 4. MACHINE-LEARNING EVALUATION
    # ========================================================

    st.markdown("## 4. Machine-Learning Evaluation")

    st.write(
        "Regression models are evaluated using prediction "
        "errors and goodness-of-fit metrics."
    )

    metrics = {
        "Mean Absolute Error (MAE)": (
            "Measures the average absolute difference between "
            "actual and predicted unemployment rates. "
            "Lower values indicate smaller prediction errors."
        ),

        "Root Mean Squared Error (RMSE)": (
            "Measures prediction error while giving greater "
            "weight to larger errors. Lower values indicate "
            "better performance."
        ),

        "R-squared (R²)": (
            "Measures how much variation in the target variable "
            "is explained by the regression model. Its "
            "interpretation depends on the evaluation data."
        ),
    }

    for metric, description in metrics.items():

        with st.expander(metric):

            st.write(description)

    st.info(
        """
        **Machine-learning interpretation**

        The model evaluation is based on the available historical
        Kaggle dataset. It should be interpreted as a regression
        estimation exercise, not as a reliable forecast of future
        unemployment.

        The dataset covers a relatively short period and includes
        the COVID-19 disruption. Predictors available at the time
        of estimation may also limit the model's usefulness for
        genuine future forecasting.
        """
    )

    # ========================================================
    # 5. IMPORTANT DEFINITIONS
    # ========================================================

    st.markdown("## 5. Important Definitions")

    st.markdown(
        """
        - **Unemployment Rate:** Percentage of the labour force
          that is unemployed, according to the relevant survey
          definition.

        - **Estimated Employed:** Estimated number of employed
          persons in the relevant dataset.

        - **Labour-Force Participation Rate:** Percentage of
          the relevant population that participates in the
          labour force.

        - **Percentage Point (pp):** Arithmetic difference
          between two percentage values.

        - **Year-on-Year Change:** Difference between
          unemployment rates across consecutive annual
          survey periods.

        - **CWS:** Current Weekly Status, a PLFS measure
          based on an individual's activity status during
          the reference week.

        - **Pearson Correlation:** A statistical measure
          describing the direction and strength of a
          linear relationship between two variables.

        - **MAE:** Mean Absolute Error.

        - **RMSE:** Root Mean Squared Error.

        - **R²:** Coefficient of Determination.
        """
    )

    # ========================================================
    # 6. DATA INTERPRETATION
    # ========================================================

    st.markdown("## 6. Data Interpretation and Assumptions")

    interpretation_points = [
        (
            "Separate Data Sources",
            "Kaggle and official PLFS datasets have different "
            "sources, survey methodologies and reference periods. "
            "Their unemployment rates are analysed separately."
        ),

        (
            "Unweighted State Average",
            "An average calculated across states and UTs gives "
            "each included region equal weight. It is not "
            "equivalent to the official national unemployment rate."
        ),

        (
            "Monthly Age-Group Average",
            "Where monthly person-level rates are averaged "
            "across age groups, the result is an unweighted "
            "average of the available age-group rates, not "
            "necessarily the official national unemployment rate."
        ),

        (
            "Missing Observations",
            "Missing observations are not automatically treated "
            "as zero. Calculations depend on the availability "
            "of valid records."
        ),

        (
            "Correlation",
            "A correlation indicates statistical association "
            "and does not establish causation."
        ),

        (
            "Regression Results",
            "Model performance on historical observations does "
            "not guarantee accurate predictions for future periods."
        ),
    ]

    for title, description in interpretation_points:

        with st.expander(title):

            st.write(description)

    # ========================================================
    # 7. PROJECT LIMITATIONS
    # ========================================================

    st.markdown("## 7. Project Limitations")

    limitations = [
        "The Kaggle dataset covers a limited historical period "
        "from May 2019 to June 2020.",

        "Kaggle and official PLFS observations cannot be "
        "combined into a single continuous time series.",

        "Some annual state-wise observations contain missing "
        "values, which may affect comparisons.",

        "Unweighted averages across states or age groups "
        "may not represent population-weighted national estimates.",

        "Regional correlations are based on a limited number "
        "of historical observations and may be unstable.",

        "The historical Kaggle dataset includes the COVID-19 "
        "disruption, which may influence observed patterns.",

        "Regression model performance is constrained by "
        "the available historical data and selected predictors.",

        "Descriptive and statistical comparisons do not "
        "independently establish the causes of unemployment changes.",
    ]

    for limitation in limitations:

        st.markdown(f"- {limitation}")

    st.info(
        "All findings should be interpreted in the context "
        "of the respective dataset's survey methodology, "
        "reference period, data availability and analytical "
        "assumptions."
    )

    # ========================================================
    # 8. TECHNOLOGIES USED
    # ========================================================

    st.markdown("## 8. Technologies Used")

    technologies = [
        "Python",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Streamlit",
        "Plotly",
        "Shapely",
    ]

    st.write(" | ".join(technologies))

    st.markdown("---")
