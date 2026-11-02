import duckdb
import logging
import pytest

from config.settings import PROJECT_ROOT

logger = logging.getLogger(__name__)

@pytest.fixture
def raw_db_connection(tmp_path):
    """Create a temporary DuckDB database with Bronze tables."""

    db_path = tmp_path / "test.duckdb"

    print(f"Test database: {db_path}")

    sql_path = PROJECT_ROOT / "sql" / "01_raw.sql"
    sql = sql_path.read_text(encoding="utf-8")

    sql = sql.replace(
        "__FOODS_RAW_GLOB__",
        (PROJECT_ROOT / "tests/data/nutrition/*.json").as_posix()
    )

    sql = sql.replace(
        "__FITNESS_RAW_GLOB__",
        (PROJECT_ROOT / "tests/data/fitness/*.json").as_posix()
    )

    with duckdb.connect(str(db_path)) as con:
        con.execute(sql)

        yield con

def test_raw_tables_exist(raw_db_connection):
    """Check that both Bronze tables exist."""

    result = raw_db_connection.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'raw'
    """).fetchall()

    table_names = {row[0] for row in result}

    assert "nutrition" in table_names
    assert "fitness_activities" in table_names


def test_raw_tables_not_empty(raw_db_connection):
    """Check that both tables contain records."""

    #nutrition
    nutrition_count = raw_db_connection.execute("""
        SELECT COUNT(*) FROM raw.nutrition
    """).fetchone()[0]

    #fitness
    fitness_count = raw_db_connection.execute("""
        SELECT COUNT(*) FROM raw.fitness_activities
    """).fetchone()[0]

    logger.info("Food records: %d", nutrition_count)
    logger.info("Fitness records: %d", fitness_count)

    assert nutrition_count > 0
    assert fitness_count > 0


def test_raw_columns_exist(raw_db_connection):
    """Check essential columns exist."""

    #nutrition 
    nutrition_columns = raw_db_connection.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'raw'
          AND table_name = 'nutrition'
    """).fetchall()

    column_names = {row[0] for row in nutrition_columns}

    assert "product_code" in column_names
    assert "product_name" in column_names
    assert "_source_file" in column_names

    #fitness_activities
    fitness_columns = raw_db_connection.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'raw'
          AND table_name = 'fitness_activities'
    """).fetchall()

    column_names = {row[0] for row in fitness_columns}

    assert "Activity Code" in column_names
    assert "Activity Description" in column_names
    assert "MET Value" in column_names
    assert "Major Heading" in column_names
    assert "_source_file" in column_names


def test_source_files_recorded(raw_db_connection):
    """Check that source filenames are populated."""

    #nutrition
    result_nutrition = raw_db_connection.execute("""
        SELECT COUNT(*)
        FROM raw.nutrition
        WHERE _source_file IS NULL
           OR TRIM(_source_file) = ''
    """).fetchone()[0]

    assert result_nutrition == 0        

    #fitness_activities
    result_fitness = raw_db_connection.execute("""
        SELECT COUNT(*)
        FROM raw.fitness_activities
        WHERE _source_file IS NULL
            OR TRIM(_source_file) = ''
    """).fetchone()[0]

    assert result_fitness == 0        