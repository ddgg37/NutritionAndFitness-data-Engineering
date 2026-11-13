
GET_ACTIVITIES="""
        SELECT
            activity_code,
            major_heading,
            activity_description,
            met_value
        FROM marts.fitness_activities
        WHERE met_value > 0
        ORDER BY major_heading, activity_description
    """

GET_FOOD_NUTRITION = """
    SELECT
        product_code,
        product_name,
        energy_kcal_100g,
        proteins_100g,
        carbohydrates_100g,
        fat_100g
    FROM marts.nutrition
    WHERE energy_kcal_100g > 0
    ORDER BY product_name
"""

GET_DAILY_EXERCISE = """
    SELECT
        activity_date,
        SUM(duration_minutes) AS total_minutes,
        SUM(calories_burned) AS total_calories_burned
    FROM app.activity_log
    WHERE activity_date = ?
    GROUP BY activity_date
"""

GET_MEAL_CANDIDATES = """
    SELECT
        product_code,
        product_name,
        meal_type,
        energy_kcal_100g,
        proteins_100g,
        carbohydrates_100g,
        fat_100g
    FROM marts.meal_candidates
    WHERE meal_type = ?
    ORDER BY energy_kcal_100g
"""

GENERATE_MEAL = """WITH exercise AS (
    SELECT
        2200.0 AS baseline_kcal,
        450.0 AS additional_exercise_kcal
    ),
    daily_target AS (
        SELECT
            baseline_kcal + additional_exercise_kcal AS target_kcal
        FROM exercise
    ),
    meal_distribution AS (
        SELECT 'Breakfast' AS meal_type, 0.25 AS share
        UNION ALL SELECT 'Lunch', 0.35
        UNION ALL SELECT 'Dinner', 0.40
    )
    SELECT
        m.meal_type,
        ROUND(d.target_kcal * m.share, 0) AS meal_target_kcal
    FROM daily_target d
    CROSS JOIN meal_distribution m;
"""

CALCULATE_EXERCISE_CALORIES = """
    SELECT
        ROUND(
            GREATEST(? - 1.0, 0)
            * ?
            * ? / 60.0,
            1
        ) AS additional_exercise_kcal
"""

