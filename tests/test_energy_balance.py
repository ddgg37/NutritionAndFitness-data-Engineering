import pytest

from tests.conf_test import energy_db

@pytest.mark.parametrize(
    "log_date, expected_food, expected_exercise, expected_balance",
    [
        ("2026-11-20", 1200, 400, 800),
        ("2026-11-21", 800, 300, 500),
        ("2026-11-22", 0, 200, -200),
    ]
)
def test_daily_energy_balance(
    energy_db,
    log_date,
    expected_food,
    expected_exercise,
    expected_balance
):
    result = energy_db.execute("""
        SELECT
            calories_consumed,
            exercise_calories,
            calories_after_exercise
        FROM app.daily_energy_balance
        WHERE user_id = 1
          AND log_date = ?
    """, [log_date]).fetchone()

    assert result is not None
    assert result[0] == pytest.approx(expected_food)
    assert result[1] == pytest.approx(expected_exercise)
    assert result[2] == pytest.approx(expected_balance)
    