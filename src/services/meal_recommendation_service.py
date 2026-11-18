import duckdb
import logging
from datetime import date

from src.queries.SqlHelper import GET_MEAL_TARGETS, GET_MEAL_KEYWORDS, GET_MATCHING_PRODUCTS, GET_RANKED_RECOMMENDATIONS
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler

logger = logging.getLogger(__name__)

# --------------------------------------------------
# Returns the kcal necessary in breakfast, lunch and dinner
# --------------------------------------------------

# def db_generate_food_menu(
#     db_path,
#     met_value: float,
#     weight_kg: float,
#     duration_minutes: int,
#     baseline_kcal: float
# ):
#     """
#     Calculate breakfast, lunch and dinner calorie targets
#     based on the selected exercise.
#     """

#     if met_value <= 0 or weight_kg <= 0 or duration_minutes <= 0:
#         raise ValueError("Exercise parameters must be positive.")

#     if baseline_kcal <= 0:
#         raise ValueError("Baseline calories must be positive.")

#     try:
#         with duckdb.connect(str(db_path)) as conn:

#             logger.debug(
#                 "Retrieving food recommendations: "
#                 "MET=%s, weight=%s, duration=%s, baseline=%s",
#                 met_value,
#                 weight_kg,
#                 duration_minutes,
#                 baseline_kcal
#             )

#             # 1. Calculate calorie targets
#             meal_targets = conn.execute(
#                 GET_MEAL_TARGETS,
#                 [
#                     met_value,
#                     weight_kg,
#                     duration_minutes,
#                     baseline_kcal
#                 ]
#             ).fetchdf()

#             logger.debug("Meal targets: %s", meal_targets)

#             # 2. Create temporary meal targets table
#             conn.register("meal_targets_df", meal_targets)

#             conn.execute("""
#                 CREATE TEMP TABLE meal_targets AS
#                 SELECT meal_type, target_kcal
#                 FROM meal_targets_df
#             """)

#             conn.unregister("meal_targets_df")

#             # 3. Create meal keywords view
#             conn.execute(
#                 "CREATE TEMP VIEW meal_keywords AS "
#                 + GET_MEAL_KEYWORDS
#             )

#             # 4. Create matching products view
#             conn.execute(
#                 "CREATE TEMP VIEW matching_products AS "
#                 + GET_MATCHING_PRODUCTS
#             )

#             # 5. Retrieve ranked food recommendations
#             result = conn.execute(
#                 GET_RANKED_RECOMMENDATIONS
#             ).fetchdf()

#             logger.debug(
#                 "Food recommendations retrieved: %s",
#                 len(result)
#             )

#             return result

#     except duckdb.Error as exc:
#         DuckDBExceptionHandler.handle_exception(exc)
#         raise

# def db_generate_food_menu(
#     db_path,
#     met_value: float,
#     weight_kg: float,
#     duration_minutes: int,
#     baseline_kcal: float
# ):
#     """
#     Calculate breakfast, lunch and dinner calorie targets
#     based on the selected exercise.
#     """

#     if met_value <= 0 or weight_kg <= 0 or duration_minutes <= 0:
#         raise ValueError("Exercise parameters must be positive.")

#     if baseline_kcal <= 0:
#         raise ValueError("Baseline calories must be positive.")

#     try:
#         with duckdb.connect(
#             str(db_path),
#             read_only=True
#         ) as conn:
#             logger.debug(f"retriving meal targets met: {met_value} - weight: {weight_kg} - duration: {duration_minutes} - baseline: {baseline_kcal}")
#             result = conn.execute(
#                 GET_MEAL_TARGETS,
#                 [
#                     met_value,
#                     weight_kg,
#                     duration_minutes,
#                     baseline_kcal
#                 ]
#             ).fetchdf()
#     except duckdb.Error as exc:            
#         DuckDBExceptionHandler.handle_exception(exc)
#         raise
#     return result

#------------------------------------------------
#     Get meal recommendations for the given calories
#------------------------------------------------

def get_meal_recommendations_service(db_path, meal_targets):

   targets = meal_targets.set_index("meal_type")["target_kcal"]

   with duckdb.connect(str(db_path), read_only=True) as conn:

       # 1. Create meal targets
       conn.execute("""
           CREATE TEMP TABLE meal_targets AS
           SELECT * FROM (
               VALUES
                   ('Breakfast', ?::DOUBLE),
                   ('Lunch', ?::DOUBLE),
                   ('Dinner', ?::DOUBLE)
           ) AS t(meal_type, target_kcal)
       """, [
           float(targets["Breakfast"]),
           float(targets["Lunch"]),
           float(targets["Dinner"])
       ])

       # 2. Create keyword lookup, 
       # we will assign few meals specific for breakfast lunch and dinner
       conn.execute(
           "CREATE TEMP VIEW meal_keywords AS "
           + GET_MEAL_KEYWORDS
       )

       # 3. Find matching products
       #We will search for the keywords in the meal_portions result
       conn.execute(
           "CREATE TEMP VIEW matching_products AS "
           + GET_MATCHING_PRODUCTS
       )

       # 4. Rank recommendations
       return conn.execute(
           GET_RANKED_RECOMMENDATIONS
       ).fetchdf()

#------------------------------------------------
# To store user details
#------------------------------------------------

# def save_user_profile(
#     db_path,    
#     user_id: int,
#     nick_name,
#     sex: str,
#     birth_date,
#     height_cm: float,
#     weight_kg: float
# ):
#     with duckdb.connect(str(db_path)) as conn:
#         conn.execute(
#             """
#             INSERT INTO app.user_profile (
#                 user_id,
#                 nick_name,
#                 sex,
#                 birth_date,
#                 height_cm,
#                 weight_kg
#             )
#             VALUES (?, ?, ?, ?, ?, ?)
#             ON CONFLICT (user_id)
#             DO UPDATE SET
#                 sex = EXCLUDED.sex,
#                 nick_name = EXCLUDED.nick_name,
#                 birth_date = EXCLUDED.birth_date,
#                 height_cm = EXCLUDED.height_cm,
#                 weight_kg = EXCLUDED.weight_kg
#             """,
#             [
#                 user_id,
#                 nick_name,
#                 sex,
#                 birth_date,
#                 height_cm,
#                 weight_kg
#             ]
#         )

# def get_user_baseline_service(
#     db_path,
#     user_id: int,
#     activity_factor: float = 1.2
# ) -> float | None:
    
#     with duckdb.connect(str(db_path), read_only=True) as conn:
#         result = conn.execute(
#             GET_USER_BASELINE,
#             [user_id, activity_factor]
#         ).fetchone()
        
#     if result is None or result[1] is None:        
#         return None
    
#     logger.debug(f"***BMR*** {result[1]}")
#     return float(result[1])

# --------------------------------------------------
# Exercise totals for the selected date
# --------------------------------------------------
# def get_selected_day_exercise_service(db_path, selected_date: date) -> dict:
#    """Return saved exercise totals for one date, including empty days."""

#    with duckdb.connect(str(db_path), read_only=True) as conn:
#        row = conn.execute("""
#            SELECT
#                COUNT(*) AS total_activities,
#                COALESCE(SUM(duration_minutes), 0) AS total_minutes,
#                COALESCE(SUM(calories_burned), 0) AS total_calories_burned
#            FROM app.activity_log
#            WHERE activity_date = ?
#        """, [selected_date]).fetchone()

#    return {
#        "total_activities": int(row[0]),
#        "total_minutes": int(row[1]),
#        "total_calories_burned": float(row[2]),
#    }

# def get_selected_month_exercise_service(db_path, selected_date: date) -> dict:
#     """Return saved exercise totals for the selected month, including empty months."""

#     month_start = selected_date.replace(day=1)

#     if month_start.month == 12:
#         next_month = date(month_start.year + 1, 1, 1)
#     else:
#         next_month = date(month_start.year, month_start.month + 1, 1)

#     with duckdb.connect(str(db_path), read_only=True) as conn:
#         row = conn.execute("""
#             SELECT
#                 COUNT(*) AS total_activities,
#                 COALESCE(SUM(duration_minutes), 0) AS total_minutes,
#                 COALESCE(SUM(calories_burned), 0) AS total_calories_burned
#             FROM app.activity_log
#             WHERE activity_date >= ?
#               AND activity_date < ?
#         """, [month_start, next_month]).fetchone()

#     return {
#         "total_activities": int(row[0]),
#         "total_minutes": int(row[1]),
#         "total_calories_burned": float(row[2]),
#     }

#def get_meal_recommendations(db_path, meal_targets):
#    return get_meal_recommendations_service(
#        db_path,
#        meal_targets
#    )