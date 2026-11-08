
from datetime import date
from pathlib import Path
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler

import duckdb


def get_activities(db_path: Path) -> list[tuple]:
    """Return available Compendium activities."""

    try:
        with duckdb.connect(str(db_path)) as conn:
            return conn.execute("""
                SELECT
                    activity_code,
                    major_heading,
                    activity_description,
                    met_value
                FROM marts.fitness_activities
                WHERE met_value > 0
                ORDER BY major_heading, activity_description
            """).fetchall()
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
            result = conn.execute("""
                INSERT INTO app.activity_log (                
                    activity_code,
                    activity_date,
                    duration_minutes,
                    weight_kg,
                    calories_burned
                )
                VALUES (?, ?, ?, ?, ?)
                RETURNING activity_log_id
            """, [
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
            return conn.execute("""
                SELECT
                    l.activity_log_id,
                    l.activity_date,
                    f.major_heading,
                    f.activity_description,
                    l.duration_minutes,
                    l.weight_kg,
                    f.met_value,
                    ROUND(
                        f.met_value
                        * l.weight_kg
                        * l.duration_minutes / 60.0,
                        1
                    ) AS calories_burned
                FROM app.activity_log AS l
                JOIN marts.fitness_activities AS f
                    ON l.activity_code = f.activity_code
                WHERE l.activity_date = ?
                ORDER BY l.created_at DESC, l.activity_log_id DESC
            """, [selected_date]).df()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise
