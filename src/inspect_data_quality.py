
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILE = BASE_DIR / "data" / "processed" / "statewise_unemployment_annual.csv"

df = pd.read_csv(FILE)

# 1. Find records with missing rural values

print("MISSING RURAL UNEMPLOYMENT RECORDS")

missing = df[
    df[
        ["Rural_Male", "Rural_Female", "Rural_Person"]
    ].isnull().any(axis=1)
]

print(
    missing[
        [
            "Survey_Period",
            "State",
            "Rural_Male",
            "Rural_Female",
            "Rural_Person"
        ]
    ].to_string(index=False)
)


# 2. Check geographical labels by year

print("\nSTATE/UT RECORDS PER YEAR")

for year, group in df.groupby("Survey_Period"):

    print(f"\n{year}: {len(group)} records")

    print(sorted(group["State"].unique()))


# 3. Check national unemployment trend

print("\nALL INDIA UNEMPLOYMENT TREND")

india = df[
    df["State"] == "All India"
].sort_values("Survey_Start_Year")

print(
    india[
        ["Survey_Period", "Rural_Urban_Person"]
    ].to_string(index=False)
)
