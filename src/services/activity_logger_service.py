import duckdb
import time
import logging

from datetime import date
from pathlib import Path
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from src.services.database_service import get_db_connection
from src.queries.sql_helper import (
    GET_ALL_ACTIVITIES,
    CREATE_ACTIVITY,
    GET_ACTIVITY_FITNESS_INFRMATION,
    GET_MONTHLY_ACTIVITY_SUMMARY
)

logger = logging.getLogger(__name__)

def get_all_activities(db_path: Path) -> list[tuple]:
    """Return available Compendium activities."""

    start = time.perf_counter()

    #conn = get_db_connection(db_path)
    #conn = duckdb.connect(str(db_path), read_only=True)
    try:
        query_start = time.perf_counter()
        logger.debug(f"--------------query_start {query_start}")

        with duckdb.connect(str(db_path)) as conn:            
            connection_time = time.perf_counter() - start
            logger.debug(f"--------------connection_time {connection_time}")
            result = conn.execute(GET_ALL_ACTIVITIES).fetchall()
            query_time = time.perf_counter() - query_start
            logger.debug(f"--------------query_time {query_time}")
            return result
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise
    
def calculate_calories(
    met_value: float,
    weight_kg: float,
    duration_minutes: int
) -> float:
    """Estimate total energy expenditure in kcal."""

    return (
        met_value
        * weight_kg
        * duration_minutes
        / 60
    )


def save_activity(
    db_path: Path,
    user_id: int,
    activity_date: date,
    activity_code: str,
    duration_minutes: int,
    weight_kg: float,
    calories_burned: float
) -> int:
    """Insert an activity into the persistent activity log."""

    if duration_minutes <= 0:
        raise ValueError("Duration must be greater than zero")

    if weight_kg <= 0:
        raise ValueError("Weight must be greater than zero")

    try:
        with duckdb.connect(str(db_path)) as conn:
            result = conn.execute(CREATE_ACTIVITY, [
                user_id,
                activity_code,
                activity_date,
                duration_minutes,
                weight_kg,
                calories_burned
            ]).fetchone()

            return result[0]
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise


def get_activity_log(
    db_path: Path,
    selected_date: date
):
    """Retrieve activities and calculated calories for a date."""

    try:
        with duckdb.connect(str(db_path)) as conn:
            return conn.execute(GET_ACTIVITY_FITNESS_INFRMATION, [selected_date]).df()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise

def get_monthly_activities(
        db_path,
        first_day,
        last_day
):
     
    try:
        with duckdb.connect(str(db_path)) as conn:
            return conn.execute(
                GET_MONTHLY_ACTIVITY_SUMMARY,
                [first_day, last_day]
            ).fetchall()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise
