CREATE SCHEMA IF NOT EXISTS app;

-- we have to generate a new id number, activity_log_id, automatically for each new record
CREATE SEQUENCE IF NOT EXISTS app.activity_log_seq
START 1;

-- We record all the information introduced by user
CREATE TABLE IF NOT EXISTS app.activity_log (
    activity_log_id BIGINT PRIMARY KEY
        DEFAULT nextval('app.activity_log_seq'),

    user_id INTEGER NOT NULL,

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

CREATE SEQUENCE IF NOT EXISTS app.user_profile_id_seq
START 1;

CREATE TABLE IF NOT EXISTS app.user_profile (
    user_id INTEGER PRIMARY KEY
        DEFAULT nextval('app.user_profile_id_seq'),
    nick_name VARCHAR,
    sex VARCHAR,
    birth_date DATE,
    height_cm DOUBLE,
    weight_kg DOUBLE,
    activity_level VARCHAR
);


-- This is a summary information that will run when loading each day
DROP VIEW IF EXISTS app.daily_activity_summary;

CREATE VIEW app.daily_activity_summary AS
SELECT
    activity_date,
    COUNT(*) AS total_activities,
    COUNT(DISTINCT activity_date) AS active_days,
    SUM(duration_minutes) AS total_minutes,
    ROUND(SUM(calories_burned), 1) AS total_calories
FROM app.activity_log
GROUP BY activity_date;

-- ==========================================
-- GOLD 5: VIEW - Daily exercise 
-- ==========================================

CREATE OR REPLACE VIEW marts.daily_exercise AS
SELECT
    activity_date,
    COUNT(*) AS total_activities,
    COALESCE(SUM(duration_minutes), 0) AS total_minutes,
    ROUND(
        COALESCE(SUM(calories_burned), 0),
        1
    ) AS total_calories_burned
FROM app.activity_log
GROUP BY activity_date;

