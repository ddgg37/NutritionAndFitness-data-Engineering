
import duckdb
import logging
from datetime import date

from pathlib import Path
from src.queries.sql_helper import (
    INSERT_FOOD_LOG
)
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler

logger = logging.getLogger(__name__)

def save_meal_products_service(
    db_path: str | Path,
    records: list[tuple[int, date, str, str, float]]
) -> None:

    if not records:
        return

    try:
        with duckdb.connect(str(db_path)) as conn:

            conn.executemany(
                INSERT_FOOD_LOG,
                records
            )

    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise