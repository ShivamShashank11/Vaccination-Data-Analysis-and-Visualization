import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import os

# MySQL Config
DB_USER = "root"                 # apna MySQL user
DB_PASS = quote_plus("Nicky@123")  # password ko encode karo
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "vaccination_db"

# Create connection engine
engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned")

# Mapping cleaned CSV -> SQL tables
files = {
    "coverage_data_cleaned.csv": "coverage_data",
    "incidence_rate_cleaned.csv": "incidence_rate",
    "reported_cases_cleaned.csv": "reported_cases",
    "vaccine_introduction_cleaned.csv": "vaccine_introduction",
    "vaccine_schedule_cleaned.csv": "vaccine_schedule"
}

# Load data into MySQL
for csv_file, table in files.items():
    path = os.path.join(CLEANED_PATH, csv_file)
    print(f"🔄 Loading {csv_file} into {table} ...")
    df = pd.read_csv(path)
    
    # Handling large datasets in chunks (optional but safe)
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=1000)
    
    print(f"✅ {table} loaded successfully!")

print("\n🎉 All CSVs have been loaded into MySQL successfully!")
