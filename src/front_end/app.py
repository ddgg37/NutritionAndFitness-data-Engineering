
import logging
import streamlit as st
import pandas as pd
import altair as alt

from datetime import date
from calendar import monthrange, month_name
from config.logging_config import LoggingConfig
from src.front_end.app_controller import (record_activity_dialog,
                                          selected_day_activity_summary,
                                          monthly_activity_summary,
                                          calendar_navigation,                                          
                                          load_daily_activities_in_session,
                                          duckdb_path,
                                          user_profile_dialog,
                                          loading_message_title,
                                          generate_meal_recommendations_dialog,
                                          get_activity_summary,
                                          get_all_compendium_activities,
                                          select_day,
                                          fill_in_calendar,
                                          draw_calendar
                                          )
from src.services.activity_logger_service import (    
    get_activity_log
)
from src.front_end.energy_balance_controller import (
    show_energy_balance_dashboard
)

st.set_page_config(
    page_title="Nutrition & Fitness",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# Main application
# --------------------------------------------------

loading_message_title()

env = st.sidebar.radio(
    "Environment",
    ["dev", "prod"]
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Nutrition & Fitness",
        "Weekly Energy Balance"
    ]
)

LoggingConfig.setupLogging(env)
logger = logging.getLogger(__name__)

db_file = duckdb_path(env)
logger.debug(f"Database file {db_file}")
logger.debug(f"Database file type {type(db_file)}")

if page == "Nutrition & Fitness":

    activities = get_all_compendium_activities(db_file)

    # --------------------------------------------------
    # Session state
    # --------------------------------------------------

    today = date.today()

    if "selected_date" not in st.session_state:
        select_day(today)

    if "calendar_year" not in st.session_state:
        st.session_state.calendar_year = today.year

    if "calendar_month" not in st.session_state:
        st.session_state.calendar_month = today.month

    if "save_message" not in st.session_state:
        st.session_state.save_message = None

    if (
        "daily_activities" not in st.session_state
        or st.session_state.get("daily_activities_date") != st.session_state.selected_date
    ):
        st.session_state.daily_activities = load_daily_activities_in_session(
                db_file,
                st.session_state.selected_date
            )

    # --------------------------------------------------
    # Main screen buttons
    # --------------------------------------------------

    empty_col, record_col, menu_col, profile_col, empty_col = st.columns(
        [1, 1, 1, 1, 1],
        gap="small"
    )
    with record_col:
        if st.button("🏃 Record an activity", type="primary", key="open_activity_dialog", width="stretch"):
            record_activity_dialog(db_file, env, activities)
    with menu_col:
        if st.button("🍽️ Get menu suggestions", type="primary", key="open_daily_menu_dialog", width="stretch"):        
            generate_meal_recommendations_dialog(db_file, st.session_state.selected_date, env)

    with profile_col:
        if st.button("👤 User Profile", type="primary", key="open_profile_dialog", width="stretch"):
            user_profile_dialog(db_file)
        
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
            draw_calendar(
                week_start,
                first_weekday,
                days_in_month,
                activity_summary
            )

    #----------------------------------------------------------
    # It sets up the calendar data for fill_in_calendar
    #---------------------------------------------------------
    def draw_calendar(
            week_start,
            first_weekday,
            days_in_month,
            activity_summary
    ):
        columns = st.columns(7, gap="small")

        for weekday_index in range(7):

            cell_index = week_start + weekday_index
            day_number = cell_index - first_weekday + 1

            with columns[weekday_index]:

                if not (1 <= day_number <= days_in_month):
                    st.empty()
                    continue

                current_date = date(st.session_state.calendar_year, 
                                    st.session_state.calendar_month, 
                                    day_number
                                    )                
                
                summary = activity_summary.get(
                    current_date,
                    {"count": 0, "minutes": 0, "calories": 0.0}
                )

                logger.debug(
                    f"CURRENT DATE: {current_date} - "
                    f"count: {summary['count']} - "
                    f"minutes: {summary['minutes']} - "
                    f"calories: {summary['calories']}"
                )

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

                fill_in_calendar(is_today,current_date,is_selected,day_number,count,calories)

    def daily_activity_summary():

        st.subheader("Day activities summary")

        try:
            activity_log = get_activity_log(
                db_file,
                st.session_state.selected_date
            )

            selected_day_activity_summary(activity_log)

        except Exception:
            logger.exception("An unexpected error occurred")
            st.error("An unexpected error occurred")
            st.stop()      

    # --------------------------------------------------
    # Monthly calendar (left) and daily calories chart (right)
    # --------------------------------------------------

    def right_hand_chart(daily_summary):

        #with chart_col:
        st.markdown("#### Monthly calories burned")

        # The daily summary includes all calendar dates, including zero-activity days.
        chart_data = pd.DataFrame([
            {
                "day": day.day,
                "date": day.strftime("%d %B %Y"),
                "calories": float(values["calories"]),
                "activities": int(values["count"]),
            }
            for day, values in sorted(daily_summary.items())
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
        st.caption(f"Daily calories for {month_name[st.session_state.calendar_month]} {st.session_state.calendar_year}. Days without activities are shown as zero.")    

    # --------------------------------------------------
    # Load monthly totals and daily metrics
    # --------------------------------------------------
    def monthly_daily_activity_summary():

        try:
            logger.debug(f" monthly_activity_details - SELECTED DATE: {st.session_state.selected_date} ")

            activity_summary = get_activity_summary(
                db_file,
                st.session_state.calendar_year,
                st.session_state.calendar_month
            )

            daily_summary = activity_summary["daily"]
            monthly_summary = activity_summary["monthly"]

            logger.debug(f"AFTER monthly_totals {monthly_summary} ")

            return daily_summary,monthly_summary
        except Exception:
            logger.exception("An unexpected error occurred")
            st.error("An unexpected error occurred")
            st.stop()

    # --------------------------------------------------
    # Display saved confirmation
    # --------------------------------------------------

    if st.session_state.save_message:
        st.success(st.session_state.save_message)
        st.session_state.save_message = None

    daily_summary,monthly_summary = monthly_daily_activity_summary()

    # Activity history for the selected day, below the chart.
    st.info(
        f"#### Activities:  "
        f"{st.session_state.selected_date.strftime('%d %B %Y')}")

    month_activies_col, daily_activies_col = st.columns([4, 4], gap="large")

    with month_activies_col:
        with st.container(border=True):
            monthly_activity_summary(monthly_summary)

    with daily_activies_col:
        with st.container(border=True):
            daily_activity_summary()

    calendar_col, chart_col = st.columns([5, 3], gap="large")

    with calendar_col:
        with st.container(border=True):
            calendar_navigation()
            render_calendar(
                st.session_state.calendar_year, 
                st.session_state.calendar_month, 
                daily_summary
            )

    with chart_col:
        with st.container(border=True):
            right_hand_chart(daily_summary)

elif page == "Weekly Energy Balance":
    #----------------------------------
    # to show the energy balanace panel
    #----------------------------------
    logger.debug(f"Database file {db_file}")
    logger.debug(f"Database file type {type(db_file)}")
    show_energy_balance_dashboard(
        db_file=db_file,
        user_id=1,
        env=env
    )        

