CREATE OR REPLACE VIEW app.daily_energy_balance AS

WITH daily_activities AS (
    SELECT
        l.user_id,
        l.activity_date AS log_date,

        STRING_AGG(
            CONCAT(
                COALESCE(fi.activity_description, l.activity_code),
                ' (',
                l.duration_minutes,
                ' min, MET ',
                COALESCE(CAST(fi.met_value AS VARCHAR), 'N/A'),
                ')'
            ),
            ', '
            ORDER BY l.activity_log_id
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

daily_food AS (
    SELECT
        f.user_id,
        f.food_date AS log_date,

        STRING_AGG(
            DISTINCT f.meal_type, ', '
        ) AS meal_type,

        STRING_AGG(
            CONCAT(
                COALESCE(p.product_name, f.product_code),
                ' (', f.portion_grams, ' g)'
            ),
            ', '
            ORDER BY f.food_log_id
        ) FILTER (
            WHERE f.meal_type = 'Breakfast'
        ) AS breakfast,

        STRING_AGG(
            CONCAT(
                COALESCE(p.product_name, f.product_code),
                ' (', f.portion_grams, ' g)'
            ),
            ', '
            ORDER BY f.food_log_id
        ) FILTER (
            WHERE f.meal_type = 'Lunch'
        ) AS lunch,

        STRING_AGG(
            CONCAT(
                COALESCE(p.product_name, f.product_code),
                ' (', f.portion_grams, ' g)'
            ),
            ', '
            ORDER BY f.food_log_id
        ) FILTER (
            WHERE f.meal_type = 'Dinner'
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

SELECT
    COALESCE(a.user_id, f.user_id) AS user_id,
    COALESCE(a.log_date, f.log_date) AS log_date,

    a.activity_description,
    COALESCE(a.total_activities, 0) AS total_activities,
    COALESCE(a.total_minutes, 0) AS total_minutes,

    f.meal_type,
    f.breakfast,
    f.lunch,
    f.dinner,

    ROUND(COALESCE(a.energy_burned, 0), 2) AS energy_burned,
    ROUND(f.energy_intake, 2) AS energy_intake,

    ROUND(
        f.energy_intake - COALESCE(a.energy_burned, 0),
        2
    ) AS energy_difference,

    CASE
        WHEN energy_difference IS NULL
            THEN 'Insufficient food data'
        WHEN energy_difference > 500
            THEN 'High extra energy'
        WHEN energy_difference >= 0
            THEN 'Moderate extra energy'
        WHEN energy_difference >= -500
            THEN 'Moderate energy deficit'
        ELSE 'High energy deficit'
    END AS energy_status

FROM daily_activities AS a

FULL OUTER JOIN daily_food AS f
    ON a.user_id = f.user_id
    AND a.log_date = f.log_date;