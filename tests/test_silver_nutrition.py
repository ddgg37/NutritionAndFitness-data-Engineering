import duckdb
import pytest

from datetime import datetime
from config.settings import PROJECT_ROOT

@pytest.fixture
def nutrition_connection():
    """Create a temporary DuckDB database with Nutrition table."""

    source_file = "tests/data/openfoodfacts/products.json"
    imported_datetime = datetime(2026, 12, 21, 10, 30, 0)

    with duckdb.connect(":memory:") as con:
        try:
            # Create a raw table with sample data
            con.execute(f"""
                CREATE SCHEMA IF NOT EXISTS raw;

                CREATE SEQUENCE IF NOT EXISTS raw.nutrition_seq START 1;

                CREATE TABLE raw.nutrition (
                    nutrition_id BIGINT PRIMARY KEY
                        DEFAULT nextval('raw.nutrition_seq'),
                    product_code VARCHAR,
                    product_name VARCHAR,
                    brands VARCHAR,
                    categories VARCHAR,
                    quantity VARCHAR,
                    serving_size VARCHAR,
                    countries VARCHAR,
                    energy_kcal_100g DOUBLE,
                    proteins_100g DOUBLE,
                    carbohydrates_100g DOUBLE,
                    fat_100g DOUBLE,
                    _source_file VARCHAR,
                    _imported_datetime TIMESTAMP
                );


                INSERT INTO raw.nutrition VALUES
                (
                    1,'123', ' Oat flakes ', 'Brand A',
                    'Breakfast cereals', '500g', '50g', 'UK',
                    380, 13, 67, 7, '{source_file}', '{imported_datetime}'
                ),
                (
                    2,'456', 'Banana', 'Brand B',
                    'Fruits', '100g', '100g', 'UK',
                    89, 1.1, 23, 0.3, '{source_file}', '{imported_datetime}'
                );
            """)

            # Execute your actual staging SQL
            sql_path = PROJECT_ROOT / "sql/02_staging_nutrition.sql"
            sql = sql_path.read_text(encoding="utf-8")

            con.execute(sql)

            yield con
        finally:
            con.close()     

def test_nutrition_table_structure(nutrition_connection):
    """To check table structure"""

    tables = [
        "raw.nutrition",
        "staging.nutrition"
    ]

    for table_name in tables:
        result = nutrition_connection.execute(
            f"DESCRIBE {table_name}"
        ).fetchall()

        print(f"\nTable structure: {table_name}")
        print("-" * 70)

        for column in result:
            print(
                f"Column: {column[0]:<25} "
                f"Type: {column[1]:<15} "
                f"Nullable: {column[2]}"
            )

        assert len(result) > 0

def test_staging_valid_records(nutrition_connection):
        """ Verify the resulting staging table returns all the records"""

        result = nutrition_connection.execute("""
            SELECT COUNT(*)
            FROM staging.nutrition
        """).fetchone()

        assert result[0] == 2

def test_staging_trim_product_name(nutrition_connection):
    """Verify product name cleaning"""

    result = nutrition_connection.execute("""
        SELECT product_name
        FROM staging.nutrition
        WHERE product_code = '123'
    """).fetchone()

    assert result is not None
    assert result[0] == "Oat flakes"

def test_staging_negative_calories(nutrition_connection):
    """Verify negative calories are excluded"""

    result = nutrition_connection.execute("""
        SELECT COUNT(*)
        FROM staging.nutrition
        WHERE energy_kcal_100g < 0
    """).fetchone()[0]

    assert result == 0

