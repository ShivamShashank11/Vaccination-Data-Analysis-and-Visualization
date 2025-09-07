# scripts/etl_clean.py
"""
ETL for your project:
- Reads raw files from data/raw/ (xlsx or csv)
- Cleans and normalizes columns
- Writes cleaned CSVs to data/cleaned/
Usage:
  python scripts\etl_clean.py --dump-csvs
"""

import argparse
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "cleaned"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

FILES = {
    "coverage": ["coverage-data.xlsx", "coverage-data.xls", "coverage.csv"],
    "incidence": ["incidence-rate-data.xlsx", "incidence-rate-data.xls", "incidence.csv"],
    "reported_cases": ["reported-cases-data.xlsx", "reported-cases-data.xls", "reported_cases.csv", "reported-cases.csv"],
    "vaccine_introduction": ["vaccine-introduction-data.xlsx", "vaccine-introduction-data.xls", "vaccine_introduction.csv"],
    "vaccine_schedule": ["vaccine-schedule-data.xlsx", "vaccine-schedule-data.xls", "vaccine_schedule.csv"]
}

def find_raw_path(candidates):
    for name in candidates:
        p = RAW_DIR / name
        if p.exists():
            return p
    return None

def read_any(path: Path):
    if not path or not path.exists():
        return pd.DataFrame()
    if path.suffix.lower() in (".xls", ".xlsx"):
        return pd.read_excel(path, sheet_name=0)
    return pd.read_csv(path)

def standardize_cols(df):
    if df is None or df.empty:
        return df
    df = df.copy()
    df.columns = [str(c).strip().replace(" ", "_").lower() for c in df.columns]
    return df

def normalize_year_col(df):
    if df is None or df.empty:
        return df
    for c in ("year", "date", "report_year"):
        if c in df.columns:
            try:
                df[c] = pd.to_datetime(df[c], errors="coerce").dt.year.fillna(df[c])
                df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
            except Exception:
                pass
    return df

def clean_coverage(df):
    if df is None or df.empty:
        return df
    df = standardize_cols(df)
    rename_map = {}
    for col in df.columns:
        if col in ("group", "group_name"):
            rename_map[col] = "group_name"
        if col in ("code", "iso3", "iso_3_code"):
            rename_map[col] = "code"
        if col in ("name", "country_name", "country"):
            rename_map[col] = "name"
    df = df.rename(columns=rename_map)
    for c in ("target_number", "dodge", "doses", "coverage", "cases", "incidence_rate"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df = normalize_year_col(df)
    for c in df.select_dtypes(include="object").columns:
        df[c] = df[c].astype(str).str.strip().replace({"nan": None})
    return df

def clean_incidence(df):
    if df is None or df.empty:
        return df
    df = standardize_cols(df)
    df = normalize_year_col(df)
    for c in ("incidence_rate", "cases", "denominator"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

def write_clean(df, out_name):
    out_path = CLEAN_DIR / out_name
    if df is None:
        df = pd.DataFrame()
    df.to_csv(out_path, index=False)
    print(f"Wrote cleaned CSV: {out_path}")

def etl_dump():
    results = {}
    for logical_name, candidates in FILES.items():
        raw_path = find_raw_path(candidates)
        if raw_path is None:
            print(f"File not found for {logical_name}: looked for {candidates}")
            results[logical_name] = None
            continue
        print(f"Loading {raw_path.name}")
        df = read_any(raw_path)
        if logical_name == "coverage":
            df_clean = clean_coverage(df)
            outname = "coverage_data_cleaned.csv"
        elif logical_name == "incidence":
            df_clean = clean_incidence(df)
            outname = "incidence_rate_cleaned.csv"
        elif logical_name == "reported_cases":
            df_clean = clean_incidence(df)
            outname = "reported_cases_cleaned.csv"
        elif logical_name == "vaccine_introduction":
            df_clean = standardize_cols(df)
            df_clean = normalize_year_col(df_clean)
            outname = "vaccine_introduction_cleaned.csv"
        elif logical_name == "vaccine_schedule":
            df_clean = standardize_cols(df)
            df_clean = normalize_year_col(df_clean)
            outname = "vaccine_schedule_cleaned.csv"
        else:
            df_clean = standardize_cols(df)
            outname = f"{logical_name}_cleaned.csv"

        if df_clean is not None and "code" in df_clean.columns:
            df_clean["code"] = df_clean["code"].astype(str).str.upper().str.strip().replace({"nan": None})
        if df_clean is not None and "iso_3_code" in df_clean.columns:
            df_clean["iso_3_code"] = df_clean["iso_3_code"].astype(str).str.upper().str.strip().replace({"nan": None})

        write_clean(df_clean, outname)
        results[logical_name] = (raw_path.name, outname, None if df_clean is None else len(df_clean))
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dump-csvs", action="store_true", help="Write cleaned CSVs to data/cleaned")
    args = parser.parse_args()
    if args.dump_csvs:
        print("Starting ETL -> dump CSVs")
        res = etl_dump()
        print("\nSummary:")
        for k, v in res.items():
            if v is None:
                print(f" - {k}: not found")
            else:
                raw, out, n = v
                print(f" - {k}: loaded {raw} -> wrote {out} ({n} rows)")
    else:
        print("No action specified. Use --dump-csvs to run ETL and write cleaned CSVs.")
