import duckdb
import pytest

from datetime import datetime
from config.settings import PROJECT_ROOT

@pytest.fixture
def fitness_connection():
    """Create a temporary DuckDB database with Fitness table."""

    source_file = "tests/data/openfoodfacts/products.json"
    imported_datetime = datetime(2026, 12, 21, 10, 30, 0)

    with duckdb.connect(":memory:") as con:
        try:
            con.execute(f"""
                CREATE SCHEMA IF NOT EXISTS raw;

                CREATE SEQUENCE IF NOT EXISTS raw.fitness_activities_seq START 1;

                CREATE TABLE raw.fitness_activities (
                    fitness_activity_id  INT PRIMARY KEY
                         DEFAULT nextval('raw.fitness_activities_seq'),
                    major_heading VARCHAR,
                    activity_code VARCHAR,                
                    met_value DOUBLE,
                    activity_description VARCHAR,
                    _source_file VARCHAR,
                    _imported_datetime TIMESTAMP
                );

                INSERT INTO raw.fitness_activities (
                    major_heading,
                    activity_code,
                    met_value,
                    activity_description,
                    _source_file,
                    _imported_datetime
                )VALUES
                    ('Bicycling', '13030', 1.5, ' Eating, sitting ','{source_file}', '{imported_datetime}'),
                    ('Bicycling', '15010', 4.3, 'Archery','{source_file}', '{imported_datetime}'),
                    ('Bicycling', '99999', -2.0, 'Invalid activity','{source_file}', '{imported_datetime}');
            """)

            sql_path = PROJECT_ROOT / "sql/02_staging_fitness.sql"
            sql = sql_path.read_text(encoding="utf-8")

        
            con.execute(sql)

            yield con
        finally:
            con.close()    

def test_fitness_table_structure(fitness_connection):
    """To check table structure"""

    tables = [
        "raw.fitness_activities",
        "staging.fitness_activities"
    ]

    for table_name in tables:
        result = fitness_connection.execute(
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

def test_fitness_trim_description(fitness_connection):
    """Verify the resulting code activity description"""

    result = fitness_connection.execute("""
        SELECT activity_description
        FROM staging.fitness_activities
        WHERE activity_code = '13030'
    """).fetchone()

    assert result[0] == "Eating, sitting"

def test_fitness_invalid_met_value(fitness_connection):
    """Verify the number of result records for with met value is zero or negative"""

    result = fitness_connection.execute("""
        SELECT COUNT(*)
        FROM staging.fitness_activities
        WHERE met_value <= 0
    """).fetchone()

    assert result[0] == 0

def test_fitness_empty_activity_description(fitness_connection):
    """Insert an activity with an empty description into Bronze"""

    fitness_connection.execute("""
        INSERT INTO raw.fitness_activities (
            major_heading,
            activity_code,
            activity_description,
            met_value
        )
        VALUES ('Bicycling','88888', '', 2.5);
    """)


    # Refresh Silver
    fitness_connection.execute(
        (PROJECT_ROOT / "sql/02_staging_fitness.sql")
        .read_text(encoding="utf-8")
    )

    # Check whether the invalid record reached Silver
    result = fitness_connection.execute("""
        SELECT COUNT(*)
        FROM staging.fitness_activities
        WHERE activity_code = '99999'
    """).fetchone()[0]

    assert result == 0, (
        "Silver should exclude activities with empty descriptions"
    )