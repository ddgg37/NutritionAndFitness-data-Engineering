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
-- GOLD 2: Fitness activities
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