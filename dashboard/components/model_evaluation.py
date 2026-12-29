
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

PREDICTIONS_FILE = DATA_DIR / "model_predictions.csv"
COMPARISON_FILE = DATA_DIR / "model_comparison.csv"


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_model_data():

    if not PREDICTIONS_FILE.exists():
        raise FileNotFoundError(
            f"Predictions file not found: {PREDICTIONS_FILE}"
        )

    if not COMPARISON_FILE.exists():
        raise FileNotFoundError(
            f"Comparison file not found: {COMPARISON_FILE}"
        )

    predictions = pd.read_csv(PREDICTIONS_FILE)
    comparison = pd.read_csv(COMPARISON_FILE)

    return predictions, comparison


# ============================================================
# MAIN FUNCTION
# ============================================================

def render_model_evaluation():

    st.title("Machine Learning Model Evaluation")

    st.write(
        "Evaluate the performance of machine learning models "
        "used to estimate unemployment rates in India."
    )

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    try:

        predictions_df, comparison_df = load_model_data()

    except Exception as error:

        st.error(f"Could not load model evaluation data: {error}")
        return

    actual_col = "Estimated Unemployment Rate (%)"
    predicted_col = "Predicted Unemployment Rate (%)"

    prediction_required = [
        "Date",
        "Region",
        "Area",
        actual_col,
        predicted_col
    ]

    comparison_required = [
        "Model",
        "MAE",
        "RMSE",
        "R2 Score"
    ]

    missing_predictions = [
        col for col in prediction_required
        if col not in predictions_df.columns
    ]

    missing_comparison = [
        col for col in comparison_required
        if col not in comparison_df.columns
    ]

    if missing_predictions:

        st.error(
            f"Prediction file is missing columns: {missing_predictions}"
        )
        return

    if missing_comparison:

        st.error(
            f"Comparison file is missing columns: {missing_comparison}"
        )
        return

    # --------------------------------------------------------
    # DATA CLEANING
    # --------------------------------------------------------

    predictions_df = predictions_df.copy()
    comparison_df = comparison_df.copy()

    predictions_df["Date"] = pd.to_datetime(
        predictions_df["Date"],
        errors="coerce"
    )

    for col in [actual_col, predicted_col]:
        predictions_df[col] = pd.to_numeric(
            predictions_df[col],
            errors="coerce"
        )

    for col in ["MAE", "RMSE", "R2 Score"]:
        comparison_df[col] = pd.to_numeric(
            comparison_df[col],
            errors="coerce"
        )

    predictions_df = predictions_df.dropna(
        subset=[
            "Date",
            "Region",
            "Area",
            actual_col,
            predicted_col
        ]
    ).copy()

    comparison_df = comparison_df.dropna(
        subset=["Model", "MAE", "RMSE", "R2 Score"]
    ).copy()

    if predictions_df.empty:

        st.warning("No valid prediction records are available.")
        return

    if comparison_df.empty:

        st.warning("No valid model comparison results are available.")
        return

    # --------------------------------------------------------
    # CALCULATE ERRORS
    # --------------------------------------------------------

    predictions_df["Prediction Error"] = (
        predictions_df[predicted_col] -
        predictions_df[actual_col]
    )

    predictions_df["Absolute Error"] = (
        predictions_df["Prediction Error"].abs()
    )

    predictions_df["Month"] = (
        predictions_df["Date"].dt.to_period("M")
    )

    # ========================================================
    # 1. MODEL PERFORMANCE COMPARISON
    # ========================================================

    st.subheader("1. Model Performance Comparison")

    best_model = comparison_df.loc[
        comparison_df["MAE"].idxmin()
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Best Performing Model",
        str(best_model["Model"])
    )

    col2.metric(
        "Lowest MAE",
        f"{best_model['MAE']:.3f}"
    )

    col3.metric(
        "R² Score",
        f"{best_model['R2 Score']:.3f}"
    )

    st.caption(
        "The best-performing model is selected using the lowest "
        "Mean Absolute Error (MAE)."
    )

    # --------------------------------------------------------
    # MODEL COMPARISON CHART
    # --------------------------------------------------------

    st.markdown("### Model Error Comparison")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=comparison_df["Model"],
            y=comparison_df["MAE"],
            name="MAE"
        )
    )

    fig.add_trace(
        go.Bar(
            x=comparison_df["Model"],
            y=comparison_df["RMSE"],
            name="RMSE"
        )
    )

    fig.update_layout(
        barmode="group",
        template="plotly_dark",
        height=420,
        yaxis_title="Error (percentage points)",
        xaxis_title="Machine Learning Model",
        legend_title="Evaluation Metric"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("### Complete Model Performance Table")

    st.dataframe(
        comparison_df.round(3),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        """
        **Understanding the metrics**

        - MAE: Average absolute difference between actual and predicted rates.
        - RMSE: Gives greater weight to larger prediction errors.
        - R²: Measures how much variation in the target is explained
          by the model relative to a baseline.

        Lower MAE and RMSE generally indicate better predictions.
        Higher R² generally indicates better explanatory performance.
        A negative R² indicates performance worse than the
        mean-prediction baseline on the evaluated data.
        """
    )

    # ========================================================
    # 2. ACTUAL VS PREDICTED
    # ========================================================

    st.subheader("2. Actual vs Predicted Unemployment")

    fig = px.scatter(
        predictions_df,
        x=actual_col,
        y=predicted_col,
        color="Area",
        hover_data=["Region", "Date"],
        title="Actual vs Predicted Unemployment Rates",
        template="plotly_dark"
    )

    min_value = min(
        predictions_df[actual_col].min(),
        predictions_df[predicted_col].min()
    )

    max_value = max(
        predictions_df[actual_col].max(),
        predictions_df[predicted_col].max()
    )

    fig.add_trace(
        go.Scatter(
            x=[min_value, max_value],
            y=[min_value, max_value],
            mode="lines",
            name="Ideal Prediction",
            line=dict(
                dash="dash",
                width=2
            )
        )
    )

    fig.update_layout(
        height=450,
        xaxis_title="Actual Unemployment Rate (%)",
        yaxis_title="Predicted Unemployment Rate (%)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Points closer to the diagonal reference line represent "
        "predictions closer to the actual unemployment rates. "
        "Points above the line indicate overestimation; "
        "points below indicate underestimation."
    )

    # ========================================================
    # 3. MONTH-WISE PREDICTION ERRORS
    # ========================================================

    st.subheader("3. Month-wise Prediction Errors")

    monthly_df = (
        predictions_df.groupby("Month")
        .agg(
            Actual_Average=(actual_col, "mean"),
            Predicted_Average=(predicted_col, "mean"),
            MAE=("Absolute Error", "mean"),
            Average_Error=("Prediction Error", "mean")
        )
        .reset_index()
        .sort_values("Month")
    )

    monthly_df["Month"] = (
        monthly_df["Month"].astype(str)
    )

    fig = px.bar(
        monthly_df,
        x="Month",
        y="MAE",
        color="MAE",
        color_continuous_scale="Viridis",
        title="Monthly Mean Absolute Error",
        template="plotly_dark"
    )

    fig.update_layout(
        height=380,
        xaxis_title="Month",
        yaxis_title="Mean Absolute Error"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        monthly_df.round(3),
        use_container_width=True,
        hide_index=True
    )

    # ========================================================
    # 4. RURAL VS URBAN PERFORMANCE
    # ========================================================

    st.subheader("4. Rural vs Urban Model Performance")

    area_df = (
        predictions_df.groupby("Area")
        .agg(
            Actual_Average=(actual_col, "mean"),
            Predicted_Average=(predicted_col, "mean"),
            MAE=("Absolute Error", "mean"),
            Average_Error=("Prediction Error", "mean")
        )
        .reset_index()
    )

    if not area_df.empty:

        fig = px.bar(
            area_df,
            x="Area",
            y="MAE",
            color="Area",
            text_auto=".2f",
            title="Prediction Error by Area",
            template="plotly_dark"
        )

        fig.update_layout(
            height=380,
            yaxis_title="Mean Absolute Error"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            area_df.round(3),
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # 5. REGION-WISE ERRORS
    # ========================================================

    st.subheader("5. Region-wise Prediction Errors")

    region_df = (
        predictions_df.groupby("Region")
        .agg(
            MAE=("Absolute Error", "mean"),
            Average_Error=("Prediction Error", "mean")
        )
        .reset_index()
        .sort_values(
            "MAE",
            ascending=False
        )
    )

    if not region_df.empty:

        fig = px.bar(
            region_df.head(10),
            x="MAE",
            y="Region",
            orientation="h",
            title="Top 10 Regions with Highest Prediction Errors",
            template="plotly_dark"
        )

        fig.update_layout(
            height=480,
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Mean Absolute Error"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            region_df.round(3),
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # 6. DETAILED PREDICTION RESULTS
    # ========================================================

    st.subheader("6. Detailed Prediction Results")

    display_columns = [
        "Date",
        "Region",
        "Area",
        actual_col,
        predicted_col,
        "Prediction Error",
        "Absolute Error"
    ]

    st.dataframe(
        predictions_df[display_columns].round(3),
        use_container_width=True,
        hide_index=True
    )

    # ========================================================
    # 7. AUTOMATIC MODEL INTERPRETATION
    # ========================================================

    st.subheader("7. Model Interpretation and Limitations")

    # Overall prediction bias
    average_error = predictions_df["Prediction Error"].mean()

    if average_error > 0:
        bias_description = (
            "The model overestimates unemployment on average."
        )

    elif average_error < 0:
        bias_description = (
            "The model underestimates unemployment on average."
        )

    else:
        bias_description = (
            "The average prediction error is approximately zero."
        )

    # Highest error area
    if not area_df.empty:

        highest_area = area_df.loc[
            area_df["MAE"].idxmax()
        ]

        area_description = (
            f"{highest_area['Area']} observations have the "
            f"highest average prediction error "
            f"(MAE: {highest_area['MAE']:.3f})."
        )

    else:

        area_description = "Area-wise comparisons are unavailable."

    # Highest error region
    if not region_df.empty:

        highest_region = region_df.iloc[0]

        region_description = (
            f"{highest_region['Region']} has the highest "
            f"regional MAE ({highest_region['MAE']:.3f})."
        )

    else:

        region_description = "Region-wise comparisons are unavailable."

    # Highest error month
    if not monthly_df.empty:

        highest_month = monthly_df.loc[
            monthly_df["MAE"].idxmax()
        ]

        month_description = (
            f"The highest monthly MAE occurs in "
            f"{highest_month['Month']} "
            f"({highest_month['MAE']:.3f})."
        )

    else:

        month_description = "Monthly comparisons are unavailable."

    st.info(
        f"""
        **Observations from the evaluation results**

        - Best-performing model: {best_model['Model']}.
        - {bias_description}
        - {area_description}
        - {region_description}
        - {month_description}

        **Limitations**

        - The historical dataset contains only 14 distinct months.
        - The test period overlaps with the COVID-19 disruption.
        - The model estimates unemployment using the available
          input variables and observations.
        - These results should not be interpreted as reliable
          future unemployment forecasts.
        - Regional and area-level errors describe the evaluated
          observations and may not generalise to other periods.
        """
    )
