import pytest
import duckdb

from pathlib import Path
from tests.conf_test import (
    energy_db,
    weekly_db,
    mock_energy_connection
)
from datetime import date
from src.services.energy_balance_service import (
    get_daily_energy_balance,
    get_weekly_daily_energy_balance,
    get_weekly_energy_balance
)

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"

def test_get_daily_energy_balance(mock_energy_connection):

    result = get_daily_energy_balance(
        db_file=mock_energy_connection,
        user_id=1,
        log_date=date(2026, 11, 20)
    )

    assert len(result) == 1

    assert result.iloc[0]["calories_consumed"] \
        == pytest.approx(1200)

    assert result.iloc[0]["exercise_calories"] \
        == pytest.approx(400)


def test_get_weekly_daily_energy_balance(weekly_db):

    #with duckdb.connect(mock_energy_connection) as conn: 
    result = get_weekly_daily_energy_balance(
        conn=weekly_db,
        user_id=1,
        selected_date=date(2026, 11, 20)
    )

    assert len(result) == 3

    assert result["calories_consumed"].sum() \
        == pytest.approx(2000)

    assert result["exercise_calories"].sum() \
        == pytest.approx(900)


def test_get_weekly_energy_balance(weekly_db):

    result = get_weekly_energy_balance(
        conn=weekly_db,
        user_id=1,
        selected_date=date(2026, 11, 20)
    )

    assert len(result) == 1

    assert result.iloc[0]["recorded_days"] == 3

    assert result.iloc[0]["weekly_calories_consumed"] \
        == pytest.approx(2000)

    assert result.iloc[0]["weekly_exercise_calories"] \
        == pytest.approx(900)

    assert result.iloc[0]["weekly_calories_after_exercise"] \
        == pytest.approx(1100)