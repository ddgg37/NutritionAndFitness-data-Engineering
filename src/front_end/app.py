
import logging
import duckdb
import streamlit as st
import pandas as pd
import altair as alt

from datetime import date
from calendar import monthrange, month_name
from config.LoggingConfig import LoggingConfig
from src.front_end.app_controller import (generate_food_menu, 
                                          create_save_button,
                                          selected_day_activity_summary,
                                          monthly_activity_summary,
                                          get_month_activity_summary,
                                          get_monthly_totals,
                                          calendar_navigation,                                          
                                          load_daily_activities
                                          )
from src.meal_recommendation_service import get_meal_recommendations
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
    layout="wide",
    initial_sidebar_state="collapsed"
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


def select_day(selected_day: date):
    """Select a calendar day."""

    st.session_state.selected_date = selected_day

def get_selected_day_activities():

    selected_date = st.session_state.selected_date

    if (
        "daily_activities" not in st.session_state
        or st.session_state.get("daily_activities_date") != selected_date
    ):
        return load_daily_activities(
            DUCKDB_DB_PATH,
            selected_date
        )

    return st.session_state.daily_activities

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
# DuckDB: Exercise totals for the selected date
# --------------------------------------------------

def get_selected_day_exercise(db_path, selected_date: date) -> dict:
    """Return saved exercise totals for one date, including empty days."""
    with duckdb.connect(str(db_path), read_only=True) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_activities,
                COALESCE(SUM(duration_minutes), 0) AS total_minutes,
                COALESCE(SUM(calories_burned), 0) AS total_calories_burned
            FROM app.activity_log
            WHERE activity_date = ?
        """, [selected_date]).fetchone()

    return {
        "total_activities": int(row[0]),
        "total_minutes": int(row[1]),
        "total_calories_burned": float(row[2]),
    }


# --------------------------------------------------
# Dialog 1: Record an activity for the selected day
# --------------------------------------------------

@st.dialog("Record an activity", width="large")
def generate_menu_dialog():
    selected_date = st.session_state.selected_date
    st.write(f"Record exercise for **{selected_date:%A %d %B %Y}**.")

    menu_categories = sorted({row[1] for row in activities if row[1]})
    menu_category = st.selectbox(
        "Exercise category", menu_categories, key="menu_category"
    )
    menu_activities = {
        row[0]: row for row in activities if row[1] == menu_category
    }
    menu_code = st.selectbox(
        "Exercise",
        options=list(menu_activities),
        format_func=lambda code: menu_activities[code][2],
        key="menu_activity",
    )
    menu_met = float(menu_activities[menu_code][3])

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

    gross_calories = calculate_calories(menu_met, menu_weight, menu_minutes)
    st.metric("Estimated exercise energy expenditure", f"{gross_calories:,.1f} kcal")
    st.caption(f"MET value: {menu_met:g}. Exercise energy is not a full-day dietary target.")

    if st.button("Save activity", type="primary", key="save_menu_activity"):
        try:
            create_save_button(
                env,
                menu_code,
                selected_date,
                menu_minutes,
                menu_weight,
                gross_calories,
            )
        except (duckdb.Error, ValueError) as exc:
            logger.exception("Unable to save activity")
            st.error(f"Unable to save activity: {exc}")
        else:
            st.session_state.save_message = (
                f"Activity saved for {selected_date:%d %B %Y}."
            )
            # Full rerun closes the dialog and reloads calendar and chart data.
            st.rerun()


# --------------------------------------------------
# Dialog 2: Generate a menu from ALL saved activities
# --------------------------------------------------

@st.dialog("Daily nutrition menu", width="large")
def daily_menu_dialog():
    selected_date = st.session_state.selected_date

    # Retrieve activities for the selected day
    activities = load_daily_activities(
        DUCKDB_DB_PATH,
        selected_date
    )

    st.subheader(
        f"Activities for {selected_date.strftime('%d %B %Y')}"
    )

    if activities.empty:
        st.info("No activities recorded for this date.")
        return

    total_calories = activities["calories_burned"].sum()
    total_minutes = activities["duration_minutes"].sum()

    st.metric(
        "Total daily exercise calories",
        f"{total_calories:,.1f} kcal"
    )

    st.metric(
        "Total exercise duration",
        f"{total_minutes:,.0f} min"
    )

    #Rename the columns
    st.dataframe(
        activities,
        column_config={
            "activity_log_id": None,
            "activity_date": None,
            "major_heading": "Activity Category",
            "activity_description": "Activity",
            "duration_minutes": "Duration (min)",
            "weight_kg": "Weight (kg)",
            "met_value": "MET",
            "calories_burned": "Calories (kcal)"
        },
        hide_index=True,
        width="stretch"
    )

    #-----------------------------------------------
    #Menu suggestion
    #-----------------------------------------------

    total_activities = len(activities)

    gross_calories = (
        float(activities["calories_burned"].sum())
        if not activities.empty else 0.0
    )

    # Exercise calories above resting expenditure.
    # Assumes calories_burned = MET * weight * hours.
    net_calories = (
        float(
            (
                (activities["met_value"].clip(lower=1.0) - 1.0) #Any value below 1 becomes 1
                * activities["weight_kg"]
                * activities["duration_minutes"]
                / 60.0
            ).sum()
        )
        if not activities.empty else 0.0
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Activities", total_activities)

    with col2:
        st.metric(
            "Exercise calories",
            f"{gross_calories:,.1f} kcal"
        )

    baseline_kcal = st.number_input(
        "Daily baseline calories (kcal)",
        min_value=1000,
        max_value=5000,
        value=2200,
        step=100
    )

    daily_target = baseline_kcal + net_calories

    st.metric(
        "Estimated daily calorie target",
        f"{daily_target:,.0f} kcal"
    )

    # Prototype meal distribution
    meal_targets = pd.DataFrame([
        {
            "meal_type": "Breakfast",
            "target_kcal": round(daily_target * 0.25)
        },
        {
            "meal_type": "Lunch",
            "target_kcal": round(daily_target * 0.35)
        },
        {
            "meal_type": "Dinner",
            "target_kcal": round(daily_target * 0.40)
        }
    ])

    if st.button(
        "Generate meal recommendations",
        type="primary",
        key="generate_daily_recommendations"
    ):
        try:
            recommendations = get_meal_recommendations(
                DUCKDB_DB_PATH,
                meal_targets
            )

            st.session_state.daily_menu_result = recommendations
            st.session_state.daily_menu_date = selected_date
            st.session_state.daily_menu_target = daily_target

        except duckdb.Error as exc:
            st.error(f"Unable to generate recommendations")
            DuckDBExceptionHandler.handle_exception(exc)
            raise
            

    # Only display recommendations for the current date and target
    if (
        "daily_menu_result" in st.session_state
        and st.session_state.get("daily_menu_date") == selected_date
        and st.session_state.get("daily_menu_target") == daily_target
    ):
        recommendations = st.session_state.daily_menu_result

        breakfast_tab, lunch_tab, dinner_tab = st.tabs([
            "🥣 Breakfast",
            "🥗 Lunch",
            "🍽️ Dinner"
        ])

        for tab, meal_type in zip(
            [breakfast_tab, lunch_tab, dinner_tab],
            ["Breakfast", "Lunch", "Dinner"]
        ):
            with tab:

                target = meal_targets.loc[
                    meal_targets["meal_type"] == meal_type,
                    "target_kcal"
                ].iloc[0]

                st.metric(
                    f"{meal_type} target",
                    f"{target:,.0f} kcal"
                )

                meal_df = recommendations[
                    recommendations["meal_type"] == meal_type
                ]

                if meal_df.empty:
                    st.info("No suitable products found.")
                else:
                    st.dataframe(
                        meal_df,
                        column_config={
                            "meal_type": None,
                            "target_kcal": None,
                            "product_name": "Product",
                            "portion_grams": "Portion (g)",
                            "portion_kcal": "Calories (kcal)",
                            "portion_proteins": "Protein (g)",
                            "portion_carbohydrates": "Carbs (g)",
                            "portion_fat": "Fat (g)",
                            "calorie_difference": "Difference (kcal)"
                        },
                        hide_index=True,
                        width="stretch"
                    )

# --------------------------------------------------
# Main screen buttons
# --------------------------------------------------

record_col, menu_col, empty_col = st.columns(
    [1.3, 1.5, 5],
    gap="small"
)

with record_col:
    if st.button("🏃 Record an activity", type="primary", key="open_activity_dialog"):
        generate_menu_dialog()
with menu_col:
    if st.button("🍽️ Get menu suggestions", type="primary", key="open_daily_menu_dialog"):
        daily_menu_dialog()

# --------------------------------------------------
# Calendar navigation
# --------------------------------------------------

st.divider()

calendar_navigation()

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

monthly_activity_summary(monthly_totals)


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

        selected_day_activity_summary(activity_log)
    except duckdb.Error as exc:
        st.error(f"Unable to retrieve activity log: {exc}")


# --------------------------------------------------
# Display saved confirmation
# --------------------------------------------------

if st.session_state.save_message:
    st.success(st.session_state.save_message)
    st.session_state.save_message = None
