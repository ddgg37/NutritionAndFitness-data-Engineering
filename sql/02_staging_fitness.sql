CREATE SCHEMA IF NOT EXISTS staging;

-- ==========================================
-- SILVER: Fitness 
-- ==========================================

CREATE OR REPLACE TABLE staging.fitness_activities AS
SELECT
    TRIM(CAST("Major Heading" AS VARCHAR)) AS major_heading,
    TRIM(CAST("Activity Code" AS VARCHAR)) AS activity_code,
    TRY_CAST("MET Value" AS DOUBLE) AS met_value,
    TRIM("Activity Description") AS activity_description
FROM raw.fitness_activities
WHERE "Major Heading" IS NOT NULL
  AND TRIM("Major Heading") <> ''
  AND REGEXP_FULL_MATCH(
      TRIM(CAST("Activity Code" AS VARCHAR)),
      '[0-9]{5}'
  )
  AND TRY_CAST("MET Value" AS DOUBLE) > 0
  AND "Activity Description" IS NOT NULL
  AND TRIM("Activity Description") <> '';
