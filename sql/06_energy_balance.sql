CREATE OR REPLACE VIEW app.daily_energy_balance AS

WITH daily_food AS (
    SELECT
        user_id,
        food_date AS log_date,
        SUM(calories_consumed) AS calories_consumed,
        SUM(proteins) AS total_proteins,
        SUM(carbohydrates) AS total_carbohydrates,
        SUM(fat) AS total_fat
    FROM app.food_log
    GROUP BY user_id, food_date
),

daily_exercise AS (
    SELECT
        user_id,
        activity_date AS log_date,
        SUM(calories_burned) AS exercise_calories
    FROM app.activity_log
    GROUP BY user_id, activity_date
)

SELECT
    COALESCE(f.user_id, e.user_id) AS user_id,
    COALESCE(f.log_date, e.log_date) AS log_date,

    COALESCE(f.calories_consumed, 0) AS calories_consumed,
    COALESCE(e.exercise_calories, 0) AS exercise_calories,

    COALESCE(f.total_proteins, 0) AS total_proteins,
    COALESCE(f.total_carbohydrates, 0) AS total_carbohydrates,
    COALESCE(f.total_fat, 0) AS total_fat,

    COALESCE(f.calories_consumed, 0)
        - COALESCE(e.exercise_calories, 0)
        AS calories_after_exercise

FROM daily_food f
FULL OUTER JOIN daily_exercise e
    ON f.user_id = e.user_id
   AND f.log_date = e.log_date;