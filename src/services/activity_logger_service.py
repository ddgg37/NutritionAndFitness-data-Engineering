
from datetime import date
from pathlib import Path
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from src.queries.sql_helper import (
    GET_ALL_ACTIVITIES,
    CREATE_ACTIVITY,
    GET_ACTIVITY_FITNESS_INFRMATION
)

import duckdb

def get_all_activities(db_path: Path) -> list[tuple]:
    """Return available Compendium activities."""

    try:
        with duckdb.connect(str(db_path)) as conn:
            return conn.execute(GET_ALL_ACTIVITIES).fetchall()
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
