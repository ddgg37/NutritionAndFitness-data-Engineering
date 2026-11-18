import logging
import duckdb

from datetime import date
from src.queries.SqlHelper import GET_USER_BASELINE

logger = logging.getLogger(__name__)

def get_user_profile_service(db_path, user_id: int):

    with duckdb.connect(str(db_path), read_only=True) as conn:
        result = conn.execute(
            """
            SELECT
                nick_name,
                sex,
                birth_date,
                height_cm,
                weight_kg
            FROM app.user_profile
            WHERE user_id = ?
            """,
            [user_id]
        ).fetchone()

    logger.debug(f"user profile {len(result)}")

    if result is None:
        return None

    return {
        "nick_name": result[0],
        "sex": result[1],
        "birth_date": result[2],
        "height_cm": result[3],
        "weight_kg": result[4]
    }

#------------------------------------------------
# To store user details
#------------------------------------------------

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
    
    logger.debug(f"***BMR*** {result[1]}")
    return float(result[1])

def get_selected_month_exercise_service(db_path, selected_date: date) -> dict:
    """Return saved exercise totals for the selected month, including empty months."""

    month_start = selected_date.replace(day=1)

    if month_start.month == 12:
        next_month = date(month_start.year + 1, 1, 1)
    else:
        next_month = date(month_start.year, month_start.month + 1, 1)

    with duckdb.connect(str(db_path), read_only=True) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_activities,
                COALESCE(SUM(duration_minutes), 0) AS total_minutes,
                COALESCE(SUM(calories_burned), 0) AS total_calories_burned
            FROM app.activity_log
            WHERE activity_date >= ?
              AND activity_date < ?
        """, [month_start, next_month]).fetchone()

    return {
        "total_activities": int(row[0]),
        "total_minutes": int(row[1]),
        "total_calories_burned": float(row[2]),
    }
