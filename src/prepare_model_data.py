
import pandas as pd
from pathlib import Path

# -----------------------------------------
# PROJECT PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "Unemployment in India.csv"

OUTPUT_FILE = BASE_DIR / "data" / "processed" / "ml_training_data.csv"

# -----------------------------------------
# LOAD DATA
# -----------------------------------------

df = pd.read_csv(INPUT_FILE)

print("=" * 60)
print("INITIAL DATASET")
print("=" * 60)

print("Original shape:", df.shape)

# -----------------------------------------
# CLEAN COLUMN NAMES
# -----------------------------------------

df.columns = df.columns.str.strip()

# -----------------------------------------
# REMOVE EMPTY ROWS
# -----------------------------------------

df = df.dropna(how="all")

# -----------------------------------------
# CLEAN DATE COLUMN
# -----------------------------------------

df["Date"] = pd.to_datetime(
    df["Date"].astype(str).str.strip(),
    format="%d-%m-%Y",
    errors="coerce"
)

# -----------------------------------------
# CONVERT NUMERIC COLUMNS
# -----------------------------------------

numeric_columns = [
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# -----------------------------------------
# REMOVE INVALID RECORDS
# -----------------------------------------

required_columns = [
    "Region",
    "Date",
    "Area",
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)"
]

df = df.dropna(subset=required_columns)

# -----------------------------------------
# REMOVE DUPLICATE RECORDS
# -----------------------------------------

print("\nDuplicate records:", df.duplicated().sum())

df = df.drop_duplicates()

# -----------------------------------------
# CREATE DATE FEATURES
# -----------------------------------------

df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month

# -----------------------------------------
# SORT DATA
# -----------------------------------------

df = df.sort_values(
    by=["Date", "Region", "Area"]
).reset_index(drop=True)

# -----------------------------------------
# SAVE CLEANED DATASET
# -----------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False
)

# -----------------------------------------
# DISPLAY RESULTS
# -----------------------------------------

print("\n" + "=" * 60)
print("CLEANED DATASET")
print("=" * 60)

print("Final shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDate range:")
print("From:", df["Date"].min())
print("To:", df["Date"].max())

print("\nUnique months:", df["Date"].nunique())

print("\nRecords by area:")
print(df["Area"].value_counts())

print("\nFirst 5 records:")
print(df.head())

print("\nSaved successfully to:")
print(OUTPUT_FILE)
