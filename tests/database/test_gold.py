import duckdb
import pytest

from config.settings import PROJECT_ROOT

@pytest.fixture
def gold_db_connection(tmp_path):
    """Create a temporary DuckDB database with Gold tables."""

    db_path = tmp_path / "test.duckdb"
    con = duckdb.connect(str(db_path))

    try:
        # 1. Load Bronze
        sql = (PROJECT_ROOT / "sql/01_raw.sql").read_text(encoding="utf-8")

        sql = sql.replace(
            "__FOODS_RAW_GLOB__",
            (PROJECT_ROOT / "tests/data/nutrition/*.json").as_posix()
        )

        sql = sql.replace(
            "__FITNESS_RAW_GLOB__",
            (PROJECT_ROOT / "tests/data/fitness/*.json").as_posix()
        )

        con.execute(sql)

        # 2. Transform Nutrition Silver
        sql = (PROJECT_ROOT / "sql/02_staging_nutrition.sql").read_text(
            encoding="utf-8"
        )
        con.execute(sql)

        # 3. Transform Fitness Silver
        sql = (PROJECT_ROOT / "sql/02_staging_fitness.sql").read_text(
            encoding="utf-8"
        )
        con.execute(sql)

        # 4. Build Gold marts
        sql = (PROJECT_ROOT / "sql/03_marts.sql").read_text(
            encoding="utf-8"
        )
        con.execute(sql)

        yield con

    finally:
        con.close()

def test_fitness_intensity_classification(gold_db_connection):
    """Check the intensity in Eating and sitting"""

    rows = gold_db_connection.execute("""
        SELECT major_heading, activity_description, met_value, intensity_level
        FROM marts.fitness_activities
    """).fetchall()

    print("\nGold fitness activities:")
    for row in rows:
        print(row)

    result = gold_db_connection.execute("""
        SELECT intensity_level
        FROM marts.fitness_activities
        WHERE activity_description = 'Bicycling, mountain, general'
    """).fetchone()

    assert result is not None
    assert result[0] == "High"


def test_fitness_summary_totals(gold_db_connection):
    """We check that the fitness_summary comes from fitness_activities"""

    result = gold_db_connection.execute("""
        SELECT SUM(total_activities)
        FROM marts.fitness_summary
    """).fetchone()[0]

    activity_count = gold_db_connection.execute("""
        SELECT COUNT(*)
        FROM marts.fitness_activities
    """).fetchone()[0]

    assert result == activity_count
