CREATE OR REPLACE VIEW app.weekly_energy_balance AS

WITH daily AS (
    SELECT
        user_id,
        log_date,
        calories_consumed,
        exercise_calories,
        calories_after_exercise,

        DATE_TRUNC('week', log_date)::DATE
            AS week_start

    FROM app.daily_energy_balance
),

weekly AS (
    SELECT
        user_id,
        week_start,

        COUNT(*) AS recorded_days,

        SUM(calories_consumed)
            AS weekly_calories_consumed,

        SUM(exercise_calories)
            AS weekly_exercise_calories,

        SUM(calories_after_exercise)
            AS weekly_calories_after_exercise,

        ROUND(AVG(calories_consumed), 1)
            AS avg_daily_calories_consumed,

        ROUND(AVG(exercise_calories), 1)
            AS avg_daily_exercise_calories

    FROM daily
    GROUP BY user_id, week_start
)

SELECT
    *,

    LAG(weekly_calories_after_exercise)
        OVER (
            PARTITION BY user_id
            ORDER BY week_start
        ) AS previous_week_calories,

    weekly_calories_after_exercise
        - LAG(weekly_calories_after_exercise)
            OVER (
                PARTITION BY user_id
                ORDER BY week_start
            ) AS difference_from_previous_week

FROM weekly;