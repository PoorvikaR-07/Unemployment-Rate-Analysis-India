
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILE = BASE_DIR / "data" / "processed" / "statewise_unemployment_annual.csv"

df = pd.read_csv(FILE)

print("RECORDS PER SURVEY PERIOD")
print(df.groupby("Survey_Period").size())

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nDUPLICATE RECORDS")
print(df.duplicated(["Survey_Period", "State"]).sum())

print("\nAVAILABLE STATES")
print(sorted(df["State"].unique()))

print("\nALL INDIA RECORDS")
print(df[df["State"].str.lower() == "all india"][
    ["Survey_Period", "Rural_Urban_Person"]
])
