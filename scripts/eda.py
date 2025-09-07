import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned")

# Load datasets
coverage = pd.read_csv(os.path.join(CLEANED_PATH, "coverage_data_cleaned.csv"))
incidence = pd.read_csv(os.path.join(CLEANED_PATH, "incidence_rate_cleaned.csv"))
reported = pd.read_csv(os.path.join(CLEANED_PATH, "reported_cases_cleaned.csv"))
intro = pd.read_csv(os.path.join(CLEANED_PATH, "vaccine_introduction_cleaned.csv"))
schedule = pd.read_csv(os.path.join(CLEANED_PATH, "vaccine_schedule_cleaned.csv"))

# =========================
# BASIC SUMMARY
# =========================
print("\n📊 Dataset Info & Missing Values:")
for name, df in {
    "Coverage": coverage, 
    "Incidence": incidence, 
    "Reported": reported,
    "Introduction": intro, 
    "Schedule": schedule
}.items():
    print(f"\n--- {name} ---")
    print(df.info())
    print("Missing values:\n", df.isna().sum())

# =========================
# SAMPLE VISUALIZATIONS
# =========================

# 1. Vaccination coverage trend over years
plt.figure(figsize=(10,6))
coverage.groupby("year")["coverage"].mean().plot(kind="line", marker="o")
plt.title("Average Vaccination Coverage Over Years")
plt.xlabel("Year")
plt.ylabel("Coverage (%)")
plt.grid(True)
plt.show()

# 2. Disease incidence trend
plt.figure(figsize=(10,6))
incidence.groupby("year")["incidence rate"].mean().plot(kind="line", color="red", marker="x")
plt.title("Average Disease Incidence Rate Over Years")
plt.xlabel("Year")
plt.ylabel("Incidence Rate")
plt.grid(True)
plt.show()

# 3. Correlation between vaccination coverage & disease incidence
merged = pd.merge(coverage, incidence, on=["code","year","group","name"], how="inner")
plt.figure(figsize=(8,6))
sns.scatterplot(data=merged, x="coverage", y="incidence rate", alpha=0.5)
plt.title("Vaccination Coverage vs Disease Incidence")
plt.xlabel("Coverage (%)")
plt.ylabel("Incidence Rate")
plt.show()
