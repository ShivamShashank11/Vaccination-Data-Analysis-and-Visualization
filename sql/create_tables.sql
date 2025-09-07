-- sql/create_tables.sql
CREATE SCHEMA IF NOT EXISTS vacc;
SET search_path = vacc;
CREATE TABLE IF NOT EXISTS country_lookup (
    iso3 VARCHAR(3) PRIMARY KEY,
    country_name TEXT,
    who_region TEXT,
    population BIGINT
);
CREATE TABLE IF NOT EXISTS coverage (
    id SERIAL PRIMARY KEY,
    group_name TEXT,
    code VARCHAR(3),
    name TEXT,
    year INT,
    antigen TEXT,
    antigen_description TEXT,
    coverage_category TEXT,
    coverage_category_description TEXT,
    target_number BIGINT,
    dodge BIGINT,
    coverage NUMERIC(6, 2),
    gender TEXT,
    urban_rural TEXT,
    education_level TEXT
);
CREATE INDEX IF NOT EXISTS idx_coverage_code_year ON coverage(code, year);
CREATE TABLE IF NOT EXISTS incidence (
    id SERIAL PRIMARY KEY,
    group_name TEXT,
    code VARCHAR(3),
    name TEXT,
    year INT,
    disease TEXT,
    disease_description TEXT,
    denominator TEXT,
    incidence_rate NUMERIC(10, 4)
);
CREATE INDEX IF NOT EXISTS idx_incidence_code_year ON incidence(code, year);
CREATE TABLE IF NOT EXISTS reported_cases (
    id SERIAL PRIMARY KEY,
    group_name TEXT,
    code VARCHAR(3),
    name TEXT,
    year INT,
    disease TEXT,
    disease_description TEXT,
    cases BIGINT
);
CREATE INDEX IF NOT EXISTS idx_reported_cases_code_year ON reported_cases(code, year);
CREATE TABLE IF NOT EXISTS vaccine_introduction (
    id SERIAL PRIMARY KEY,
    iso_3_code VARCHAR(3),
    country_name TEXT,
    who_region TEXT,
    year INT,
    description TEXT,
    intro BOOLEAN
);
CREATE INDEX IF NOT EXISTS idx_intro_code_year ON vaccine_introduction(iso_3_code, year);
CREATE TABLE IF NOT EXISTS vaccine_schedule (
    id SERIAL PRIMARY KEY,
    iso_3_code VARCHAR(3),
    country_name TEXT,
    who_region TEXT,
    year INT,
    vaccine_code TEXT,
    vaccine_description TEXT,
    schedule_rounds TEXT,
    target_pop TEXT,
    target_pop_description TEXT,
    geoarea TEXT,
    age_administered TEXT,
    source_comment TEXT
);