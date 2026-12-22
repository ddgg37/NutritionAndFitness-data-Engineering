CREATE SCHEMA IF NOT EXISTS marts;

-- Nutrition products
CREATE OR REPLACE TABLE marts.nutrition AS
SELECT
    nutrition_id,
    product_code,
    product_name,
    brands,
    categories,

    ROUND(energy_kcal_100g, 2) AS calories_per_100g,
    ROUND(proteins_100g, 2) AS proteins_per_100g,
    ROUND(carbohydrates_100g, 2) AS carbohydrates_per_100g,
    ROUND(fat_100g, 2) AS fat_per_100g,

    CASE
        WHEN energy_kcal_100g < 100 THEN 'Low calorie'
        WHEN energy_kcal_100g < 300 THEN 'Medium calorie'
        ELSE 'High calorie'
    END AS calorie_category

FROM staging.nutrition;

-- To show all fitness activities in App
CREATE OR REPLACE TABLE marts.fitness_activities AS
SELECT
    fitness_activity_id,
    activity_code,
    major_heading,
    activity_description,
    ROUND(met_value, 2) AS met_value,

    CASE
        WHEN met_value < 3 THEN 'Low'
        WHEN met_value < 6 THEN 'Moderate'
        ELSE 'High'
    END AS intensity_level

FROM staging.fitness_activities;

-- Fitness summary by category
CREATE OR REPLACE TABLE marts.fitness_summary AS
SELECT
    major_heading,

    COUNT(*) AS total_activities,

    ROUND(AVG(met_value), 2) AS average_met,

    ROUND(MIN(met_value), 2) AS minimum_met,

    ROUND(MAX(met_value), 2) AS maximum_met

FROM marts.fitness_activities

GROUP BY major_heading;


-- Food products and nutritional information view
CREATE OR REPLACE VIEW marts.food_nutrition AS
SELECT
    product_code,
    product_name,
    categories,
    energy_kcal_100g,
    proteins_100g,
    carbohydrates_100g,
    fat_100g
FROM staging.nutrition
WHERE product_code IS NOT NULL
  AND product_name IS NOT NULL
  AND TRIM(product_name) <> ''
  AND energy_kcal_100g > 0;


-- Identify products suitable for each meal
CREATE OR REPLACE VIEW marts.meal_candidates AS
SELECT
    n.product_code,
    n.product_name,
    m.meal_type,
    m.category AS food_group,
    n.energy_kcal_100g,
    n.proteins_100g,
    n.carbohydrates_100g,
    n.fat_100g
FROM staging.nutrition n
JOIN staging.meal_category_mapping m
    ON list_contains(
        list_transform(
            string_split(
                lower(n.categories),
                ','
            ),
            x -> regexp_replace(
                trim(x),
                '^[a-z]{2}:',
                ''
            )
        ),
        lower(m.category)
    )
WHERE n.energy_kcal_100g > 0
  AND n.product_name IS NOT NULL
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY
        n.product_code,
        m.meal_type
    ORDER BY
        m.category
) = 1;


-- Meal portions for meal recommendations
CREATE OR REPLACE VIEW marts.meal_portions AS
SELECT
    m.product_code,
    m.product_name,
    m.meal_type,
    m.food_group,
    p.portion_grams,

    ROUND(
        m.energy_kcal_100g * p.portion_grams / 100.0,
        1
    ) AS portion_kcal,

    ROUND(
        m.proteins_100g * p.portion_grams / 100.0,
        1
    ) AS portion_proteins,

    ROUND(
        m.carbohydrates_100g * p.portion_grams / 100.0,
        1
    ) AS portion_carbohydrates,

    ROUND(
        m.fat_100g * p.portion_grams / 100.0,
        1
    ) AS portion_fat

FROM marts.meal_candidates m
CROSS JOIN generate_series(50, 1000, 50) AS p(portion_grams);
