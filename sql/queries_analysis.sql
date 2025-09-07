-- sql/queries_analysis.sql
-- Run in Postgres with search_path = vacc
-- ===== EASY QUESTIONS =====
-- Q1 & Q9: How do vaccination rates correlate with a decrease in disease incidence?
-- country-level Pearson correlation across years (coverage vs incidence_rate)
WITH cov AS (
    SELECT code,
        year,
        AVG(coverage) as coverage
    FROM coverage
    GROUP BY code,
        year
),
inc AS (
    SELECT code,
        year,
        AVG(incidence_rate) as incidence_rate
    FROM incidence
    GROUP BY code,
        year
),
j AS (
    SELECT c.code,
        c.year,
        c.coverage,
        i.incidence_rate
    FROM cov c
        JOIN inc i USING(code, year)
    WHERE c.coverage IS NOT NULL
        AND i.incidence_rate IS NOT NULL
)
SELECT code,
    corr(coverage, incidence_rate) AS corr_cov_inc,
    COUNT(*) as n_obs
FROM j
GROUP BY code
ORDER BY corr_cov_inc NULLS LAST;
-- Q2: Drop-off between 1st dose and subsequent doses (generic approach)
-- This assumes antigen naming includes digits or dose in antigen_description
WITH parsed AS (
    SELECT code,
        year,
        antigen,
        coverage,
        CASE
            WHEN antigen ~* '1'
            OR antigen ILIKE '%dose1%'
            OR antigen ILIKE '%d1%' THEN 1
            WHEN antigen ~* '2'
            OR antigen ILIKE '%dose2%'
            OR antigen ILIKE '%d2%' THEN 2
            WHEN antigen ~* '3'
            OR antigen ILIKE '%dose3%'
            OR antigen ILIKE '%d3%' THEN 3
            ELSE NULL
        END as dose
    FROM coverage
    WHERE coverage IS NOT NULL
)
SELECT code,
    year,
    MAX(
        CASE
            WHEN dose = 1 THEN coverage
        END
    ) AS dose1_cov,
    MAX(
        CASE
            WHEN dose = 2 THEN coverage
        END
    ) AS dose2_cov,
    MAX(
        CASE
            WHEN dose = 3 THEN coverage
        END
    ) AS dose3_cov,
    (
        MAX(
            CASE
                WHEN dose = 1 THEN coverage
            END
        ) - MAX(
            CASE
                WHEN dose = 3 THEN coverage
            END
        )
    ) AS drop_1_to_3
FROM parsed
GROUP BY code,
    year
ORDER BY drop_1_to_3 DESC NULLS LAST
LIMIT 200;
-- Q3: Are vaccination rates different between genders?
SELECT gender,
    AVG(coverage) as avg_coverage,
    COUNT(*) as n
FROM coverage
WHERE gender IS NOT NULL
GROUP BY gender
ORDER BY avg_coverage DESC;
-- Q4: How does education level impact vaccination rates?
SELECT education_level,
    AVG(coverage) as avg_coverage,
    COUNT(*) as n
FROM coverage
WHERE education_level IS NOT NULL
GROUP BY education_level
ORDER BY avg_coverage DESC;
-- Q5: Urban vs Rural vaccination rate difference
SELECT urban_rural,
    AVG(coverage) as avg_coverage,
    COUNT(*) as n
FROM coverage
WHERE urban_rural IS NOT NULL
GROUP BY urban_rural
ORDER BY avg_coverage DESC;
-- Q6: Has booster uptake increased over time?
SELECT year,
    AVG(coverage) as avg_booster_cov,
    COUNT(*) as n
FROM coverage
WHERE antigen ILIKE '%boost%'
    OR antigen_description ILIKE '%booster%'
GROUP BY year
ORDER BY year;
-- Q7: Seasonal pattern (if you have a date or month)
-- If you have 'date' column: extract month. Otherwise skip.
SELECT EXTRACT(
        MONTH
        FROM to_date(year::text, 'YYYY')
    ) AS month,
    AVG(coverage) as avg_cov,
    COUNT(*) as n
FROM coverage
WHERE year IS NOT NULL
GROUP BY month
ORDER BY month;
-- Q8: Population density vs coverage (requires country_lookup.population and an external density field)
-- Assuming country_lookup has 'population' and another table or field has 'area_km2' (not provided). Example:
-- SELECT c.iso3, cl.population/cl.area_km2 as pop_density, AVG(cv.coverage) as avg_cov
-- FROM coverage cv JOIN country_lookup cl ON cv.code = cl.iso3
-- GROUP BY c.iso3, pop_density
-- ORDER BY avg_cov DESC;
-- Q10: Regions with high incidence despite high vaccination
WITH cov_avg AS (
    SELECT code,
        AVG(coverage) as avg_cov
    FROM coverage
    GROUP BY code
),
inc_avg AS (
    SELECT code,
        AVG(incidence_rate) as avg_inc
    FROM incidence
    GROUP BY code
),
joined AS (
    SELECT c.code,
        c.avg_cov,
        i.avg_inc
    FROM cov_avg c
        JOIN inc_avg i USING(code)
)
SELECT code,
    avg_cov,
    avg_inc
FROM joined
WHERE avg_cov >= (
        SELECT percentile_cont(0.75) WITHIN GROUP (
                ORDER BY avg_cov
            )
        FROM cov_avg
    )
    AND avg_inc >= (
        SELECT percentile_cont(0.75) WITHIN GROUP (
                ORDER BY avg_inc
            )
        FROM inc_avg
    )
ORDER BY avg_inc DESC;
-- ===== MEDIUM QUESTIONS =====
-- M1: Correlation between vaccine introduction and decrease in disease cases (aggregate)
-- For each vaccine introduction event, compute avg cases 3 years before vs 3 years after
WITH intro AS (
    SELECT iso_3_code AS code,
        description AS vaccine,
        year as intro_year
    FROM vaccine_introduction
    WHERE intro IS TRUE
),
cases AS (
    SELECT code,
        year,
        SUM(cases) as cases
    FROM reported_cases
    GROUP BY code,
        year
)
SELECT i.code,
    i.vaccine,
    i.intro_year,
    AVG(
        CASE
            WHEN c.year BETWEEN i.intro_year - 3 AND i.intro_year - 1 THEN c.cases
        END
    ) as avg_before,
    AVG(
        CASE
            WHEN c.year BETWEEN i.intro_year + 1 AND i.intro_year + 3 THEN c.cases
        END
    ) as avg_after,
    (
        AVG(
            CASE
                WHEN c.year BETWEEN i.intro_year + 1 AND i.intro_year + 3 THEN c.cases
            END
        ) - AVG(
            CASE
                WHEN c.year BETWEEN i.intro_year - 3 AND i.intro_year - 1 THEN c.cases
            END
        )
    ) as delta_after_minus_before
FROM intro i
    LEFT JOIN cases c ON i.code = c.code
GROUP BY i.code,
    i.vaccine,
    i.intro_year
ORDER BY delta_after_minus_before ASC NULLS LAST;
-- M2: Trend in disease cases before and after vaccination campaigns (example for a given disease)
-- Replace 'measles' with target disease
WITH measles_cases AS (
    SELECT code,
        year,
        SUM(cases) as cases
    FROM reported_cases
    WHERE LOWER(disease) LIKE '%measles%'
    GROUP BY code,
        year
)
SELECT code,
    year,
    cases
FROM measles_cases
ORDER BY code,
    year;
-- M3: Diseases with most reduction due to vaccination
-- Compare avg cases 5 years before introduction and 5 years after, then rank by reduction
WITH intro AS (
    SELECT iso_3_code AS code,
        description AS vaccine,
        year as intro_year
    FROM vaccine_introduction
    WHERE intro IS TRUE
),
cases AS (
    SELECT code,
        year,
        disease,
        SUM(cases) as cases
    FROM reported_cases
    GROUP BY code,
        year,
        disease
)
SELECT i.code,
    i.vaccine,
    i.intro_year,
    c.disease,
    AVG(
        CASE
            WHEN c.year BETWEEN i.intro_year - 5 AND i.intro_year - 1 THEN c.cases
        END
    ) as avg_before,
    AVG(
        CASE
            WHEN c.year BETWEEN i.intro_year + 1 AND i.intro_year + 5 THEN c.cases
        END
    ) as avg_after,
    (
        AVG(
            CASE
                WHEN c.year BETWEEN i.intro_year - 5 AND i.intro_year - 1 THEN c.cases
            END
        ) - AVG(
            CASE
                WHEN c.year BETWEEN i.intro_year + 1 AND i.intro_year + 5 THEN c.cases
            END
        )
    ) as reduction
FROM intro i
    LEFT JOIN cases c ON i.code = c.code
GROUP BY i.code,
    i.vaccine,
    i.intro_year,
    c.disease
ORDER BY reduction DESC NULLS LAST
LIMIT 200;
-- M4: Percentage of target population covered by each vaccine (per country-year)
SELECT code,
    year,
    antigen,
    SUM(dodge) as doses_administered,
    SUM(target_number) as target_population,
    CASE
        WHEN SUM(target_number) > 0 THEN (SUM(dodge)::numeric / SUM(target_number) * 100)
    END as pct_coverage_est
FROM coverage
GROUP BY code,
    year,
    antigen
ORDER BY pct_coverage_est DESC NULLS LAST
LIMIT 200;
-- M5: How schedule (boosters) impact target population coverage
SELECT vaccine_code,
    schedule_rounds,
    AVG(
        CASE
            WHEN schedule_rounds ILIKE '%1%' THEN 1
            ELSE 0
        END
    ) as has_round1,
    COUNT(*) as n
FROM vaccine_schedule
GROUP BY vaccine_code,
    schedule_rounds
ORDER BY n DESC;
-- M6: Disparities in vaccine introduction timelines across WHO regions
SELECT who_region,
    vaccine,
    MIN(intro_year) as earliest_intro,
    MAX(intro_year) as latest_intro,
    COUNT(*) as n_countries
FROM (
        SELECT iso_3_code,
            description as vaccine,
            year as intro_year,
            who_region
        FROM vaccine_introduction
        WHERE intro IS TRUE
    ) t
GROUP BY who_region,
    vaccine
ORDER BY who_region,
    earliest_intro;
-- M7: Vaccine coverage vs disease reduction for specific antigen/disease
-- Example mapping antigen -> disease should be provided. Here's a simple join by code/year.
SELECT c.code,
    c.year,
    c.antigen,
    AVG(c.coverage) as avg_cov,
    AVG(i.incidence_rate) as avg_inc
FROM coverage c
    JOIN incidence i ON c.code = i.code
    AND c.year = i.year
GROUP BY c.code,
    c.year,
    c.antigen
ORDER BY avg_cov DESC NULLS LAST
LIMIT 200;
-- M8: Regions/countries with low coverage despite high availability (availability approximated by 'intro' and schedule presence)
WITH availability AS (
    SELECT iso_3_code as code,
        COUNT(*) as n_introductions
    FROM vaccine_introduction
    WHERE intro IS TRUE
    GROUP BY iso_3_code
),
cov AS (
    SELECT code,
        AVG(coverage) as avg_cov
    FROM coverage
    GROUP BY code
)
SELECT a.code,
    a.n_introductions,
    cov.avg_cov
FROM availability a
    LEFT JOIN cov ON a.code = cov.code
WHERE cov.avg_cov < (
        SELECT percentile_cont(0.25) WITHIN GROUP (
                ORDER BY avg_cov
            )
        FROM cov
    )
ORDER BY n_introductions DESC,
    cov.avg_cov ASC
LIMIT 200;
-- M9: Gaps in coverage for high-priority vaccines (example for Hepatitis B)
SELECT code,
    year,
    antigen,
    coverage
FROM coverage
WHERE antigen ILIKE '%hepatitis b%'
    OR antigen_description ILIKE '%hepatitis b%'
ORDER BY coverage ASC NULLS FIRST
LIMIT 200;
-- M10: Are certain diseases more prevalent in specific geographic areas?
SELECT disease,
    name as country,
    year,
    SUM(cases) as cases
FROM reported_cases
GROUP BY disease,
    name,
    year
ORDER BY disease,
    cases DESC
LIMIT 400;