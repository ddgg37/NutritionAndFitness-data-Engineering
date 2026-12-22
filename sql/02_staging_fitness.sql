CREATE SCHEMA IF NOT EXISTS staging;

-- ==========================================
-- SILVER: Fitness 
-- ==========================================

CREATE OR REPLACE TABLE staging.fitness_activities AS
SELECT
    fitness_activity_id,
    TRIM(major_heading) AS major_heading,
    TRIM(activity_code) AS activity_code,
    met_value,
    TRIM(activity_description) AS activity_description,
    _source_file,
    _imported_datetime
FROM raw.fitness_activities
WHERE major_heading IS NOT NULL
  AND TRIM(major_heading) <> ''
  AND REGEXP_FULL_MATCH(
      TRIM(activity_code),
      '[0-9]{5}'
  )
  AND met_value > 0
  AND activity_description IS NOT NULL
  AND TRIM(activity_description) <> '';
