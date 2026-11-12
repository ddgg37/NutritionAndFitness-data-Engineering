GET_MEAL_TARGETS = """
    WITH exercise AS (
        SELECT
            ?::DOUBLE AS met_value,
            ?::DOUBLE AS weight_kg,
            ?::DOUBLE AS duration_minutes,
            ?::DOUBLE AS baseline_kcal
    ),
    daily_target AS (
        SELECT
            baseline_kcal
            + GREATEST(met_value - 1.0, 0.0)
            * weight_kg
            * duration_minutes / 60.0
            AS daily_kcal
        FROM exercise
    ),
    meal_distribution(meal_type, calorie_share) AS (
        VALUES
            ('Breakfast', 0.25),
            ('Lunch', 0.35),
            ('Dinner', 0.40)
        )
    SELECT
        meal_type,
        ROUND(daily_kcal * calorie_share, 0) AS target_kcal
    FROM daily_target
    CROSS JOIN meal_distribution
    ORDER BY
        CASE meal_type
            WHEN 'Breakfast' THEN 1
            WHEN 'Lunch' THEN 2
            WHEN 'Dinner' THEN 3
        END
"""