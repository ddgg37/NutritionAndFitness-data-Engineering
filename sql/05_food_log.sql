CREATE SCHEMA IF NOT EXISTS app;

CREATE SEQUENCE IF NOT EXISTS app.food_log_id_seq
    START 1;

CREATE TABLE IF NOT EXISTS app.food_log (
    food_log_id BIGINT PRIMARY KEY
        DEFAULT nextval('app.food_log_id_seq'),

    user_id INTEGER NOT NULL,
    food_date DATE NOT NULL,

    product_code VARCHAR,
    product_name VARCHAR NOT NULL,

    portion_grams DOUBLE NOT NULL,
    calories_consumed DOUBLE NOT NULL,

    proteins DOUBLE,
    carbohydrates DOUBLE,
    fat DOUBLE,

    meal_type VARCHAR,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (portion_grams > 0),
    CHECK (calories_consumed >= 0)
);