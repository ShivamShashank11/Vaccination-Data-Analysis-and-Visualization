import pandas as pd
import os

# Input (raw) and output (cleaned) folder paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw")
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned")

# Ensure cleaned folder exists
os.makedirs(CLEANED_PATH, exist_ok=True)

files = {
    "coverage-data.xlsx": "coverage_data_cleaned.csv",
    "incidence-rate-data.xlsx": "incidence_rate_cleaned.csv",
    "reported-cases-data.xlsx": "reported_cases_cleaned.csv",
    "vaccine-introduction-data.xlsx": "vaccine_introduction_cleaned.csv",
    "vaccine-schedule-data.xlsx": "vaccine_schedule_cleaned.csv"
}

def clean_dataframe(df):
    df.columns = df.columns.str.strip()
    df = df.replace(["", "NA", "N/A", "na", "n/a"], pd.NA)
    df = df.drop_duplicates()
    df.columns = df.columns.str.lower()
    return df

def process_files():
    for raw_file, cleaned_file in files.items():
        file_path = os.path.join(RAW_PATH, raw_file)

        print(f"🔄 Processing {raw_file} ...")

        # Read Excel file
        df = pd.read_excel(file_path)

        # Clean DataFrame
        df = clean_dataframe(df)

        if "year" in df.columns:
            df["year"] = pd.to_numeric(df["year"], errors="coerce")

        output_path = os.path.join(CLEANED_PATH, cleaned_file)
        df.to_csv(output_path, index=False)

        print(f"✅ Saved cleaned file to {output_path}")

if __name__ == "__main__":
    process_files()
    print("\n🎉 All files cleaned and saved in data/cleaned/")
