import duckdb
import logging
from datetime import date
import pandas as pd

from src.queries.SqlHelper import GET_MEAL_TARGETS, GET_MEAL_RECOMMENDATIONS, GET_USER_BASELINE
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler
from config.LoggingConfig import LoggingConfig

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

# --------------------------------------------------
# Returns the kcal necessary in breakfast, lunch and dinner
# --------------------------------------------------

def db_generate_food_menu(
    db_path,
    met_value: float,
    weight_kg: float,
    duration_minutes: int,
    baseline_kcal: float
):
    """
    Calculate breakfast, lunch and dinner calorie targets
    based on the selected exercise.
    """

    if met_value <= 0 or weight_kg <= 0 or duration_minutes <= 0:
        raise ValueError("Exercise parameters must be positive.")

    if baseline_kcal <= 0:
        raise ValueError("Baseline calories must be positive.")

    try:
        with duckdb.connect(
            str(db_path),
            read_only=True
        ) as conn:
            logger.info(f"retriving meal targets met: {met_value} - weight: {weight_kg} - duration: {duration_minutes} - baseline: {baseline_kcal}")
            result = conn.execute(
                GET_MEAL_TARGETS,
                [
                    met_value,
                    weight_kg,
                    duration_minutes,
                    baseline_kcal
                ]
            ).fetchdf()
    except duckdb.Error as exc:            
        DuckDBExceptionHandler.handle_exception(exc)
        raise
    return result

def get_meal_recommendations_service(db_path, meal_targets):
    """
    Accepts your existing meal-target DataFrame containing 
    meal_type and target_kcal
    """
    logger.info("Service meal_targets type: %s", type(meal_targets))
    logger.info("Service meal_targets value: %s", meal_targets)

    if not isinstance(meal_targets, pd.DataFrame):
        raise TypeError(
            f"Expected pandas DataFrame, got {type(meal_targets).__name__}"
        )

    targets = meal_targets.set_index("meal_type")["target_kcal"]

    with duckdb.connect(str(db_path), read_only=True) as conn:
        return conn.execute(
            GET_MEAL_RECOMMENDATIONS,
            [
                float(targets["Breakfast"]),
                float(targets["Lunch"]),
                float(targets["Dinner"])
            ]
        ).fetchdf()


def save_user_profile(
    db_path,    
    user_id: int,
    nick_name,
    sex: str,
    birth_date,
    height_cm: float,
    weight_kg: float
):
    with duckdb.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO app.user_profile (
                user_id,
                nick_name,
                sex,
                birth_date,
                height_cm,
                weight_kg
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (user_id)
            DO UPDATE SET
                sex = EXCLUDED.sex,
                nick_name = EXCLUDED.nick_name,
                birth_date = EXCLUDED.birth_date,
                height_cm = EXCLUDED.height_cm,
                weight_kg = EXCLUDED.weight_kg
            """,
            [
                user_id,
                nick_name,
                sex,
                birth_date,
                height_cm,
                weight_kg
            ]
        )

def get_user_baseline_service(
    db_path,
    user_id: int,
    activity_factor: float = 1.2
) -> float | None:

    with duckdb.connect(str(db_path), read_only=True) as conn:
        result = conn.execute(
            GET_USER_BASELINE,
            [user_id, activity_factor]
        ).fetchone()

    if result is None or result[1] is None:
        return None

    return float(result[1])

# --------------------------------------------------
# Exercise totals for the selected date
# --------------------------------------------------
def get_selected_day_exercise_service(db_path, selected_date: date) -> dict:
    """Return saved exercise totals for one date, including empty days."""
    with duckdb.connect(str(db_path), read_only=True) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_activities,
                COALESCE(SUM(duration_minutes), 0) AS total_minutes,
                COALESCE(SUM(calories_burned), 0) AS total_calories_burned
            FROM app.activity_log
            WHERE activity_date = ?
        """, [selected_date]).fetchone()

    return {
        "total_activities": int(row[0]),
        "total_minutes": int(row[1]),
        "total_calories_burned": float(row[2]),
    }
