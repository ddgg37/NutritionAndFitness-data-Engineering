import pytest
import duckdb
from datetime import date

from src.services.food_logger_service import (
    add_food_entry,
    get_daily_food_entries,
    delete_food_entry
)


@pytest.fixture
def food_db_connection():

    conn = duckdb.connect(":memory:")

    try:
        conn.execute("CREATE SCHEMA app;")
        conn.execute("CREATE SCHEMA marts;")

        # Create the food log table
        conn.execute("""
            CREATE SEQUENCE app.food_log_id_seq START 1;

            CREATE TABLE app.food_log (
                food_log_id BIGINT PRIMARY KEY
                    DEFAULT nextval('app.food_log_id_seq'),
                user_id INTEGER,
                food_date DATE,
                product_code VARCHAR,
                product_name VARCHAR,
                portion_grams DOUBLE,
                calories_consumed DOUBLE,
                proteins DOUBLE,
                carbohydrates DOUBLE,
                fat DOUBLE,
                meal_type VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Minimal Gold nutrition dataset
        conn.execute("""
            CREATE TABLE marts.nutrition (
                product_code VARCHAR,
                product_name VARCHAR,
                energy_kcal_100g DOUBLE,
                proteins_100g DOUBLE,
                carbohydrates_100g DOUBLE,
                fat_100g DOUBLE
            );
        """)

        conn.execute("""
            INSERT INTO marts.nutrition VALUES
            ('12345', 'Test Oatmeal', 380, 13, 67, 7);
        """)

        yield conn

    finally:
        conn.close()


def test_add_food_entry(food_db_connection):

    conn = food_db_connection

    add_food_entry(
        conn=conn,
        user_id=1,
        food_date=date(2026, 11, 22),
        product_code="12345",
        portion_grams=150,
        meal_type="Breakfast"
    )

    result = get_daily_food_entries(
        conn,
        user_id=1,
        food_date=date(2026, 11, 22)
    )

    assert len(result) == 1
    assert result.iloc[0]["product_name"] == "Test Oatmeal"
    assert result.iloc[0]["calories_consumed"] == pytest.approx(570.0)


def test_delete_food_entry(food_db_connection):

    conn = food_db_connection

    add_food_entry(
        conn,
        1,
        date(2026, 11, 22),
        "12345",
        150.0,
        "Breakfast"
    )

    food_log_id = conn.execute("""
        SELECT food_log_id
        FROM app.food_log
    """).fetchone()[0]

    delete_food_entry(conn, 1, food_log_id)

    remaining = conn.execute("""
        SELECT COUNT(*)
        FROM app.food_log
    """).fetchone()[0]

    assert remaining == 0