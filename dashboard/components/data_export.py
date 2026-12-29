
import pandas as pd
import streamlit as st
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

PROCESSED_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"


# ============================================================
# DATASET INFORMATION
# ============================================================

DATASETS = {
    "Annual State-wise PLFS Data": {
        "path": PROCESSED_DIR / "statewise_unemployment_annual.csv",
        "description": (
            "Official annual state and UT unemployment observations "
            "from 2018–19 to 2024–25."
        ),
        "source": "Official PLFS / MoSPI",
        "coverage": "2018–19 to 2024–25",
    },

    "Monthly PLFS Data": {
        "path": PROCESSED_DIR / "plfs_monthly_2025_2026_cleaned.csv",
        "description": (
            "Official monthly unemployment observations by sector, "
            "age group and gender."
        ),
        "source": "Official PLFS / MoSPI",
        "coverage": "April 2025 to October 2026",
    },

    "Cleaned Kaggle Historical Dataset": {
        "path": PROCESSED_DIR / "ml_training_data.csv",
        "description": (
            "Cleaned historical dataset used for COVID-19 analysis, "
            "correlation analysis and machine-learning evaluation."
        ),
        "source": "Kaggle",
        "coverage": "May 2019 to June 2020",
    },

    "Original Kaggle Dataset (Raw)": {
        "path": RAW_DIR / "Unemployment in India.csv",
        "description": (
            "Original downloaded Kaggle dataset before project cleaning."
        ),
        "source": "Kaggle",
        "coverage": "Historical observations, May 2019 to June 2020",
    },
}


# ============================================================
# CACHED DATA LOADING
# ============================================================

@st.cache_data
def load_csv(file_path):

    return pd.read_csv(file_path)


# ============================================================
# MAIN FUNCTION
# ============================================================

def render_data_export():

    st.markdown("---")
    st.title("Data Export Centre")

    st.write(
        "Download the datasets used in this project for "
        "further analysis, research and reproducibility."
    )

    st.markdown("### Available Datasets")

    for name, details in DATASETS.items():

        path = details["path"]

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            if path.exists():

                try:

                    df = load_csv(str(path))

                    with col1:

                        st.subheader(name)

                        st.write(details["description"])

                        st.caption(
                            f"Source: {details['source']}"
                        )

                        st.caption(
                            f"Coverage: {details['coverage']}"
                        )

                        st.caption(
                            f"Records: {len(df):,} | "
                            f"Columns: {len(df.columns)}"
                        )

                        st.caption(
                            f"File: {path.name}"
                        )

                    with col2:

                        csv_data = df.to_csv(
                            index=False
                        ).encode("utf-8")

                        st.download_button(
                            label="Download CSV",
                            data=csv_data,
                            file_name=path.name,
                            mime="text/csv",
                            key=f"download_{path.name}",
                            use_container_width=True
                        )

                except Exception as error:

                    with col1:

                        st.subheader(name)

                        st.error(
                            f"Unable to read this dataset: {error}"
                        )

            else:

                with col1:

                    st.subheader(name)

                    st.warning(
                        f"Dataset not found: {path.name}"
                    )

    # --------------------------------------------------------
    # DATA USAGE INFORMATION
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown("### Understanding the Downloads")

    st.info(
        """
        **Important dataset distinctions**

        - Annual PLFS data is used for state-wise and annual
          unemployment analysis.
        - Monthly PLFS data is used for recent monthly,
          sector-wise, gender-wise and age-group analysis.
        - The cleaned Kaggle dataset is used for historical
          analysis, COVID-19 comparison, correlation analysis
          and machine-learning evaluation.
        - The original Kaggle file is provided for reference
          and comparison with the cleaned version.

        The datasets have different sources, survey methods
        and reference periods. Their values should not be
        combined into one continuous unemployment series.
        """
    )

    st.caption(
        "All downloads are provided in CSV format without "
        "the Pandas index column."
    )

    st.markdown("---")
