import duckdb
import pandas as pd

from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from pathlib import Path
from datetime import date, timedelta
from src.queries.sql_energy_balance_helper import (
    GET_DAILY_ENERGY_BALANCE,
    GET_WEEKLY_DAILY_ENERGY_BALANCE,
    GET_WEEKLY_ENERGY_BALANCE,
    GET_ENERGY_BALANCE_HISTORY
)
from src.services.user_profile_service import get_user_profile_service

#------------------------------------
# load weekly energy balance
#------------------------------------
def load_weekly_energy_balance(
    db_file: str | Path,
    user_id: int,
    selected_date: date
) -> tuple[pd.DataFrame, pd.DataFrame]:

    user = get_user_profile_service(db_file, user_id)
    if user is None:
        return
    
    try:    
        with duckdb.connect(str(db_file)) as conn:           
            daily_data = get_weekly_daily_energy_balance(
                conn,
                user_id,
                selected_date
            )
        
            weekly_data = get_weekly_energy_balance(
                conn,
                user_id,
                selected_date
            )                        
            return daily_data, weekly_data
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  
    
def get_daily_energy_balance(
    db_file: str | Path,
    user_id: int,
    log_date: date
) -> pd.DataFrame:

    try:    
        with duckdb.connect(str(db_file)) as conn:
            return conn.execute(
                GET_DAILY_ENERGY_BALANCE,
                {
                    "user_id": user_id,
                    "log_date": log_date
                }
            ).fetchdf()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  

def get_weekly_daily_energy_balance(
    conn,
    user_id: int,
    selected_date: date
) -> pd.DataFrame:

    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )

    week_end = week_start + timedelta(days=6)

    try:            
        return conn.execute(
            GET_WEEKLY_DAILY_ENERGY_BALANCE,
            {
                "user_id": user_id,
                "start_date": week_start,
                "end_date": week_end
            }
        ).fetchdf()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  

def get_weekly_energy_balance(
    conn,
    user_id: int,
    selected_date: date
) -> pd.DataFrame:

    # user = get_user_profile_service(db_file, user_id)
    # if user is None:
    #     return

    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )

    try:    
        #with duckdb.connect(str(db_file)) as conn:
            return conn.execute(
                GET_WEEKLY_ENERGY_BALANCE,
                {
                    "user_id": user_id,
                    "week_start": week_start
                }
            ).fetchdf()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  

def get_energy_balance_history(
    conn,
    user_id: int,
    number_of_weeks: int = 12
) -> pd.DataFrame:

    # user = get_user_profile_service(db_file, user_id)
    # if user is None:
    #     return

    try:    
        #with duckdb.connect(str(db_file)) as conn:
            return conn.execute(
                GET_ENERGY_BALANCE_HISTORY,
                {
                    "user_id": user_id,
                    "number_of_weeks": number_of_weeks
                }
            ).fetchdf()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  