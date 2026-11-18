CREATE SCHEMA IF NOT EXISTS marts;

-- ==========================================
-- GOLD 1: Nutrition products
-- ==========================================

CREATE OR REPLACE TABLE marts.nutrition AS
SELECT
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


-- ==========================================
-- GOLD 2: To show all fitness activities in App
-- ==========================================

CREATE OR REPLACE TABLE marts.fitness_activities AS
SELECT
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


-- ==========================================
-- GOLD 3: Fitness summary by category
-- ==========================================

CREATE OR REPLACE TABLE marts.fitness_summary AS
SELECT
    major_heading,

    COUNT(*) AS total_activities,

    ROUND(AVG(met_value), 2) AS average_met,

    ROUND(MIN(met_value), 2) AS minimum_met,

    ROUND(MAX(met_value), 2) AS maximum_met

FROM marts.fitness_activities

GROUP BY major_heading;

-- ==========================================
-- GOLD 4: VIEW - Food products and nutritional information view
-- ==========================================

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

-- ==========================================
-- GOLD 6: Classify food categories into breakfast, lunch and dinner 
-- ==========================================

CREATE OR REPLACE TABLE marts.meal_category_mapping AS
SELECT * 
FROM (
    VALUES
        -- Breakfast
        ('breakfast-cereals', 'Breakfast'),
        ('porridges', 'Breakfast'),
        ('yogurts', 'Breakfast'),

        -- Lunch
        ('sandwiches', 'Lunch'),
        ('salads', 'Lunch'),
        ('soups', 'Lunch'),

        -- Dinner
        ('prepared-meals', 'Dinner'),
        ('prepared-meals-and-dishes', 'Dinner'),
        ('ready-meals', 'Dinner'),
        ('pasta-dishes', 'Dinner'),
        ('rice-dishes', 'Dinner'),
        ('meat-dishes', 'Dinner'),
        ('fish-dishes', 'Dinner'),
        ('vegetable-dishes', 'Dinner'),
        ('chicken-dishes', 'Dinner'),
        ('pizzas', 'Dinner'),
        ('lasagnes', 'Dinner'),
        ('curries', 'Dinner'),
        ('soups', 'Dinner')
) AS mapping(category, meal_type);


-- ==========================================
-- GOLD 7: 	Identify products suitable for each meal
-- ==========================================

CREATE OR REPLACE VIEW marts.meal_candidates AS
SELECT DISTINCT
    n.product_code,
    n.product_name,
    m.meal_type,
    n.energy_kcal_100g,
    n.proteins_100g,
    n.carbohydrates_100g,
    n.fat_100g
FROM staging.nutrition n
JOIN marts.meal_category_mapping m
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
  AND n.product_name IS NOT NULL;

-- ==========================================
-- GOLD 9: Meal portions for meal recommendations
-- ==========================================

CREATE OR REPLACE VIEW marts.meal_portions AS
SELECT
    m.product_code,
    m.product_name,
    m.meal_type,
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

-- ==========================================
-- GOLD 8: Meal templates with ingredients
-- ==========================================

-- CREATE TABLE IF NOT EXISTS marts.meal_templates (
--     meal_id INTEGER PRIMARY KEY,
--     meal_name VARCHAR,
--     meal_type VARCHAR
-- );

-- CREATE TABLE IF NOT EXISTS marts.meal_ingredients (
--     meal_id INTEGER,
--     product_code VARCHAR,
--     quantity_grams DOUBLE
-- );

-- ==========================================
-- GOLD 8: Calculate nutritional value 
-- ==========================================

-- CREATE OR REPLACE VIEW marts.meal_nutrition AS
-- SELECT
--     m.meal_id,
--     m.meal_name,
--     m.meal_type,

--     ROUND(
--         SUM(
--             f.energy_kcal_100g
--             * i.quantity_grams / 100.0
--         ), 1
--     ) AS total_kcal,

--     ROUND(
--         SUM(
--             f.proteins_100g
--             * i.quantity_grams / 100.0
--         ), 1
--     ) AS total_protein_g

-- FROM marts.meal_templates m
-- JOIN marts.meal_ingredients i
--     ON m.meal_id = i.meal_id
-- JOIN marts.food_nutrition f
--     ON i.product_code = f.product_code

-- GROUP BY
--     m.meal_id,
--     m.meal_name,
--     m.meal_type;

    