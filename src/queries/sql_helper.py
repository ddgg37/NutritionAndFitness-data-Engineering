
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

DELETE_MEAL_CATEGORY_MAPPING = """
    DELETE FROM staging.meal_category_mapping
"""

GET_MEAL_KEYWORDS = """
    SELECT DISTINCT
        key AS meal_type,
        UNNEST(CAST(value AS VARCHAR[])) AS keyword
    FROM json_each(CAST($meal_categories AS JSON))
"""

INSERT_MEAL_CATEGORY_MAPPING = f"""
    INSERT INTO staging.meal_category_mapping (
        meal_type,
        category        
    )
    SELECT
        meal_type,
        keyword AS category        
    FROM (
        {GET_MEAL_KEYWORDS}
    ) AS k
"""

#This is matching_products keyword
GET_MATCHING_PRODUCTS = """
    SELECT DISTINCT
        p.meal_type,
        p.product_name,
        p.product_code,
        p.food_group,
        p.portion_grams,
        p.portion_kcal,
        p.portion_proteins,
        p.portion_carbohydrates,
        p.portion_fat
    FROM marts.meal_portions p
    WHERE EXISTS (
        SELECT 1
        FROM staging.meal_category_mapping k
        WHERE k.meal_type = p.meal_type
          AND p.product_name ILIKE '%' || k.category || '%'
    )
"""

#Final meal suggestion result combined from matching_products and meal_category_mapping
GET_RANKED_RECOMMENDATIONS = """
    WITH ranked_products AS (
        SELECT
            t.meal_type,            
            p.product_name,
            p.product_code,
            p.food_group,
            p.portion_grams,            
            p.portion_proteins,
            p.portion_carbohydrates, 
            p.portion_fat,
            p.portion_kcal,
            t.target_kcal,            
            ABS(t.target_kcal - p.portion_kcal)
                AS calorie_difference
        FROM meal_targets t
        JOIN matching_products p
            ON t.meal_type = p.meal_type
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY
                t.meal_type,
                p.product_code
            ORDER BY
                ABS(t.target_kcal - p.portion_kcal),
                p.portion_grams
        ) = 1
    ),

    ranked_food_groups AS (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY meal_type, food_group
                ORDER BY
                    calorie_difference,
                    product_name,
                    product_code
            ) AS food_group_rank
        FROM ranked_products
    ),

    filtered_food_groups AS (
        SELECT *
        FROM ranked_food_groups
        WHERE food_group_rank <= $max_products_per_food_group
    )

    SELECT *
    FROM filtered_food_groups
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY meal_type
        ORDER BY
            food_group_rank,
            calorie_difference,
            product_name,
            product_code
    ) <= $max_products_per_meal

    ORDER BY
        CASE meal_type
            WHEN 'Breakfast' THEN 1
            WHEN 'Lunch' THEN 2
            WHEN 'Dinner' THEN 3
        END,
        food_group_rank,
        calorie_difference,
        product_name
"""

GET_ACTIVITY_FITNESS_INFORMATION = """
    SELECT
        l.user_id,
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
        user_id,
        activity_code,
        activity_date,
        duration_minutes,
        weight_kg,
        calories_burned
    )
    VALUES (?, ?, ?, ?, ?, ?)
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

GET_MONTHLY_FOOD_INTAKE = """
    SELECT
        food_date,
        total_products,
        total_meals,
        total_grams,
        total_calories

    FROM app.daily_food_summary

    WHERE user_id = $user_id
      AND food_date >= $first_day
      AND food_date < $last_day

    ORDER BY food_date
"""
#GET_MONTH_ACTIVITIES = """
#    SELECT
#        COUNT(*) AS total_activities,
#        COALESCE(SUM(duration_minutes), 0) AS total_minutes,
#        COALESCE(SUM(calories_burned), 0) AS total_calories_burned
#    FROM app.activity_log
#    WHERE activity_date >= ?
#        AND activity_date < ?
#"""


# user profile minimum body activity calories calculation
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

INSERT_FOOD_LOG = """
    INSERT INTO app.food_log (
        user_id,
        food_date,
        meal_type,
        product_code,
        portion_grams
    )
    VALUES (?, ?, ?, ?, ?)

    ON CONFLICT (
        user_id,
        food_date,
        meal_type,
        product_code
    )
    DO NOTHING
"""

'''GET_MONTHLY_ENERGY_BALANCE = """
    SELECT
        log_date,
        activity_description,
        total_activities,
        meal_type,
        energy_burned,
        energy_intake,
        energy_difference,
        energy_status

    FROM app.daily_energy_balance

    WHERE user_id = $user_id

      AND DATE_TRUNC('month', log_date) =
          DATE_TRUNC(
              'month',
              CAST($selected_date AS DATE)
          )

    ORDER BY log_date
"""
'''

GET_MONTHLY_ENERGY_BALANCE = """
    SELECT
        log_date,
        activity_description,
        total_activities,
        total_minutes,
        meal_type,
        breakfast,
        lunch,
        dinner,
        energy_burned,
        energy_intake,
        energy_difference,
        energy_status

    FROM app.daily_energy_balance

    WHERE user_id = $user_id
      AND DATE_TRUNC('month', log_date) =
          DATE_TRUNC('month', CAST($selected_date AS DATE))

    ORDER BY log_date
"""