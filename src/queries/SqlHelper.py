
#-------------------------------------------
#         Meal recommendations
#-------------------------------------------

#returns the calories needed based on the information provided.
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

###
CREATE_TEMP_MEAL_TARGETS = """
    SELECT * FROM (
        VALUES
            ('Breakfast', ?::DOUBLE),
            ('Lunch', ?::DOUBLE),
            ('Dinner', ?::DOUBLE)
    ) AS t(meal_type, target_kcal)
"""

#This is meal_keywords view
GET_MEAL_KEYWORDS = """
    SELECT meal_type, keyword
    FROM (
        VALUES
            ('Breakfast', 'oats'),
            ('Breakfast', 'cereal'),
            ('Breakfast', 'muesli'),
            ('Breakfast', 'granola'),
            ('Breakfast', 'porridge'),
            ('Breakfast', 'yogurt'),

            ('Lunch', 'sandwich'),
            ('Lunch', 'salad'),
            ('Lunch', 'soup'),
            ('Lunch', 'wrap'),
            ('Lunch', 'pasta'),
            ('Lunch', 'rice'),

            ('Dinner', 'chicken'),
            ('Dinner', 'fish'),
            ('Dinner', 'salmon'),
            ('Dinner', 'beef'),
            ('Dinner', 'lentil'),
            ('Dinner', 'vegetable'),
            ('Dinner', 'potato')
    ) AS k(meal_type, keyword)
"""

#This is matching_products keyword
GET_MATCHING_PRODUCTS = """
    SELECT DISTINCT
        p.meal_type,
        p.product_name,
        p.portion_grams,
        p.portion_kcal,
        p.portion_proteins,
        p.portion_carbohydrates,
        p.portion_fat
    FROM marts.meal_portions p
    WHERE EXISTS (
        SELECT 1
        FROM meal_keywords k
        WHERE k.meal_type = p.meal_type
          AND p.product_name ILIKE '%' || k.keyword || '%'
    )
"""

#Final meal suggestion result combined from matching_products and meal_keywords
GET_RANKED_RECOMMENDATIONS = """
    SELECT
        t.meal_type,
        t.target_kcal,
        p.product_name,
        p.portion_grams,
        p.portion_kcal,
        p.portion_proteins,
        p.portion_carbohydrates,
        p.portion_fat,
        ABS(t.target_kcal - p.portion_kcal) AS calorie_difference
    FROM meal_targets t
    JOIN matching_products p
        ON t.meal_type = p.meal_type
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY t.meal_type
        ORDER BY
            ABS(t.target_kcal - p.portion_kcal),
            p.product_name,
            p.portion_grams
    ) <= 5
    ORDER BY
        CASE t.meal_type
            WHEN 'Breakfast' THEN 1
            WHEN 'Lunch' THEN 2
            WHEN 'Dinner' THEN 3
        END,
        calorie_difference,
        p.product_name,
        p.portion_grams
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

#----------------------------------------
#    Activity calculation
#----------------------------------------

GET_DAILY_CALORIE_TARGET = """
    WITH parameters AS (
        SELECT
            ?::DOUBLE AS activity_factor
    ),
    user_baseline AS (
        SELECT
            user_id,
            CASE
                WHEN sex = 'Male' THEN
                    10 * weight_kg
                    + 6.25 * height_cm
                    - 5 * date_diff('year', birth_date, current_date)
                    + 5

                WHEN sex = 'Female' THEN
                    10 * weight_kg
                    + 6.25 * height_cm
                    - 5 * date_diff('year', birth_date, current_date)
                    - 161
            END AS bmr
        FROM app.user_profile
        WHERE user_id = ?
    ),
    daily_exercise AS (
        SELECT
            COALESCE(
                SUM(
                    GREATEST(met_value - 1.0, 0)
                    * weight_kg
                    * duration_minutes / 60.0
                ),
                0
            ) AS net_exercise_kcal
        FROM app.activity_log
        WHERE activity_date = ?
    )
    SELECT
        ROUND(bmr, 1) AS bmr,
        ROUND(bmr * activity_factor, 1) AS baseline_kcal,
        ROUND(net_exercise_kcal, 1) AS net_exercise_kcal,
        ROUND(
            bmr * activity_factor + net_exercise_kcal,
            1
        ) AS daily_target_kcal
    FROM user_baseline
    CROSS JOIN daily_exercise
    CROSS JOIN parameters;
"""

GET_ALL_ACTIVITIES="""
        SELECT
            activity_code,
            major_heading,
            activity_description,
            met_value
        FROM marts.fitness_activities
        WHERE met_value > 0
        ORDER BY major_heading, activity_description
    """
###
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
###
GET_DAILY_EXERCISE = """
    SELECT
        activity_date,
        SUM(duration_minutes) AS total_minutes,
        SUM(calories_burned) AS total_calories_burned
    FROM app.activity_log
    WHERE activity_date = ?
    GROUP BY activity_date
"""
###
CALCULATE_EXERCISE_CALORIES = """
    SELECT
        ROUND(
            GREATEST(? - 1.0, 0)
            * ?
            * ? / 60.0,
            1
        ) AS additional_exercise_kcal
"""
###
GET_DAILY_ACTIVITY_SUMMARY = """
    SELECT
        activity_date,
        total_activities,
        active_days,
        total_minutes,
        total_calories
    FROM app.daily_activity_summary
    WHERE activity_date = ?;
"""
###
GET_MONTHLY_ACTIVITY_SUMMARY = """
    SELECT
        activity_date,
        total_activities,
        active_days,
        total_minutes,
        total_calories
    FROM app.daily_activity_summary
    WHERE activity_date >= ?
    AND activity_date < ?;
"""

#-------------------------------------
# user profile
#-------------------------------------

GET_USER_BASELINE = """
    WITH user_baseline AS (
        SELECT
            user_id,
            CASE
                WHEN sex = 'Male' THEN
                    10 * weight_kg
                    + 6.25 * height_cm
                    - 5 * date_diff('year', birth_date, current_date)
                    + 5

                WHEN sex = 'Female' THEN
                    10 * weight_kg
                    + 6.25 * height_cm
                    - 5 * date_diff('year', birth_date, current_date)
                    - 161
            END AS bmr
        FROM app.user_profile
        WHERE user_id = ?
    )
    SELECT
        ROUND(bmr, 1) AS bmr,
        ROUND(bmr * ?, 1) AS baseline_kcal
    FROM user_baseline;
"""

