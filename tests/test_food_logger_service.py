from datetime import date
from config.settings import PROJECT_ROOT
from src.services.food_logger_service import (
    save_meal_products_service
)

import duckdb

def test_save_meal_products_service(tmp_path):

    db_path = tmp_path / "test_nutrition.duckdb"
    food_date = date(2026, 12, 25)
    user_id = 1

    #Initialise the database
    with duckdb.connect(str(db_path)) as conn:

        #Create a user table with one column
        conn.execute("""
            CREATE SCHEMA IF NOT EXISTS app;

            CREATE TABLE app.user_profile (
                user_id INTEGER PRIMARY KEY
            );

            INSERT INTO app.user_profile VALUES (1);
        """)

        #Import food log sql 
        sql_path = PROJECT_ROOT / "sql/05_food_log.sql"

        conn.execute(
            sql_path.read_text(encoding="utf-8")
        )

    records = [
        (user_id, food_date, "Breakfast", "12345"),
        (user_id, food_date, "Lunch", "67890"),
        (user_id, food_date, "Dinner", "45678")
    ]

    save_meal_products_service(db_path, records)
    
    #Verify the database records
    with duckdb.connect(str(db_path)) as conn:

        result = conn.execute("""
            SELECT COUNT(*)
            FROM app.food_log
        """).fetchone()[0]

    assert result == 3