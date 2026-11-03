"""We are adding an activity from the Front-End to the Database"""

def add_activity(con, activity_date, activity_code, duration_minutes, weight_kg):
    con.execute("""
        INSERT INTO app.activity_log (
            activity_date,
            activity_code,
            duration_minutes,
            weight_kg
        )
        VALUES (?, ?, ?, ?)
    """, [
        activity_date,
        activity_code,
        duration_minutes,
        weight_kg
    ])