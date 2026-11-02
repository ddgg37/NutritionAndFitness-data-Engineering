CREATE SCHEMA IF NOT EXISTS staging;

--- fitness
CREATE OR REPLACE TABLE staging.fitness_activities AS
SELECT
    TRIM(major_heading) AS major_heading,
    TRIM(CAST(activity_code AS VARCHAR)) AS activity_code,
    TRY_CAST(met_value AS DOUBLE) AS met_value,
    TRIM(activity_description) AS activity_description
FROM raw.fitness_activities
WHERE major_heading IS NOT NULL
  AND TRIM(major_heading) <> ''
  AND REGEXP_FULL_MATCH(
      TRIM(CAST(activity_code AS VARCHAR)),
      '[0-9]{5}'
  )
  AND TRY_CAST(met_value AS DOUBLE) > 0
  AND activity_description IS NOT NULL
  AND TRIM(activity_description) <> '';
