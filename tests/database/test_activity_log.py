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