
#-------------------------------------------
#         Meal recommendations
#-------------------------------------------
CREATE_TEMP_TABLE = """
    CREATE TEMP TABLE meal_targets AS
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

GET_ACTIVITY_FITNESS_INFRMATION = """
    SELECT
        l.activity_log_id,
        l.activity_date,
        f.major_heading,
        f.activity_description,
        l.duration_minutes,
        l.weight_kg,
        f.met_value,
        ROUND(
            f.met_value
            * l.weight_kg
            * l.duration_minutes / 60.0,
            1
        ) AS calories_burned
    FROM app.activity_log AS l
    JOIN marts.fitness_activities AS f
        ON l.activity_code = f.activity_code
    WHERE l.activity_date = ?
    ORDER BY l.created_at DESC, l.activity_log_id DESC
"""

CREATE_ACTIVITY = """
    INSERT INTO app.activity_log (                
        activity_code,
        activity_date,
        duration_minutes,
        weight_kg,
        calories_burned
    )
    VALUES (?, ?, ?, ?, ?)
    RETURNING activity_log_id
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

GET_MONTH_ACTIVITIES = """
    SELECT
        COUNT(*) AS total_activities,
        COALESCE(SUM(duration_minutes), 0) AS total_minutes,
        COALESCE(SUM(calories_burned), 0) AS total_calories_burned
    FROM app.activity_log
    WHERE activity_date >= ?
        AND activity_date < ?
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

GET_USER_PROFILE = """
    SELECT
        nick_name,
        sex,
        birth_date,
        height_cm,
        weight_kg
    FROM app.user_profile
    WHERE user_id = ?
"""

CREATE_USER_PROFILE = """
    INSERT INTO app.user_profile (
        user_id,
        nick_name,
        sex,
        birth_date,
        height_cm,
        weight_kg
    )
    VALUES (?, ?, ?, ?, ?, ?)
    ON CONFLICT (user_id)
    DO UPDATE SET
        sex = EXCLUDED.sex,
        nick_name = EXCLUDED.nick_name,
        birth_date = EXCLUDED.birth_date,
        height_cm = EXCLUDED.height_cm,
        weight_kg = EXCLUDED.weight_kg
"""
