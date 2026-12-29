
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "ml_training_data.csv"


# ============================================================
# 2. LOAD DATA
# ============================================================

df = pd.read_csv(INPUT_FILE)

df["Date"] = pd.to_datetime(df["Date"])

df = df.sort_values("Date").reset_index(drop=True)

print("=" * 60)
print("UNEMPLOYMENT RATE ESTIMATION MODEL")
print("=" * 60)

print("\nDataset shape:", df.shape)


# ============================================================
# 3. SELECT FEATURES AND TARGET
# ============================================================

features = [
    "Region",
    "Area",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)",
    "Year",
    "Month"
]

target = "Estimated Unemployment Rate (%)"

X = df[features]
y = df[target]


# ============================================================
# 4. CHRONOLOGICAL TRAIN-TEST SPLIT
# ============================================================

unique_dates = sorted(df["Date"].unique())

# Reserve the final 3 months for testing
test_dates = unique_dates[-3:]

train_mask = ~df["Date"].isin(test_dates)
test_mask = df["Date"].isin(test_dates)

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining period:")
print(df.loc[train_mask, "Date"].min(), "to",
      df.loc[train_mask, "Date"].max())

print("\nTesting period:")
print(df.loc[test_mask, "Date"].min(), "to",
      df.loc[test_mask, "Date"].max())


# ============================================================
# 5. PREPROCESSING
# ============================================================

categorical_features = ["Region", "Area"]

numerical_features = [
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)",
    "Year",
    "Month"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler())
            ]),
            numerical_features
        )
    ]
)


# ============================================================
# 6. DEFINE MODELS
# ============================================================

models = {
    "Linear Regression": LinearRegression(),

    "Ridge Regression": Ridge(alpha=1.0),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        random_state=42
    )
}


# ============================================================
# 7. TRAIN AND EVALUATE MODELS
# ============================================================

results = []
predictions = {}

for model_name, model in models.items():

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    results.append({
        "Model": model_name,
        "MAE": mae,
        "RMSE": rmse,
        "R2 Score": r2
    })

    predictions[model_name] = y_pred

    print("\n" + "-" * 50)
    print("MODEL:", model_name)
    print("-" * 50)

    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2 Score:", round(r2, 3))


# ============================================================
# 8. COMPARE MODEL PERFORMANCE
# ============================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values("MAE")

print("\n" + "=" * 60)
print("MODEL COMPARISON")
print("=" * 60)

print(results_df.to_string(index=False))


# ============================================================
# 9. SAVE MODEL COMPARISON
# ============================================================

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

results_df.to_csv(
    OUTPUT_DIR / "model_comparison.csv",
    index=False
)


# ============================================================
# 10. SAVE ACTUAL VS PREDICTED VALUES
# ============================================================

comparison_df = df.loc[
    test_mask,
    ["Date", "Region", "Area", target]
].copy()

comparison_df["Predicted Unemployment Rate (%)"] = predictions[
    results_df.iloc[0]["Model"]
]

comparison_df.to_csv(
    OUTPUT_DIR / "model_predictions.csv",
    index=False
)


# ============================================================
# 11. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("MODEL TRAINING COMPLETED")
print("=" * 60)

print("\nBest model based on lowest MAE:")
print(results_df.iloc[0]["Model"])

print("\nSaved files:")
print("1. model_comparison.csv")
print("2. model_predictions.csv")

print("\nNote:")
print(
    "This is a regression-based estimation experiment, "
    "not a reliable long-term unemployment forecast."
)
