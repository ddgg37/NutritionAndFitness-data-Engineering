import duckdb
import pytest

from config.settings import DB_PATH

@pytest.fixture
def duckdb_connection():

    con = duckdb.connect(
        DB_PATH / "nutrition_fitness_dev.duckdb",
        read_only=True
    )
    
    yield con

def test_duckdb_structure(duckdb_connection):
    
    tables = duckdb_connection.execute("""
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema IN ('raw', 'staging', 'marts', 'app')
        ORDER BY table_schema, table_name
    """).fetchall()

    for table in tables:
        print(table)
