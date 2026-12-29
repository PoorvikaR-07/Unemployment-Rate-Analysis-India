
import pandas as pd
from pathlib import Path

# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "plfs_monthly_2025_2026.xlsx"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "plfs_monthly_2025_2026_cleaned.csv"


# 2. Load Excel file
# The second row contains the actual column names.

df = pd.read_excel(INPUT_FILE, header=1)

print("Original Dataset:")
print(df.head())


# 3. Remove completely empty rows and columns

df = df.dropna(how="all")
df = df.dropna(axis=1, how="all")


# 4. Clean column names

df.columns = df.columns.str.strip()


# 5. Clean text columns

for col in ["Sector", "Age Group"]:
    df[col] = df[col].astype(str).str.strip()


# 6. Convert Month into datetime

df["Month"] = pd.to_datetime(
    df["Month"],
    errors="coerce"
)


# 7. Convert unemployment values into numeric format

numeric_columns = ["Male", "Female", "Person"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")


# 8. Remove invalid records

df = df.dropna(
    subset=["Month", "Sector", "Age Group", "Person"]
)


# 9. Remove duplicate records

df = df.drop_duplicates()


# 10. Sort dataset by month and sector

df = df.sort_values(
    by=["Month", "Sector", "Age Group"]
).reset_index(drop=True)


# 11. Save cleaned dataset

df.to_csv(OUTPUT_FILE, index=False)


# 12. Display cleaning results

print("\nCLEANING COMPLETED")

print("\nDataset Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nDate Range:")
print(df["Month"].min(), "to", df["Month"].max())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nCleaned Dataset:")
print(df.head(10))

print("\nSaved to:", OUTPUT_FILE)
