-- sql/insert_data.sql
-- Adjust absolute paths and permissions for your DB server. Example for Postgres:
COPY vacc.country_lookup (iso3, country_name, who_region, population)
FROM '/absolute/path/to/data/country_lookup.csv' WITH CSV HEADER;
COPY vacc.coverage (
    group_name,
    code,
    name,
    year,
    antigen,
    antigen_description,
    coverage_category,
    coverage_category_description,
    target_number,
    dodge,
    coverage,
    gender,
    urban_rural,
    education_level
)
FROM '/absolute/path/to/data/cleaned/coverage_clean.csv' WITH CSV HEADER;
COPY vacc.incidence (
    group_name,
    code,
    name,
    year,
    disease,
    disease_description,
    denominator,
    incidence_rate
)
FROM '/absolute/path/to/data/cleaned/incidence_clean.csv' WITH CSV HEADER;
COPY vacc.reported_cases (
    group_name,
    code,
    name,
    year,
    disease,
    disease_description,
    cases
)
FROM '/absolute/path/to/data/cleaned/reported_cases_clean.csv' WITH CSV HEADER;
COPY vacc.vaccine_introduction (
    iso_3_code,
    country_name,
    who_region,
    year,
    description,
    intro
)
FROM '/absolute/path/to/data/cleaned/vaccine_introduction_clean.csv' WITH CSV HEADER;