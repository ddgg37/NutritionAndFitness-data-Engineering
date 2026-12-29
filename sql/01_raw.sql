
-- Load original JSON files into DuckDB.

CREATE SCHEMA IF NOT EXISTS raw;

-- Primary key sequences
CREATE SEQUENCE IF NOT EXISTS raw.fitness_activities_seq START 1;
CREATE SEQUENCE IF NOT EXISTS raw.nutrition_seq START 1;

-- Fitness
CREATE TABLE IF NOT EXISTS raw.fitness_activities (
    fitness_activity_id  INT PRIMARY KEY
                         DEFAULT nextval('raw.fitness_activities_seq'),
    major_heading        VARCHAR,
    activity_code        VARCHAR,
    met_value            DOUBLE,
    activity_description VARCHAR,
    _source_file         VARCHAR,
    _imported_datetime  TIMESTAMP
);

-- Nutrition
CREATE TABLE IF NOT EXISTS raw.nutrition (
    nutrition_id    BIGINT PRIMARY KEY
                    DEFAULT nextval('raw.nutrition_seq'),
    product_code    VARCHAR,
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

-- Importing fitness data from json
TRUNCATE TABLE raw.fitness_activities;

INSERT INTO raw.fitness_activities (
    major_heading,
    activity_code,
    met_value,
    activity_description,
    _source_file,
    _imported_datetime
)
SELECT
    "Major Heading"        AS major_heading,
    "Activity Code"        AS activity_code,
    "MET Value"            AS met_value,
    "Activity Description" AS activity_description,
    filename            AS _source_file,
    CURRENT_TIMESTAMP   AS _imported_datetime
FROM read_json(
    '__FITNESS_RAW_GLOB__',
    columns = {
        'Major Heading': 'VARCHAR',
        'Activity Code': 'VARCHAR',
        'MET Value': 'DOUBLE',
        'Activity Description': 'VARCHAR'
    },
    filename = true
);

-- Importing nutrition data from json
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

    COALESCE(energy_kcal_100g, 0.0) AS energy_kcal_100g,
    COALESCE(proteins_100g, 0.0) AS proteins_100g,
    COALESCE(carbohydrates_100g, 0.0) AS carbohydrates_100g,
    COALESCE(fat_100g, 0.0) AS fat_100g,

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
        energy_kcal_100g: 'DOUBLE',
        proteins_100g: 'DOUBLE',
        carbohydrates_100g: 'DOUBLE',
        fat_100g: 'DOUBLE'
    },
    filename = true
);
