
import logging
import streamlit as st

from datetime import date
from config.logging_config import LoggingConfig
from src.front_end.app_controller import (monthly_activity_summary,
                                          calendar_navigation,                                          
                                          load_daily_activities_in_session,
                                          duckdb_path,                                          
                                          loading_message_title,                                          
                                          get_all_compendium_activities,
                                          select_day,
                                          render_calendar,
                                          monthly_daily_activity_summary,
                                          daily_activity_summary,
                                          right_hand_chart,
                                          display_action_buttons,
                                          calendarChartAndSummaries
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

st.markdown("""
    <style>
        [data-testid="stDataFrame"] button[aria-label="Download as CSV"],
        [data-testid="stDataFrame"] button[aria-label="Show/hide columns"],
        [data-testid="stDataFrame"] button[aria-label="Search"] {
            display: none !important;
        }
    </style>
""", unsafe_allow_html=True)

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


    display_action_buttons(db_file, env, activities)
    calendarChartAndSummaries(db_file)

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

