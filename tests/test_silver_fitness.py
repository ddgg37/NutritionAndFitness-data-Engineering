import duckdb
import pytest
from config.settings import PROJECT_ROOT

@pytest.fixture
def fitness_connection():
    """Create a temporary DuckDB database with Fitness table."""

    with duckdb.connect(":memory:") as con:
        try:
            con.execute("""
                CREATE SCHEMA IF NOT EXISTS raw;

                CREATE TABLE raw.fitness_activities (
                    "Major Heading" VARCHAR,
                    "Activity Code" VARCHAR,                
                    "MET Value" DOUBLE,
                    "Activity Description" VARCHAR
                );

                INSERT INTO raw.fitness_activities VALUES
                    ('Bicycling', '13030', 1.5, ' Eating, sitting '),
                    ('Bicycling', '15010', 4.3, 'Archery'),
                    ('Bicycling', '99999', -2.0, 'Invalid activity');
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
            "Major Heading",
            "Activity Code",
            "Activity Description",
            "MET Value"
        )
        VALUES ('Bicycling','99999', '', 2.5);
    """)


    # Check whether the invalid record reached Silver
    result = fitness_connection.execute("""
        SELECT COUNT(*)
        FROM staging.fitness_activities
        WHERE activity_code = '99999'
    """).fetchone()[0]

    assert result == 0, (
        "Silver should exclude activities with empty descriptions"
    )