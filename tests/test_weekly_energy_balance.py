import pytest

from tests.conf_test import (
    energy_db,
    weekly_db
)

def test_weekly_energy_balance(weekly_db):

    result = weekly_db.execute("""
        SELECT
            recorded_days,
            weekly_calories_consumed,
            weekly_exercise_calories,
            weekly_calories_after_exercise
        FROM app.weekly_energy_balance
        WHERE user_id = 1
          AND week_start = '2026-11-16'
    """).fetchone()

    assert result is not None
    assert result[0] == 3
    assert result[1] == pytest.approx(2000)
    assert result[2] == pytest.approx(900)
    assert result[3] == pytest.approx(1100)

def test_previous_week_comparison(weekly_db):

    weekly_db.execute("""
        INSERT INTO app.food_log (
            user_id,
            food_date,
            product_code,
            product_name,
            portion_grams,
            calories_consumed,
            proteins,
            carbohydrates,
            fat,
            meal_type
        )
        VALUES (
            1, '2026-11-23', '12348',
            'Test Food', 100, 1000,
            20, 100, 30, 'Lunch'
        )
    """)

    result = weekly_db.execute("""
        SELECT
            previous_week_calories,
            difference_from_previous_week
        FROM app.weekly_energy_balance
        WHERE user_id = 1
          AND week_start = '2026-11-23'
    """).fetchone()

    assert result is not None
    assert result[0] == pytest.approx(1100)
    assert result[1] == pytest.approx(-100)

