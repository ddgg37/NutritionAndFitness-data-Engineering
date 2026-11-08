CREATE SCHEMA IF NOT EXISTS staging;

-- ==========================================
-- SILVER: Nutrition 
-- ==========================================

CREATE OR REPLACE TABLE staging.nutrition AS
SELECT
    TRIM(product_code) AS product_code,
    TRIM(product_name) AS product_name,
    TRIM(brands) AS brands,
    TRIM(categories) AS categories,
    TRIM(quantity) AS quantity,
    TRIM(serving_size) AS serving_size,
    TRIM(countries) AS countries,

    TRY_CAST(energy_kcal_100g AS DOUBLE) AS energy_kcal_100g,
    TRY_CAST(proteins_100g AS DOUBLE) AS proteins_100g,
    TRY_CAST(carbohydrates_100g AS DOUBLE) AS carbohydrates_100g,
    TRY_CAST(fat_100g AS DOUBLE) AS fat_100g

FROM raw.nutrition

WHERE product_code IS NOT NULL
  AND TRIM(product_code) <> ''

  AND product_name IS NOT NULL
  AND TRIM(product_name) <> ''

  AND TRY_CAST(energy_kcal_100g AS DOUBLE) >= 0

  AND (
      TRY_CAST(proteins_100g AS DOUBLE) IS NULL
      OR TRY_CAST(proteins_100g AS DOUBLE) >= 0
  )

  AND (
      TRY_CAST(carbohydrates_100g AS DOUBLE) IS NULL
      OR TRY_CAST(carbohydrates_100g AS DOUBLE) >= 0
  )

  AND (
      TRY_CAST(fat_100g AS DOUBLE) IS NULL
      OR TRY_CAST(fat_100g AS DOUBLE) >= 0
  );
