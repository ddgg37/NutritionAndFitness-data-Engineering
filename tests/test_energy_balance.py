import duckdb
import pytest
from pathlib import Path


@pytest.fixture
def energy_db():
    conn = duckdb.connect(":memory:")

    try:
        conn.execute("CREATE SCHEMA IF NOT EXISTS app")
        conn.execute("CREATE SCHEMA IF NOT EXISTS marts")

        sql_dir = Path(__file__).resolve().parents[1] / "sql"

        conn.execute(
            (sql_dir / "04_activity_log.sql").read_text(encoding="utf-8")
        )

        conn.execute(
            (sql_dir / "05_food_log.sql").read_text(encoding="utf-8")
        )

        conn.execute(
            (sql_dir / "06_energy_balance.sql").read_text(encoding="utf-8")
        )        

        conn.execute("""
            INSERT INTO app.food_log (
                user_id,
                food_date,
                product_code,
                product_name,
                portion_grams,
                calories_consumed,
                proteins,
                carbohydrates,
                fat,
                meal_type
            ) VALUES
                (1, '2026-11-20', '12345', 'Oatmeal', 150, 500, 20, 60, 15, 'Breakfast'),
                (1, '2026-11-20', '12346', 'Rice', 200, 700, 30, 80, 25, 'Lunch'),
                (1, '2026-11-21', '12347', 'Pasta', 250, 800, 35, 100, 20, 'Dinner')
        """)

        conn.execute("""
            INSERT INTO app.activity_log (
                user_id,
                activity_code,
                activity_date,
                duration_minutes,
                weight_kg,
                calories_burned
            ) VALUES
            (1, '15010', '2026-11-20', 60, 75, 400),
            (1, '15010', '2026-11-21', 45, 75, 300),
            (1, '15010', '2026-11-22', 30, 75, 200)
        """)

        yield conn

    finally:
        conn.close()


@pytest.mark.parametrize(
    "log_date, expected_food, expected_exercise, expected_balance",
    [
        ("2026-11-20", 1200, 400, 800),
        ("2026-11-21", 800, 300, 500),
        ("2026-11-22", 0, 200, -200),
    ]
)
def test_daily_energy_balance(
    energy_db,
    log_date,
    expected_food,
    expected_exercise,
    expected_balance
):
    result = energy_db.execute("""
        SELECT
            calories_consumed,
            exercise_calories,
            calories_after_exercise
        FROM app.daily_energy_balance
        WHERE user_id = 1
          AND log_date = ?
    """, [log_date]).fetchone()

    assert result is not None
    assert result[0] == pytest.approx(expected_food)
    assert result[1] == pytest.approx(expected_exercise)
    assert result[2] == pytest.approx(expected_balance)
    