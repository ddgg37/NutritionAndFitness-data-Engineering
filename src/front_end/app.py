import logging
import streamlit as st
import sys
import os

from pathlib import Path
from datetime import date


PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

print(f"Project root: {PROJECT_ROOT}")
print(f"Config exists: {(PROJECT_ROOT / 'config').exists()}")
print(f"Logging module exists: "
      f"{(PROJECT_ROOT / 'config/logging_config.py').exists()}")
print(f"Python paths: {sys.path}")

from config.logging_config import logging_config
from src.front_end.app_controller import (load_daily_activities_in_session,
                                          duckdb_path,                                          
                                          loading_message_title,                                          
                                          get_all_compendium_activities,
                                          select_day,
                                          display_action_buttons,
                                          calendarChartAndSummaries,
                                          initialise_database,
                                          select_environment
                                          )

from src.front_end.energy_balance_controller import (
    show_energy_balance_dashboard
)

st.session_state.deployment = os.getenv("DEPLOYMENT", "local")

# try:
#     deployment = st.secrets.get("DEPLOYMENT", st.session_state.deployment)
# except FileNotFoundError:
#     pass
env = select_environment(st.session_state.deployment)

logging_config.setup_logging(env)
logger = logging.getLogger(__name__)

logger.info(f"Loading environment: {env} - deployment: {st.session_state.deployment}")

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

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Nutrition & Fitness",
        "Weekly Energy Balance"
    ]
)

db_file = duckdb_path(env, st.session_state.deployment)
logger.debug(f"Database file {db_file}")
logger.debug(f"Database file type {type(db_file)}")
logger.info(f"Database exists: {db_file.exists()}")

if st.session_state.deployment == "cloud":
    #This is for Streamlit cloud deployment so that it loads duckdb database from json
    with st.spinner("Initialising Nutrition & Fitness database..."):

        try:
            initialise_database(env, db_file, PROJECT_ROOT)
            logger.info("Initialisation completed")
        except Exception:
            logger.exception("Database initialisation failed")
            st.error("Database initialisation failed")
            st.stop()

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
