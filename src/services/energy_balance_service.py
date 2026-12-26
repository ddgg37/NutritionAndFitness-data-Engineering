
import duckdb
import pandas as pd
import logging

from datetime import date
from pathlib import Path
from src.queries.sql_helper import (
    GET_MONTHLY_ENERGY_BALANCE
)

from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler

logger = logging.getLogger(__name__)

def get_monthly_energy_balance_service(
    db_path: str | Path,
    user_id: int,
    selected_date: date
) -> pd.DataFrame:

    try:
        with duckdb.connect(
            str(db_path),
            read_only=True
        ) as conn:

            return conn.execute(
                GET_MONTHLY_ENERGY_BALANCE,
                {
                    "user_id": user_id,
                    "selected_date": selected_date
                }
            ).df()

    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise