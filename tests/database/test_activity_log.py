import duckdb
import pytest

from config.settings import PROJECT_ROOT
from src.ActivityLogger import add_activity


@pytest.fixture
def activity_db_connection(tmp_path):
    db_path = tmp_path / "test.duckdb"

    con = duckdb.connect(str(db_path))

    try:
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
                activity_date,
                activity_code,
                duration_minutes,
                weight_kg
            )
            VALUES
                ('2026-11-03', '01010', 45, 70),
                ('2026-11-04', '01010', 30, 70),
                ('2026-11-05', '13030', 60, 70);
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