
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

files = [
    "Unemployment in India.csv",
    "Unemployment_Rate_upto_11_2020.csv"
]

for filename in files:

    file_path = RAW_DIR / filename

    print("\n" + "=" * 65)
    print("DATASET:", filename)
    print("=" * 65)

    if not file_path.exists():
        print("File not found:", file_path)
        continue

    df = pd.read_csv(file_path)

    # Clean column names for inspection
    df.columns = df.columns.str.strip()

    print("\nShape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head())

    print("\nMissing values:")
    print(df.isnull().sum())

    # Inspect possible date columns
    date_columns = [
        col for col in df.columns
        if "date" in col.lower()
    ]

    for col in date_columns:

        dates = pd.to_datetime(
            df[col],
            errors="coerce",
            dayfirst=True
        )

        print(f"\nDate information for {col}:")
        print("Earliest date:", dates.min())
        print("Latest date:", dates.max())
        print("Unique dates:", dates.nunique())

