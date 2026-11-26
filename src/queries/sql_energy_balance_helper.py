GET_DAILY_ENERGY_BALANCE = """
    SELECT *
    FROM app.daily_energy_balance
    WHERE user_id = $user_id
      AND log_date = $log_date
"""

GET_WEEKLY_DAILY_ENERGY_BALANCE = """
    SELECT *
    FROM app.daily_energy_balance
    WHERE user_id = $user_id
      AND log_date BETWEEN $start_date AND $end_date
    ORDER BY log_date
"""

GET_WEEKLY_ENERGY_BALANCE = """
    SELECT *
    FROM app.weekly_energy_balance
    WHERE user_id = $user_id
      AND week_start = $week_start
"""

GET_ENERGY_BALANCE_HISTORY = """
    SELECT *
    FROM app.weekly_energy_balance
    WHERE user_id = $user_id
    ORDER BY week_start DESC
    LIMIT $number_of_weeks
"""