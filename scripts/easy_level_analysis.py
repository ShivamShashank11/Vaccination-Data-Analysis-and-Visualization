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

# Merge coverage + incidence for analysis
merged = pd.merge(coverage, incidence, on=["code", "year", "group", "name"], how="inner")

# =========================
# Q1: Vaccination vs Disease Incidence Correlation
# =========================
if "incidence_rate" in merged.columns:
    corr = merged["coverage"].corr(merged["incidence_rate"])
    print(f"Q1: Correlation between vaccination coverage and disease incidence = {corr:.2f}")

    plt.figure(figsize=(8, 6))
    sns.scatterplot(data=merged, x="coverage", y="incidence_rate", alpha=0.5)
    plt.title("Q1: Vaccination Coverage vs Disease Incidence")
    plt.xlabel("Coverage (%)")
    plt.ylabel("Incidence Rate")
    plt.show(block=False)
else:
    print("Q1: Column 'incidence_rate' not found in merged data.")

# =========================
# Q2: Drop-off Rate (1st vs subsequent doses)
# =========================
if "doses" in coverage.columns:
    coverage_by_dose = coverage.groupby("antigen")["doses"].mean().sort_values(ascending=False)
    print("\nQ2: Average doses administered by vaccine:\n", coverage_by_dose.head())
    coverage_by_dose.plot(kind="bar", figsize=(10, 5))
    plt.title("Q2: Average Doses Administered per Vaccine")
    plt.show(block=False)
else:
    print("\nQ2: Column 'doses' not found in coverage dataset.")

# =========================
# Q6: Booster Dose uptake over time
# =========================
if "antigen_description" in coverage.columns:
    booster = coverage[coverage["antigen_description"].str.contains("booster", case=False, na=False)]
    if not booster.empty:
        booster_trend = booster.groupby("year")["coverage"].mean()
        print("\nQ6: Booster Dose Uptake Trend:\n", booster_trend.head())
        booster_trend.plot(kind="line", marker="o", figsize=(8, 5))
        plt.title("Q6: Booster Dose Uptake Over Time")
        plt.xlabel("Year")
        plt.ylabel("Coverage (%)")
        plt.show(block=False)
    else:
        print("\nQ6: No explicit booster dose data found.")
else:
    print("\nQ6: Column 'antigen_description' not found in coverage dataset.")

# =========================
# Q10: High incidence despite high vaccination
# =========================
if "incidence_rate" in merged.columns:
    threshold_cov = 80
    threshold_inc = merged["incidence_rate"].quantile(0.75)

    problematic = merged[
        (merged["coverage"] > threshold_cov) & (merged["incidence_rate"] > threshold_inc)
    ]

    print("\nQ10: Regions with High Disease Incidence despite High Vaccination:\n",
          problematic[["name", "year", "coverage", "incidence_rate"]].head(10))
else:
    print("\nQ10: Column 'incidence_rate' not found in merged dataset.")
