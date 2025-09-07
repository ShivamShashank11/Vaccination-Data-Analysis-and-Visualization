# scripts/export_queries.py
import os
import sqlalchemy
import pandas as pd
from pathlib import Path

OUT = Path.cwd() / "visuals" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

DB_URI = os.environ.get("DB_URI", None)
if not DB_URI:
    print("DB_URI not set. Skipping DB export. To enable, set environment variable DB_URI.")
    print("Example (Windows PowerShell): $env:DB_URI='postgresql://user:pass@localhost:5432/db'")
    raise SystemExit(0)

engine = sqlalchemy.create_engine(DB_URI)

# Load the full queries file and split into named queries you want to export
queries_file = Path.cwd() / "sql" / "queries_analysis.sql"
if not queries_file.exists():
    print("queries_analysis.sql not found in sql/. Exiting.")
    raise SystemExit(1)

sql_text = queries_file.read_text()

# You can customize how to split and run queries. Here we'll run a small set of important queries.
# For safety, run only queries that return result sets (no DDL).
exports = {
    "coverage_incidence_correlation": """
WITH cov AS (
  SELECT code, year, AVG(coverage) as coverage
  FROM coverage
  GROUP BY code, year
),
inc AS (
  SELECT code, year, AVG(incidence_rate) as incidence_rate
  FROM incidence
  GROUP BY code, year
),
j AS (
  SELECT c.code, c.year, c.coverage, i.incidence_rate
  FROM cov c JOIN inc i USING(code, year)
  WHERE c.coverage IS NOT NULL AND i.incidence_rate IS NOT NULL
)
SELECT code, corr(coverage, incidence_rate) AS corr_cov_inc, COUNT(*) as n_obs
FROM j
GROUP BY code
ORDER BY corr_cov_inc NULLS LAST;
""",
    "top_dropoffs": """
WITH parsed AS (
  SELECT code, year, antigen, coverage,
         CASE
           WHEN antigen ~* '1' OR antigen ILIKE '%dose1%' OR antigen ILIKE '%d1%' THEN 1
           WHEN antigen ~* '2' OR antigen ILIKE '%dose2%' OR antigen ILIKE '%d2%' THEN 2
           WHEN antigen ~* '3' OR antigen ILIKE '%dose3%' OR antigen ILIKE '%d3%' THEN 3
           ELSE NULL
         END as dose
  FROM coverage
  WHERE coverage IS NOT NULL
)
SELECT code, year,
       MAX(CASE WHEN dose=1 THEN coverage END) AS dose1_cov,
       MAX(CASE WHEN dose=2 THEN coverage END) AS dose2_cov,
       MAX(CASE WHEN dose=3 THEN coverage END) AS dose3_cov,
       (MAX(CASE WHEN dose=1 THEN coverage END) - MAX(CASE WHEN dose=3 THEN coverage END)) AS drop_1_to_3
FROM parsed
GROUP BY code, year
ORDER BY drop_1_to_3 DESC NULLS LAST
LIMIT 200;
"""
}

with engine.connect() as conn:
    for name, q in exports.items():
        try:
            print(f"Running query: {name} ...")
            df = pd.read_sql_query(q, conn)
            out_fn = OUT / f"query_{name}.csv"
            df.to_csv(out_fn, index=False)
            print(f"Saved {out_fn} ({len(df)} rows)")
        except Exception as e:
            print(f"Failed to run {name}: {e}")


