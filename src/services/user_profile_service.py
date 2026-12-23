import logging
import duckdb

from pathlib import Path
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from datetime import date
from src.queries.sql_helper import (
    GET_USER_BASELINE,
    GET_USER_PROFILE,
    CREATE_USER_PROFILE,
    GET_MONTH_ACTIVITIES
)

logger = logging.getLogger(__name__)

'''def get_first_user_service(db_path: str | Path):

    try:    
        with duckdb.connect(str(db_path)) as conn:
                result = conn.execute(GET_USER_PROFILE,[1]).fetchone()

        if result is None:
            return None

        return {
            "nick_name": result[0],
            "sex": result[1],
            "birth_date": result[2],
            "height_cm": result[3],
            "weight_kg": result[4]
        }
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  
'''
def get_user_profile_service(db_path: str | Path, 
                             user_id: int
                             ):

    try:
        with duckdb.connect(str(db_path)) as conn:
            result = conn.execute(GET_USER_PROFILE,[user_id]).fetchone()

        if result is None:
            return None

        logger.debug(f"user profile attributes {len(result)}")

        return {
            "nick_name": result[0],
            "sex": result[1],
            "birth_date": result[2],
            "height_cm": result[3],
            "weight_kg": result[4]
        }
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  

#------------------------------------------------
# To store user details
#------------------------------------------------

def save_user_profile(
    db_path: str | Path,    
    user_id: int,
    nick_name,
    sex: str,
    birth_date,
    height_cm: float,
    weight_kg: float
):
    
    try:
        with duckdb.connect(str(db_path)) as conn:
            conn.execute(CREATE_USER_PROFILE,[
                user_id,
                nick_name,
                sex,
                birth_date,
                height_cm,
                weight_kg
            ]
            )
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise    

def get_user_baseline_service(
    db_path: str | Path,
    user_id: int,
    activity_factor: float = 1.2
) -> float | None:

    try:
        with duckdb.connect(str(db_path)) as conn:
            result = conn.execute(
                GET_USER_BASELINE,
                [user_id, activity_factor]
            ).fetchone()
            
        if result is None or result[1] is None:        
            return None
        
        logger.debug(f"***BMR*** {result[1]}")
        return float(result[1])
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise

def get_selected_month_exercise_service(db_path: str | Path, 
                                        selected_date: date
                                        ) -> dict:
    """Return saved exercise totals for the selected month, including empty months."""

    try:
        month_start = selected_date.replace(day=1)

        if month_start.month == 12:
            next_month = date(month_start.year + 1, 1, 1)
        else:
            next_month = date(month_start.year, month_start.month + 1, 1)

        with duckdb.connect(str(db_path)) as conn:
            row = conn.execute(GET_MONTH_ACTIVITIES, [month_start, next_month]).fetchone()

        return {
            "total_activities": int(row[0]),
            "total_minutes": int(row[1]),
            "total_calories_burned": float(row[2]),
        }
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise
