import streamlit as st
import duckdb

from calendar import monthrange,month_name
from datetime import date
from config.settings import DB_PATH
from src.meal_recommendation_service import db_generate_food_menu
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler
from src.ActivityLogger import (
    save_activity,
    get_activity_log
)

# --------------------------------------------------
# Generates the energy details
# --------------------------------------------------

def generate_food_menu(env,
    menu_code,
    menu_activity,
    menu_met,
    menu_minutes,
    menu_weight,
    gross_calories
):
    try:        
        st.session_state.menu_request = {
            "activity_code": menu_code,
            "activity_name": menu_activity,
            "met_value": menu_met,
            "duration_minutes": menu_minutes,
            "weight_kg": menu_weight,
            "estimated_calories_burned": gross_calories,
        }

        # Execute the SQL recommendation service
        menu_df = db_generate_food_menu(
            db_path=DB_PATH / f"nutrition_fitness_{env}.duckdb",
            met_value=menu_met,
            weight_kg=menu_weight,
            duration_minutes=menu_minutes,
            baseline_kcal=gross_calories
        )

        # Store the result in Streamlit session state
        st.session_state.menu_recommendations = menu_df

    except (duckdb.Error, ValueError) as exc:            
        DuckDBExceptionHandler.handle_exception(exc)
        st.error(f"Unable to generate menu:")

    request = st.session_state.get("menu_request")
    menu_df = st.session_state.get("menu_recommendations")

    if request is not None:

        st.divider()
        st.subheader("Your daily nutrition targets")

        st.write(f"**Exercise:** {request['activity_name']}")
        st.write(f"**Duration:** {request['duration_minutes']} minutes")
        st.write(f"**Weight:** {request['weight_kg']} kg")

    if menu_df is not None:
        st.dataframe(
            menu_df,
            hide_index=True,
            width='stretch'
        )  
      
# --------------------------------------------------
# Save activity in DB
# --------------------------------------------------

def create_save_button(env,
    selected_code,
    selected_date,
    duration_minutes,
    weight_kg,
    calories
):

    try:
        activity_id = save_activity(
            db_path=DB_PATH / f"nutrition_fitness_{env}.duckdb",
            activity_code=selected_code,
            activity_date=selected_date,
            duration_minutes=duration_minutes,
            weight_kg=weight_kg,
            calories_burned=calories
        )

        st.session_state.save_message = (
            f"Activity saved successfully "
            f"(ID: {activity_id})"
        )

        # Refresh calendar and monthly metrics.
        st.rerun()

    except (duckdb.Error, ValueError) as exc:
        st.error(f"Unable to save activity: {exc}")


def selected_day_activity_summary(
        activity_log
):
          
    if activity_log.empty:
        st.info("No activities recorded for this date.")

    else:
        total_calories = activity_log[
            "calories_burned"
        ].sum()

        total_minutes = activity_log[
            "duration_minutes"
        ].sum()

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Daily duration",
                f"{total_minutes} min"
            )

        with col2:
            st.metric(
                "Daily calories",
                f"{total_calories:.1f} kcal"
            )

        #I removed a couple of columns and rename the headers
        st.dataframe(
            activity_log,
            column_config={
                "activity_log_id": None,
                "activity_date": None,
                "major_heading": "Activity Category",
                "activity_description": "Activity",
                "duration_minutes": "Duration (min)",
                "weight_kg": "Weight (kg)",
                "met_value": "MET",
                "calories_burned": st.column_config.NumberColumn(
                    "Calories Burned (kcal)",
                    format="%.1f"
                )
            },
            hide_index=True,
            width="stretch"
        )

# --------------------------------------------------
# Calendar navidation 
# --------------------------------------------------

def calendar_navigation():
    nav_left, nav_title, nav_right = st.columns(
        [1, 4, 1]
    )

    with nav_left:
        if st.button(
            "◀ Previous",
            width='stretch'
        ):
            change_month(-1)
            st.rerun()

    with nav_title:
        st.markdown(
            f"### {month_name[st.session_state.calendar_month]} "
            f"{st.session_state.calendar_year}"
        )

    with nav_right:
        if st.button(
            "Next ▶",
            width='stretch'
        ):
            change_month(1)
            st.rerun()


    year = st.session_state.calendar_year
    month = st.session_state.calendar_month

# --------------------------------------------------
# Calendar navigation
# --------------------------------------------------

def change_month(offset: int):
    """Navigate to the previous or next month."""

    year = st.session_state.calendar_year
    month = st.session_state.calendar_month + offset

    if month < 1:
        month = 12
        year -= 1

    elif month > 12:
        month = 1
        year += 1

    st.session_state.calendar_year = year
    st.session_state.calendar_month = month

    # Select the first day of the new month.
    st.session_state.selected_date = date(year, month, 1)


# --------------------------------------------------
# Top panel with monthly activity details summary
# --------------------------------------------------

def monthly_activity_summary(monthly_totals):
    st.markdown("#### Monthly activity summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Calories burned",
            f"{monthly_totals['calories']:,.1f} kcal"
        )

    with col2:
        st.metric(
            "Total activities",
            monthly_totals["activities"]
        )

    with col3:
        st.metric(
            "Active days",
            monthly_totals["active_days"]
        )

    with col4:
        st.metric(
            "Total duration",
            f"{monthly_totals['minutes']} min"
        )

# --------------------------------------------------
# DuckDB: Daily activity summary
# --------------------------------------------------

def get_month_activity_summary(
    db_path,
    year: int,
    month: int
) -> dict:
    """
    Retrieve daily totals for the selected month.
    Days without activities are added with zero values.
    """

    first_day = date(year, month, 1)
    days_in_month = monthrange(year, month)[1]

    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)

    # Initialise every date, including empty days.
    summary = {
        date(year, month, day): {
            "count": 0,
            "minutes": 0,
            "calories": 0.0
        }
        for day in range(1, days_in_month + 1)
    }

    try:
        conn = duckdb.connect(
            str(db_path),
            read_only=True
        )
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise

    try:
        rows = conn.execute("""
            SELECT
                activity_date,
                total_activities,
                total_minutes,
                total_calories
            FROM app.daily_activity_summary
            WHERE activity_date >= ?
              AND activity_date < ?
            ORDER BY activity_date
        """, [first_day, next_month]).fetchall()

    finally:
        conn.close()

    for row in rows:
        activity_date = row[0]

        summary[activity_date] = {
            "count": int(row[1]),
            "minutes": int(row[2] or 0),
            "calories": float(row[3] or 0)
        }

    return summary

# --------------------------------------------------
# DuckDB: Monthly activity summary
# --------------------------------------------------

def get_monthly_totals(
    db_path,
    year: int,
    month: int
) -> dict:
    """Retrieve total activities and calories for a month."""

    first_day = date(year, month, 1)

    try:
        conn = duckdb.connect(
            str(db_path),
            read_only=True
        )
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise

    try:
        row = conn.execute("""
            SELECT
                total_activities,
                active_days,
                total_minutes,
                total_calories
            FROM app.monthly_activity_summary
            WHERE activity_month = ?
        """, [first_day]).fetchone()

    finally:
        conn.close()

    # No activities recorded for the month.
    if row is None:
        return {
            "activities": 0,
            "active_days": 0,
            "minutes": 0,
            "calories": 0.0
        }

    return {
        "activities": int(row[0]),
        "active_days": int(row[1]),
        "minutes": int(row[2] or 0),
        "calories": float(row[3] or 0)
    }

# --------------------------------------------------
# To load all the activities in selected date
# --------------------------------------------------

def load_daily_activities(db_path, selected_date):
    """
    Load all activities for the selected date
    and store them in Streamlit session state.
    """

    activity_log = get_activity_log(
        db_path,
        selected_date
    )

    st.session_state.daily_activities = activity_log
    st.session_state.daily_activities_date = selected_date

    return activity_log
