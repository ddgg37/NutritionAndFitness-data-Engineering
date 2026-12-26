CREATE OR REPLACE VIEW app.daily_energy_balance AS

WITH daily_activities AS (

    SELECT
        l.user_id,
        l.activity_date AS log_date,
        fi.activity_description AS activity_description,
        COUNT(*) AS total_activities,
        SUM(l.calories_burned) AS energy_burned

    FROM app.activity_log AS l
    JOIN marts.fitness_activities AS fi
        ON l.activity_code = fi.activity_code
    GROUP BY
        user_id,
        activity_date,
        activity_description
),

daily_food AS (

    SELECT
        f.user_id,
        f.food_date AS log_date,
        CONCAT_WS(
            ', ',
            CASE WHEN COUNT_IF(f.meal_type = 'Breakfast') > 0 THEN 'Breakfast' END,
            CASE WHEN COUNT_IF(f.meal_type = 'Lunch') > 0 THEN 'Lunch' END,
            CASE WHEN COUNT_IF(f.meal_type = 'Dinner') > 0 THEN 'Dinner' END
        ) AS meal_type,
        CASE
            WHEN COUNT(p.portion_kcal) = COUNT(*) THEN SUM(p.portion_kcal)
            ELSE NULL
        END AS energy_intake

    FROM app.food_log f

    LEFT JOIN marts.meal_portions p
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

    meal_type,

    ROUND(COALESCE(a.energy_burned, 0), 2) AS energy_burned,

    ROUND(f.energy_intake, 2) AS energy_intake,

    ROUND(
        f.energy_intake -
        COALESCE(a.energy_burned, 0),
        2
    ) AS energy_difference,
    CASE
        WHEN energy_difference IS NULL THEN 'Insufficient food data'

        WHEN energy_difference > 500 THEN 'High energy intake'

        WHEN energy_difference >= 0 THEN 'Moderate energy intake'

        WHEN energy_difference >= -500 THEN 'Moderate energy burned'

        ELSE 'High energy burned'
    END AS energy_status
    

FROM daily_activities a

FULL OUTER JOIN daily_food f
    ON a.user_id = f.user_id
    AND a.log_date = f.log_date;