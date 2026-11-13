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

GET_MEAL_RECOMMENDATIONS = """
    WITH meal_targets(meal_type, target_kcal) AS (
        VALUES
            ('Breakfast', ?),
            ('Lunch', ?),
            ('Dinner', ?)
    ),
    ranked AS (
        SELECT
            t.meal_type,
            t.target_kcal,
            p.product_name,
            p.portion_grams,
            p.portion_kcal,
            p.portion_proteins,
            p.portion_carbohydrates,
            p.portion_fat,

            ABS(t.target_kcal - p.portion_kcal)
                AS calorie_difference,

            ROW_NUMBER() OVER (
                PARTITION BY t.meal_type
                ORDER BY
                    ABS(t.target_kcal - p.portion_kcal),
                    p.product_name,
                    p.portion_grams
            ) AS ranking

        FROM meal_targets t
        JOIN marts.meal_portions p
            ON t.meal_type = p.meal_type
    )
    SELECT
        meal_type,
        target_kcal,
        product_name,
        portion_grams,
        portion_kcal,
        portion_proteins,
        portion_carbohydrates,
        portion_fat,
        calorie_difference
    FROM ranked
    WHERE ranking <= 5
    ORDER BY
        CASE meal_type
            WHEN 'Breakfast' THEN 1
            WHEN 'Lunch' THEN 2
            WHEN 'Dinner' THEN 3
        END,
        ranking
"""
