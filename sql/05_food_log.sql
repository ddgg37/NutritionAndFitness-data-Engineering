CREATE SCHEMA IF NOT EXISTS app;

-- register meals
CREATE SEQUENCE IF NOT EXISTS app.food_log_id_seq
START 1;

CREATE TABLE IF NOT EXISTS app.food_log (

    food_log_id BIGINT PRIMARY KEY
        DEFAULT nextval('app.food_log_id_seq'),

    user_id INTEGER NOT NULL,

    food_date DATE NOT NULL,

    meal_type VARCHAR NOT NULL
        CHECK (
            meal_type IN ('Breakfast', 'Lunch', 'Dinner')
        ),

    product_code VARCHAR NOT NULL,

    portion_grams DOUBLE NOT NULL
        CHECK (portion_grams > 0),

    FOREIGN KEY (user_id)
        REFERENCES app.user_profile(user_id),

    UNIQUE (
        user_id,
        food_date,
        meal_type,
        product_code
    )
);

-- View regarding food details by date
CREATE OR REPLACE VIEW app.daily_food_summary AS

SELECT
    f.user_id,

    f.food_date,

    COUNT(*) AS total_products,

    COUNT(DISTINCT f.meal_type) AS total_meals,

    ROUND(SUM(f.portion_grams), 1) AS total_grams,

    CASE
        WHEN COUNT(p.portion_kcal) = COUNT(*)
            THEN ROUND(SUM(p.portion_kcal), 1)
        ELSE NULL
    END AS total_calories

FROM app.food_log f

LEFT JOIN marts.meal_portions p
    ON f.product_code = p.product_code
    AND f.meal_type = p.meal_type
    AND f.portion_grams = p.portion_grams

GROUP BY
    f.user_id,
    f.food_date;