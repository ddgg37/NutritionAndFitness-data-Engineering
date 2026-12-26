CREATE SCHEMA IF NOT EXISTS app;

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