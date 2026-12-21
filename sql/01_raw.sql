
-- BRONZE LAYER
-- Load original JSON files into DuckDB.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.fitness_activities (
    major_heading        VARCHAR,
    activity_code        VARCHAR,
    met_value            DOUBLE,
    activity_description VARCHAR,
    _source_file         VARCHAR,
    _imported_date_time  TIMESTAMP
);

-- Open Food Facts
CREATE TABLE IF NOT EXISTS raw.nutrition (
    product_code            VARCHAR,
    product_name    VARCHAR,
    brands          VARCHAR,
    categories      VARCHAR,
    quantity        VARCHAR,
    serving_size    VARCHAR,
    countries       VARCHAR,
    energy_kcal_100g DOUBLE,
    proteins_100g DOUBLE,
    carbohydrates_100g DOUBLE,
    fat_100g DOUBLE,
    _source_file VARCHAR,
    _imported_datetime TIMESTAMP
);

TRUNCATE TABLE raw.fitness_activities;

INSERT INTO raw.fitness_activities (
    major_heading,
    activity_code,
    met_value,
    activity_description,
    _source_file,
    _imported_date_time
)
SELECT
    MajorHeading        AS major_heading,
    ActivityCode        AS activity_code,
    METValue            AS met_value,
    ActivityDescription AS activity_description,
    filename            AS _source_file,
    CURRENT_TIMESTAMP   AS _imported_date_time
FROM read_json(
    '__FITNESS_RAW_GLOB__',
    columns = {
        MajorHeading: 'VARCHAR',
        ActivityCode: 'VARCHAR',
        METValue: 'DOUBLE',
        ActivityDescription: 'VARCHAR'
    },
    filename = true
);

TRUNCATE TABLE raw.nutrition;

INSERT INTO raw.nutrition (
    product_code,
    product_name,
    brands,
    categories,
    quantity,
    serving_size,
    countries,
    energy_kcal_100g,
    proteins_100g,
    carbohydrates_100g,
    fat_100g,
    _source_file,
    _imported_datetime
)
SELECT
    product_code,
    product_name,
    brands,
    categories,
    quantity,
    serving_size,
    countries,
    COALESCE(TRY_CAST(nutriments ->> 'energy-kcal_100g' AS DOUBLE),0.0) -- if error happens TRY_CAST will populate with NULL
        AS energy_kcal_100g,
    COALESCE(TRY_CAST(nutriments ->> 'proteins_100g' AS DOUBLE),0.0)
        AS proteins_100g,
    COALESCE(TRY_CAST(nutriments ->> 'carbohydrates_100g' AS DOUBLE),0.0)
        AS carbohydrates_100g,
    COALESCE(TRY_CAST(nutriments ->> 'fat_100g' AS DOUBLE),0.0)
        AS fat_100g,
    filename AS _source_file,
    CURRENT_TIMESTAMP AS _imported_datetime
FROM read_json(
    '__FOODS_RAW_GLOB__',
    columns = {
        product_code: 'VARCHAR',
        product_name: 'VARCHAR',
        brands: 'VARCHAR',
        categories: 'VARCHAR',
        quantity: 'VARCHAR',
        serving_size: 'VARCHAR',
        countries: 'VARCHAR',
        nutriments: 'JSON'
    },
    filename = true
);
