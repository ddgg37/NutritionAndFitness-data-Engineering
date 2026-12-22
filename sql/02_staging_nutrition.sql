CREATE SCHEMA IF NOT EXISTS staging;

-- ==========================================
-- SILVER: Nutrition 
-- ==========================================

CREATE OR REPLACE TABLE staging.nutrition AS
SELECT
    nutrition_id,
    TRIM(product_code) AS product_code,
    TRIM(product_name) AS product_name,
    TRIM(brands) AS brands,
    TRIM(categories) AS categories,
    TRIM(quantity) AS quantity,
    TRIM(serving_size) AS serving_size,
    TRIM(countries) AS countries,

    energy_kcal_100g,
    proteins_100g,
    carbohydrates_100g,
    fat_100g,

    _source_file,
    _imported_datetime

FROM raw.nutrition

WHERE product_code IS NOT NULL
  AND TRIM(product_code) <> ''

  AND product_name IS NOT NULL
  AND TRIM(product_name) <> ''

  AND energy_kcal_100g >= 0

  AND (
      proteins_100g IS NULL
      OR proteins_100g >= 0
  )

  AND (
      carbohydrates_100g IS NULL
      OR carbohydrates_100g >= 0
  )

  AND (
      fat_100g IS NULL
      OR fat_100g >= 0
  );


-- Classify food categories into breakfast, lunch and dinner 
CREATE OR REPLACE TABLE staging.meal_category_mapping (
    category VARCHAR NOT NULL,
    meal_type VARCHAR NOT NULL,
    PRIMARY KEY (category, meal_type)
);