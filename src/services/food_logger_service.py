
import duckdb
import logging
from datetime import date

from pathlib import Path
from src.queries.sql_helper import (
    INSERT_FOOD_LOG, GET_MONTHLY_FOOD_INTAKE
)
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler

logger = logging.getLogger(__name__)

def save_meal_products_service(
    db_path: str | Path,
    records: list[tuple[int, date, str, str, float]]
) -> bool:

    result = False

    if not records:
        return result

    try:
        with duckdb.connect(str(db_path)) as conn:

            conn.executemany(
                INSERT_FOOD_LOG,
                records
            )
            
            result = True
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)        
        raise
    
    return result

def get_monthly_food_intake(
    db_file,
    first_day: date,
    last_day: date,
    user_id: int = 1
) -> list[tuple]:

    try:
        with duckdb.connect(
            str(db_file),
            read_only=True
        ) as conn:

            return conn.execute(
                GET_MONTHLY_FOOD_INTAKE,
                {
                    "user_id": user_id,
                    "first_day": first_day,
                    "last_day": last_day
                }
            ).fetchall()

    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise    