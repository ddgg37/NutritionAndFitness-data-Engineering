import duckdb
import logging

from src.queries.MealRecommendationQueries import GET_MEAL_TARGETS, GET_MEAL_RECOMMENDATIONS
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

def get_meal_recommendations(db_path, meal_targets):
    """
    Accepts your existing meal-target DataFrame containing 
    meal_type and target_kcal
    """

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

    