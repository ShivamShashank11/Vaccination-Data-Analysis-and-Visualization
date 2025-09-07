"""
scripts/medium_level_analysis.py
Performs Medium-level analyses:
 - Pre/post vaccine introduction trends (3-year average)
 - Which diseases reduced most after introduction
 - Percentage target population covered per vaccine (approx)
 - WHO region intro timeline summary
Outputs PNGs/CSVs to visuals/outputs/
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path.cwd()
CLEAN = ROOT / "data" / "cleaned"
OUT = ROOT / "visuals" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

cov = pd.read_csv(CLEAN / "coverage_data_cleaned.csv")
cases = pd.read_csv(CLEAN / "reported_cases_cleaned.csv")
intro = pd.read_csv(CLEAN / "vaccine_introduction_cleaned.csv")
schedule = pd.read_csv(CLEAN / "vaccine_schedule_cleaned.csv")

# Normalize years
for df in (cov, cases, intro, schedule):
    if 'year' in df.columns:
        df['year'] = pd.to_numeric(df['year'], errors='coerce')
        df.dropna(subset=['year'], inplace=True)
        df['year'] = df['year'].astype(int)

# M1 & M2: For each intro event, compute avg cases 3 years before and after
print("\nM1/M2: Pre/post introduction average cases (3-year window)")
intro_true = intro[intro.get('intro', True) == True] if 'intro' in intro.columns else intro.copy()
# ensure code col name matches
code_col = 'iso_3_code' if 'iso_3_code' in intro_true.columns else ('code' if 'code' in intro_true.columns else None)
results = []
for idx, row in intro_true.iterrows():
    code = row.get(code_col) or row.get('country_name') or row.get('country')
    if pd.isna(code) or 'year' not in row or pd.isna(row['year']): continue
    y0 = int(row['year'])
    before = cases[(cases['code']==code) & (cases['year'] >= y0-3) & (cases['year'] <= y0-1) ].groupby('disease')['cases'].mean()
    after  = cases[(cases['code']==code) & (cases['year'] >= y0+1) & (cases['year'] <= y0+3) ].groupby('disease')['cases'].mean()
    merged = pd.DataFrame({'before': before, 'after': after}).dropna(how='all')
    if merged.empty: continue
    merged['reduction'] = merged['before'] - merged['after']
    top = merged.sort_values('reduction', ascending=False).head(5)
    results.append({'code':code, 'intro_year':y0, 'top_reductions': top.head(3).to_dict()})
# Print a concise sample
print("Sample pre/post reductions (showing up to 10 countries):")
for r in results[:10]:
    print(r['code'], r['intro_year'], list(r['top_reductions'].keys()))

# M3: diseases with most reduction across dataset (5-year window)
# Build intro lookup per code & vaccine if possible
intro_map = intro.set_index('iso_3_code') if 'iso_3_code' in intro.columns else None
# naive approach: for each disease, compare avg cases in 5 years before vs 5 years after median intro year
disease_reductions = {}
for disease in cases['disease'].dropna().unique():
    df_d = cases[cases['disease']==disease]
    # need intro years per country to do per-country comparison; fallback: global avg trend
    avg_before = df_d[df_d['year'] < df_d['year'].median()]['cases'].mean()
    avg_after  = df_d[df_d['year'] >= df_d['year'].median()]['cases'].mean()
    disease_reductions[disease] = (avg_before - avg_after)
drs = pd.Series(disease_reductions).sort_values(ascending=False)
print("\nM3: Diseases with largest avg reduction (dataset-level approximate):")
print(drs.head(10).to_string())

# M4: % of target population covered by vaccine (approx using dodge/target_number)
if {'dodge','target_number'}.issubset(cov.columns):
    pct = cov.groupby(['code','year','antigen']).agg({'dodge':'sum','target_number':'sum'}).reset_index()
    pct['coverage_pct'] = pct.apply(lambda r: (r['dodge']/r['target_number']*100) if r['target_number']>0 else np.nan, axis=1)
    print("\nM4: Sample coverage_pct by vaccine (top rows):")
    print(pct.sort_values('coverage_pct', ascending=False).head(10).to_string(index=False))
    pct[['code','year','antigen','coverage_pct']].to_csv(OUT / "vaccine_coverage_pct_by_country_year.csv", index=False)
else:
    print("\nM4: dodge/target_number columns not present; cannot compute coverage_pct reliably.")

# M6: disparities in vaccine introduction timelines across WHO regions
if 'who_region' in intro.columns and 'year' in intro.columns:
    intro_summary = intro.groupby('who_region')['year'].agg(['min','max','count']).reset_index().sort_values('min')
    print("\nM6: Vaccine intro timeline by WHO region (sample):")
    print(intro_summary.to_string(index=False))
    intro_summary.to_csv(OUT / "intro_timeline_by_who_region.csv", index=False)
else:
    print("\nM6: who_region or year missing in introductions; skipping detailed region timeline.")

# Save a short summary csv of top disease reductions
drs.head(50).to_csv(OUT / "disease_avg_reduction_approx.csv", header=['reduction'])

print("\nMedium-level analysis done. Outputs saved to:", OUT)
