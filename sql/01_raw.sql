
-- BRONZE LAYER
-- Load original JSON files into DuckDB.

CREATE SCHEMA IF NOT EXISTS raw;

-- Compendium of Physical Activities
CREATE OR REPLACE TABLE raw.fitness_activities AS
SELECT
    filename AS _source_file,
    * EXCLUDE (filename)
FROM read_json_auto(
    '__FITNESS_RAW_GLOB__',
    filename = true
);


-- Open Food Facts
CREATE OR REPLACE TABLE raw.nutrition AS
SELECT
    filename AS _source_file,
    * EXCLUDE (filename)
FROM read_json_auto(
    '__FOODS_RAW_GLOB__',
    filename = true
);
