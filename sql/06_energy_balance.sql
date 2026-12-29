CREATE OR REPLACE VIEW app.daily_energy_balance AS

-- Activities added by user and getting some details from marts 
WITH daily_activities AS (
    SELECT
        l.user_id,
        l.activity_date AS log_date,
        STRING_AGG(
            CONCAT(fi.activity_description,' (', l.duration_minutes, ' min, MET ', CAST(fi.met_value AS VARCHAR), ')'), ', '            
        ) AS activity_description,
        COUNT(*) AS total_activities,
        SUM(l.duration_minutes) AS total_minutes,
        SUM(l.calories_burned) AS energy_burned

    FROM app.activity_log AS l

    LEFT JOIN marts.fitness_activities AS fi
        ON l.activity_code = fi.activity_code

    GROUP BY
        l.user_id,
        l.activity_date
),

-- to get the nutrition details
daily_food AS (
    SELECT
        f.user_id,
        f.food_date AS log_date,
        STRING_AGG(
            DISTINCT f.meal_type, ', '
        ) AS meal_type,

        STRING_AGG(
            CONCAT(p.product_name, ' (', f.portion_grams, ' g)'), ', '
        ) FILTER (
            WHERE f.meal_type = 'Breakfast' -- duckdb allows to filter string_agg result
        ) AS breakfast,

        STRING_AGG(
            CONCAT(p.product_name, ' (', f.portion_grams, ' g)'), ', '
        ) FILTER (
            WHERE f.meal_type = 'Lunch' -- duckdb allows to filter string_agg result
        ) AS lunch,

        STRING_AGG(
            CONCAT(p.product_name, ' (', f.portion_grams, ' g)'), ', '
        ) FILTER (
            WHERE f.meal_type = 'Dinner' -- duckdb allows to filter string_agg result
        ) AS dinner,

        CASE
            WHEN COUNT(p.portion_kcal) = COUNT(*)
                THEN SUM(p.portion_kcal)
            ELSE NULL
        END AS energy_intake

    FROM app.food_log AS f

    LEFT JOIN marts.meal_portions AS p
        ON f.product_code = p.product_code
        AND f.meal_type = p.meal_type
        AND f.portion_grams = p.portion_grams

    GROUP BY
        f.user_id,
        f.food_date
)

-- combination of nutrition and activities
SELECT
    a.user_id AS user_id,
    a.log_date AS log_date,
    a.activity_description,
    a.total_activities AS total_activities,
    a.total_minutes AS total_minutes,

    f.meal_type,
    f.breakfast,
    f.lunch,
    f.dinner,

    ROUND(a.energy_burned, 2) AS energy_burned,
    ROUND(f.energy_intake, 2) AS energy_intake,
    ROUND(f.energy_intake - a.energy_burned,2) AS energy_difference,

    CASE
        WHEN energy_difference IS NULL
            THEN 'Insufficient data'
        WHEN energy_difference > 500
            THEN 'High extra burned energy'
        WHEN energy_difference >= 0
            THEN 'Moderate extra burned energy'
        WHEN energy_difference >= -500
            THEN 'Moderate energy intake deficit'
        ELSE 'High energy intake deficit'
    END AS energy_status  -- translation of energy difference in words

FROM daily_activities AS a

FULL OUTER JOIN daily_food AS f
    ON a.user_id = f.user_id
    AND a.log_date = f.log_date;