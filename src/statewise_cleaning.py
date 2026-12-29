
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "statewise_unemployment_annual.csv"


# --------------------------------------------------
# 2. COLUMN STRUCTURE
# --------------------------------------------------

columns = [
    "Rural_Male",
    "Rural_Female",
    "Rural_Person",
    "Urban_Male",
    "Urban_Female",
    "Urban_Person",
    "Rural_Urban_Male",
    "Rural_Urban_Female",
    "Rural_Urban_Person"
]


# --------------------------------------------------
# 3. STATE NAME STANDARDIZATION
# --------------------------------------------------

state_mapping = {
    "Tamilnadu": "Tamil Nadu",
    "Puduchery": "Puducherry",
    "Andaman & N. Island": "Andaman and Nicobar Islands",
    "Dadra & Nagar Haveli": "Dadra and Nagar Haveli",
    "Daman & Diu": "Daman and Diu",
    "all India": "All India"
}


def clean_state_name(state):

    state = str(state).strip()

    return state_mapping.get(state, state)


# --------------------------------------------------
# 4. EXTRACT SURVEY YEAR FROM FILENAME
# --------------------------------------------------

def extract_year(filename):

    import re

    match = re.search(r"(20\d{2})[_-](\d{2,4})", filename)

    if not match:
        raise ValueError(
            f"Cannot identify survey year from {filename}"
        )

    start_year = int(match.group(1))
    end_year = match.group(2)

    if len(end_year) == 2:
        end_year = "20" + end_year

    return f"{start_year}-{end_year}", start_year


# --------------------------------------------------
# 5. PROCESS ONE EXCEL FILE
# --------------------------------------------------

def process_excel(file_path):

    print(f"\nProcessing: {file_path.name}")

    raw_df = pd.read_excel(
        file_path,
        sheet_name="Sheet1",
        header=None
    )

    # Find the row containing State/UT

    header_index = None

    for index, value in raw_df.iloc[:, 0].items():

        if str(value).strip().lower() in [
            "state/ut",
            "state / ut"
        ]:
            header_index = index
            break

    if header_index is None:
        raise ValueError(
            f"State/UT header not found in {file_path.name}"
        )

    survey_period, survey_year = extract_year(
        file_path.name
    )

    records = []

    # Actual data rows occur after the header rows

    for _, row in raw_df.iloc[header_index + 1:].iterrows():

        state = row.iloc[0]

        if pd.isna(state):
            continue

        state = clean_state_name(state)

        values = pd.to_numeric(
            row.iloc[1:10],
            errors="coerce"
        )

        # Ignore heading and numbering rows

        if values.notna().sum() == 0:
            continue

        if len(values) != 9:
            continue

        record = {
            "Survey_Period": survey_period,
            "Survey_Start_Year": survey_year,
            "State": state,
            "Source_File": file_path.name
        }

        for column, value in zip(columns, values):
            record[column] = value

        records.append(record)

    result = pd.DataFrame(records)

    if result.empty:
        raise ValueError(
            f"No state records found in {file_path.name}"
        )

    print("Records extracted:", len(result))

    return result


# --------------------------------------------------
# 6. PROCESS ALL ANNUAL EXCEL FILES
# --------------------------------------------------

def main():

    files = sorted(
        RAW_DIR.glob("plfs_state_*.xlsx")
    )

    if not files:

        print("No annual PLFS Excel files found.")

        return

    all_data = []

    for file in files:

        try:

            data = process_excel(file)

            all_data.append(data)

        except Exception as error:

            print(f"Could not process {file.name}: {error}")

    if not all_data:

        print("No datasets were successfully processed.")

        return

    # Combine all years

    final_df = pd.concat(
        all_data,
        ignore_index=True
    )

    # Remove duplicate records

    final_df = final_df.drop_duplicates(
        subset=["Survey_Period", "State"]
    )

    # Sort records

    final_df = final_df.sort_values(
        by=["Survey_Start_Year", "State"]
    ).reset_index(drop=True)

    # Save combined dataset

    final_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # --------------------------------------------------
    # 7. DISPLAY RESULTS
    # --------------------------------------------------

    print("\n================================")
    print("STATE-WISE DATA CLEANING COMPLETE")
    print("================================")

    print("\nDataset Shape:")
    print(final_df.shape)

    print("\nAvailable Survey Periods:")
    print(final_df["Survey_Period"].unique())

    print("\nAvailable States:")
    print(final_df["State"].nunique())

    print("\nMissing Values:")
    print(final_df.isnull().sum())

    print("\nFirst 10 Records:")
    print(final_df.head(10))

    print("\nSaved Dataset:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
