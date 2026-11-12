
import logging
import duckdb
import streamlit as st
import pandas as pd
import altair as alt

from datetime import date
from calendar import monthrange, month_name
from config.LoggingConfig import LoggingConfig
from src.front_end.app_controller import generate_food_menu,create_save_button
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler
from config.settings import DB_PATH
from src.ActivityLogger import (
    get_activities,
    calculate_calories,
    get_activity_log,
)

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Nutrition & Fitness",
    page_icon="🏃",
    layout="wide"
)


# --------------------------------------------------
# Session state
# --------------------------------------------------

today = date.today()

if "selected_date" not in st.session_state:
    st.session_state.selected_date = today

if "calendar_year" not in st.session_state:
    st.session_state.calendar_year = today.year

if "calendar_month" not in st.session_state:
    st.session_state.calendar_month = today.month

if "save_message" not in st.session_state:
    st.session_state.save_message = None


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


def select_day(selected_day: date):
    """Select a calendar day."""

    st.session_state.selected_date = selected_day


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
# Render monthly calendar
# --------------------------------------------------

def render_calendar(
    year: int,
    month: int,
    activity_summary: dict
):
    """Display a monthly calendar with styled day cards."""

    st.html("""
        <style>
            .st-key-calendar_today {
                background-color: #ADD8E6;
            }
        </style>
    """)

    first_weekday, days_in_month = monthrange(year, month)

    weekdays = [
        "Mon", "Tue", "Wed", "Thu",
        "Fri", "Sat", "Sun"
    ]

    # Weekday headings
    columns = st.columns(7, gap="small")

    for col, weekday in zip(columns, weekdays):
        with col:
            st.markdown(
                f"<div style='text-align:center;"
                f"font-weight:600'>{weekday}</div>",
                unsafe_allow_html=True
            )

    total_cells = (
        (first_weekday + days_in_month + 6) // 7
    ) * 7

    for week_start in range(0, total_cells, 7):

        columns = st.columns(7, gap="small")

        for weekday_index in range(7):

            cell_index = week_start + weekday_index
            day_number = cell_index - first_weekday + 1

            with columns[weekday_index]:

                if not (1 <= day_number <= days_in_month):
                    st.empty()
                    continue

                current_date = date(year, month, day_number)

                summary = activity_summary[current_date]

                is_selected = (
                    current_date ==
                    st.session_state.selected_date
                )

                is_today = current_date == date.today()

                count = summary["count"]
                calories = summary["calories"]

                # Card colours
                border_color = (
                    "#3b82f6" if is_selected else "#d1d5db"
                )

                background = (
                    "rgba(59,130,246,0.08)"
                    if is_selected else "transparent"
                )

                activity_color = (
                    "#16a34a" if count > 0 else "#9ca3af"
                )

                today_label = " • Today" if is_today else ""

                with st.container(
                    border=True,
                    key=(
                        "calendar_today"
                        if is_today
                        else f"calendar_day_{current_date.isoformat()}"
                    ),
                ):

                    st.html(
                        f"""
                        <div style="font-size:23px; font-weight:700;">
                            {day_number}
                        </div>
                        <div style="font-size:12px; color:#16a34a;">
                            {count} activities
                        </div>
                        <div style="font-size:12px; color:#888;">
                            {calories:,.0f} kcal
                        </div>
                        """
                    )
                    if st.button(
                        "Selected" if is_selected else "Select",
                        key=f"calendar_{current_date.isoformat()}",
                        width='stretch',
                        type="primary" if is_selected else "secondary"
                    ):
                        select_day(current_date)
                        st.rerun()


# --------------------------------------------------
# Main application
# --------------------------------------------------

st.title("Nutrition & Fitness")
st.subheader("Activity Logger")

env = st.sidebar.selectbox(
    "Environment",
    ["dev", "prod"]
)

DUCKDB_DB_PATH = DB_PATH / f"nutrition_fitness_{env}.duckdb"

if not DUCKDB_DB_PATH.is_file():
    st.error(f"Database not found: {DUCKDB_DB_PATH}")
    st.stop()


# --------------------------------------------------
# Load Compendium activities
# --------------------------------------------------

try:
    activities = get_activities(DUCKDB_DB_PATH)

except duckdb.Error as exc:
    st.error(f"Could not load activities: {exc}")
    st.stop()

if not activities:
    st.warning("No fitness activities found in DuckDB.")
    st.stop()


# --------------------------------------------------
# Nutrition menu dialog
# --------------------------------------------------

@st.dialog("Generate nutrition menu", width="large")
def generate_menu_dialog():
    st.write("Select an exercise to estimate energy expenditure and calculate meal targets.")

    menu_categories = sorted({row[1] for row in activities if row[1]})
    menu_category = st.selectbox("Exercise category", menu_categories, key="menu_category")
    menu_activities = {row[0]: row for row in activities if row[1] == menu_category}
    menu_code = st.selectbox(
        "Exercise",
        options=list(menu_activities),
        format_func=lambda code: menu_activities[code][2],
        key="menu_activity",
    )
    menu_met = float(menu_activities[menu_code][3])
    activity = menu_activities[menu_code][2]

    duration_col, weight_col = st.columns(2)
    with duration_col:
        menu_minutes = st.number_input(
            "Duration (minutes)", min_value=1, max_value=1440,
            value=60, step=5, key="menu_duration",
        )
    with weight_col:
        menu_weight = st.number_input(
            "Body weight (kg)", min_value=1.0, max_value=500.0,
            value=70.0, step=0.5, key="menu_weight",
        )   

    # Reuse the project's existing calculation for consistency.
    gross_calories = calculate_calories(menu_met, menu_weight, menu_minutes)

    logger.info(f"calculate_calories {gross_calories}")

    st.metric("Estimated exercise energy expenditure", f"{gross_calories:,.1f} kcal")
    st.caption(f"MET value: {menu_met:g}. This is an estimate, not a dietary target.")

    if st.button(
        "Save activity",
        type="primary"
    ):
        
        logger.info(f"save activity gross calories: {gross_calories}")

        #Save button to store the activity
        create_save_button(env,
            menu_code,
            st.session_state.selected_date,
            st.session_state.menu_duration,
            st.session_state.menu_weight,
            gross_calories
        )

    if st.button(
        "Get menu suggestions", 
        type="secondary"
    ):
        logger.info(f"Get menu suggestions gross calories: {gross_calories}")

        #creates the breakfast, lunch and dinner energy necessary
        generate_food_menu(env,
            menu_code,
            activity,
            menu_met,
            st.session_state.menu_duration,
            st.session_state.menu_weight,
            gross_calories
        )

if st.button("🍽️ Record an activity", type="primary", key="open_menu_dialog"):
    generate_menu_dialog()

# --------------------------------------------------
# Calendar navigation
# --------------------------------------------------

st.divider()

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
# Load daily and monthly totals
# --------------------------------------------------

try:
    month_summary = get_month_activity_summary(
        DUCKDB_DB_PATH,
        year,
        month
    )

    monthly_totals = get_monthly_totals(
        DUCKDB_DB_PATH,
        year,
        month
    )

except duckdb.Error as exc:
    st.error(f"Unable to load calendar: {exc}")
    st.stop()


# --------------------------------------------------
# Monthly summary metrics
# --------------------------------------------------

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
# Monthly calendar (left) and daily calories chart (right)
# --------------------------------------------------

selected_date = st.session_state.selected_date
st.info(f"Selected date: {selected_date.strftime('%A %d %B %Y')}")

calendar_col, chart_col = st.columns([3, 2], gap="large")

with calendar_col:
    st.markdown("#### Activity calendar")
    render_calendar(year, month, month_summary)

with chart_col:
    st.markdown("#### Monthly calories burned")

    # The daily summary includes all calendar dates, including zero-activity days.
    chart_data = pd.DataFrame([
        {
            "day": day.day,
            "date": day.strftime("%d %B %Y"),
            "calories": float(values["calories"]),
            "activities": int(values["count"]),
        }
        for day, values in sorted(month_summary.items())
    ])

    chart = (
        alt.Chart(chart_data)
        .mark_bar(color="#16a34a", cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("day:O", title="Day of month", axis=alt.Axis(labelAngle=0, labelOverlap=True)),
            y=alt.Y("calories:Q", title="Calories burned (kcal)", scale=alt.Scale(domainMin=0)),
            tooltip=[
                alt.Tooltip("date:N", title="Date"),
                alt.Tooltip("activities:Q", title="Activities"),
                alt.Tooltip("calories:Q", title="Calories (kcal)", format=",.1f"),
            ],
        )
        .properties(height=360)
    )
    st.altair_chart(chart, width='stretch')
    st.caption(f"Daily calories for {month_name[month]} {year}. Days without activities are shown as zero.")

    st.divider()
    # Activity history for the selected day, below the chart.
    st.subheader(
        f"Activities for "
        f"{selected_date.strftime('%d %B %Y')}"
    )

    try:
        activity_log = get_activity_log(
            DUCKDB_DB_PATH,
            selected_date
        )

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

            st.dataframe(
                activity_log,
                hide_index=True,
                width='stretch'
            )

    except duckdb.Error as exc:
        st.error(f"Unable to retrieve activity log: {exc}")


# --------------------------------------------------
# Display saved confirmation
# --------------------------------------------------

if st.session_state.save_message:
    st.success(st.session_state.save_message)
    st.session_state.save_message = None

