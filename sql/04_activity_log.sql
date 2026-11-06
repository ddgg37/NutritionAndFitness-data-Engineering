CREATE SCHEMA IF NOT EXISTS app;

-- we have to generate a new id number, activity_log_id, automatically for each new record
CREATE SEQUENCE IF NOT EXISTS app.activity_log_seq
START 1;

CREATE TABLE IF NOT EXISTS app.activity_log (
    activity_log_id BIGINT PRIMARY KEY
        DEFAULT nextval('app.activity_log_seq'),

    activity_code VARCHAR NOT NULL,

    activity_date DATE NOT NULL,

    --activity_description VARCHAR NOT NULL,

    duration_minutes INTEGER NOT NULL
        CHECK (duration_minutes > 0),

    weight_kg DOUBLE NOT NULL
        CHECK (weight_kg > 0),

    calories_burned DOUBLE NOT NULL
        CHECK (calories_burned >= 0),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);