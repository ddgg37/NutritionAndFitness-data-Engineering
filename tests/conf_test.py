import pytest
import duckdb
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"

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


@pytest.fixture
def weekly_db(energy_db):

    energy_db.execute(
        (SQL_DIR / "07_weekly_energy_balance.sql").read_text(
            encoding="utf-8"
        )
    )

    return energy_db

# monkeypatch allow us to keep the test cases in duckdb memory database,
# instead of a physical database
@pytest.fixture
def mock_energy_connection(weekly_db, monkeypatch):

    monkeypatch.setattr(
        "src.services.energy_balance_service.duckdb.connect",
        lambda *args, **kwargs: weekly_db.cursor()
    )

    return ":memory:"
