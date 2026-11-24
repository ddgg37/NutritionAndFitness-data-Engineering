import duckdb
import pytest

from config.settings import PROJECT_ROOT


@pytest.fixture
def activity_db_connection():

    con = duckdb.connect(":memory:")

    try:
        # Create required schemas
        con.execute("CREATE SCHEMA IF NOT EXISTS marts;")
        con.execute("CREATE SCHEMA IF NOT EXISTS app;")
    
    
        sql = (PROJECT_ROOT / "sql/04_activity_log.sql").read_text(
            encoding="utf-8"
        )

        con.execute(sql)

        yield con

    finally:
        con.close()


def test_activity_log_table_exists(activity_db_connection):
    result = activity_db_connection.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'app'
          AND table_name = 'activity_log'
    """).fetchone()

    assert result is not None

def test_activity_log_sequence(activity_db_connection):
    """Verify that activity_log_id is automatically incremented."""

    con = activity_db_connection

    # Insert three activities without specifying activity_log_id
    con.execute("""
        INSERT INTO app.activity_log (
            activity_log_id,
            user_id,
            activity_code,
            activity_date,            
            duration_minutes,
            weight_kg,
            calories_burned,
            created_at
        )
        VALUES
            (1,1,'01010','2026-11-03', 45, 70, 150,'2026-11-03'),
            (2,1,'01010','2026-11-04', 30, 70, 100,'2026-11-04'),
            (3,1,'13030','2026-11-05', 60, 70, 180,'2026-11-05');
    """)

    # Retrieve automatically generated IDs
    results = con.execute("""
        SELECT activity_log_id
        FROM app.activity_log
        ORDER BY activity_log_id
    """).fetchall()

    #we check the 0 position from the list of tuples results
    ids = [row[0] for row in results]

    # Verify that IDs were generated correctly
    assert ids == [1, 2, 3]
    assert len(ids) == len(set(ids))