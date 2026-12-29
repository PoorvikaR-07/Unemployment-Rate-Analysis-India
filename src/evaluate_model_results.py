
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

# Load saved predictions and model comparison
df = pd.read_csv(DATA_DIR / "model_predictions.csv")
results = pd.read_csv(DATA_DIR / "model_comparison.csv")

actual = "Estimated Unemployment Rate (%)"
predicted = "Predicted Unemployment Rate (%)"

df["Prediction Error"] = df[predicted] - df[actual]
df["Absolute Error"] = df["Prediction Error"].abs()

print("=" * 60)
print("MODEL EVALUATION")
print("=" * 60)

# Overall performance
print("\n1. OVERALL PREDICTION STATISTICS")

print("Actual mean:", round(df[actual].mean(), 2))
print("Predicted mean:", round(df[predicted].mean(), 2))
print("Actual minimum:", round(df[actual].min(), 2))
print("Actual maximum:", round(df[actual].max(), 2))
print("Predicted minimum:", round(df[predicted].min(), 2))
print("Predicted maximum:", round(df[predicted].max(), 2))

# Monthly performance
print("\n2. MONTH-WISE PERFORMANCE")

monthly = df.groupby("Date").apply(
    lambda group: pd.Series({
        "Actual Average": group[actual].mean(),
        "Predicted Average": group[predicted].mean(),
        "MAE": mean_absolute_error(
            group[actual], group[predicted]
        )
    }),
    include_groups=False
).reset_index()

print(monthly.round(2).to_string(index=False))

# Area-wise performance
print("\n3. AREA-WISE PERFORMANCE")

area = df.groupby("Area").apply(
    lambda group: pd.Series({
        "Actual Average": group[actual].mean(),
        "Predicted Average": group[predicted].mean(),
        "MAE": mean_absolute_error(
            group[actual], group[predicted]
        )
    }),
    include_groups=False
)

print(area.round(2))

# Region-wise largest errors
print("\n4. REGIONS WITH HIGHEST PREDICTION ERRORS")

region_errors = (
    df.groupby("Region")["Absolute Error"]
    .mean()
    .sort_values(ascending=False)
)

print(region_errors.head(10).round(2))

# Compare against a simple mean baseline
baseline = df.copy()

# Training-set average from the saved model evaluation context
# Reconstruct it from the original cleaned dataset and test dates
training_data = pd.read_csv(DATA_DIR / "ml_training_data.csv")
training_data["Date"] = pd.to_datetime(training_data["Date"])
df["Date"] = pd.to_datetime(df["Date"])

train_data = training_data[
    ~training_data["Date"].isin(df["Date"].unique())
]

baseline_prediction = train_data[actual].mean()

baseline_mae = mean_absolute_error(
    df[actual],
    np.full(len(df), baseline_prediction)
)

model_mae = mean_absolute_error(
    df[actual],
    df[predicted]
)

print("\n5. BASELINE COMPARISON")

print("Training average:", round(baseline_prediction, 2))
print("Baseline MAE:", round(baseline_mae, 2))
print("Random Forest MAE:", round(model_mae, 2))

if model_mae < baseline_mae:
    print("Model performs better than the mean baseline.")
else:
    print("Model performs worse than the mean baseline.")

print("\nEvaluation completed.")
