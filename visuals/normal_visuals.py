# visuals/normal_visuals.py
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

DB_URI = "postgresql://username:password@localhost:5432/vaccination_db"

def engine():
    return create_engine(DB_URI)

def load_table(table):
    return pd.read_sql_table(table, engine(), schema='vacc')

def plot_country_coverage_over_time(country_code, antigen_keyword=None):
    df = load_table('coverage')
    df = df[df['code'] == country_code]
    if antigen_keyword:
        df = df[df['antigen'].str.contains(antigen_keyword, na=False, case=False)]
    df = df.sort_values('year')
    df = df.groupby('year')['coverage'].mean().reset_index()
    plt.figure()
    plt.plot(df['year'], df['coverage'], marker='o')
    plt.title(f"{country_code} coverage over time")
    plt.xlabel('Year')
    plt.ylabel('Coverage (%)')
    plt.grid(True)
    plt.show()

def plot_top_countries_by_coverage(year, top_n=20):
    df = load_table('coverage')
    df = df[df['year'] == year]
    df = df.groupby('name')['coverage'].mean().reset_index().dropna()
    df = df.sort_values('coverage', ascending=False).head(top_n)
    plt.figure(figsize=(8,6))
    plt.barh(df['name'], df['coverage'])
    plt.gca().invert_yaxis()
    plt.title(f"Top {top_n} countries by coverage ({year})")
    plt.xlabel('Coverage (%)')
    plt.show()

if __name__ == "__main__":
    plot_country_coverage_over_time('IND', 'DPT')
    plot_top_countries_by_coverage(2022, top_n=25)


