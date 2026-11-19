import streamlit as st
import duckdb
import logging
import time
import pandas as pd

from pathlib import Path
from calendar import monthrange
from datetime import date
from src.queries.sql_helper import GET_MONTHLY_ACTIVITY_SUMMARY
from config.settings import DB_PATH,SEDENTARY_ACTIVITY_FACTOR
from src.services.meal_recommendation_service import (    
    get_meal_recommendations_service
)
from src.services.user_profile_service import (get_user_profile_service,
    save_user_profile,
    get_user_baseline_service
)
from src.services.activity_logger_service import (
    save_activity,
    get_all_activities,
    calculate_calories,
    get_activity_log
)

logger = logging.getLogger(__name__)

#To get the dev or production duckdb database
def duckdb_path(env: str) -> Path: 
    logger.debug(f"Current environment {env}")
    db_location = DB_PATH / f"nutrition_fitness_{env}.duckdb"
    if not db_location.is_file():
        st.error(f"Database not found: {db_location}")
        st.stop()
    return db_location

#returns all Compendium activities
def get_all_compendium_activities(db_file):
    try:
        #all available Compendium activities.
        return get_all_activities(db_file)

    except duckdb.Error:
        logger.exception("Could not load activities")
        st.error("Could not load activities")
        st.stop()
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()    

    if not activities:
        logger.warning("No fitness activities found")
        st.warning("No fitness activities found")
        st.stop()

# --------------------------------------------------
# loading spinner
# --------------------------------------------------

def loading_message_title():
     
    left, center, right = st.columns([4, 3, 4])

    with center:
        st.title("Nutrition & Fitness")
        with st.spinner("Loading Nutrition & Fitness...", show_time=True):
            time.sleep(3)  # Simulates loading



# --------------------------------------------------
# Generates the energy details
# --------------------------------------------------

# def generate_food_menu(db_file,
#     menu_code,
#     menu_activity,
#     menu_met,
#     menu_minutes,
#     menu_weight,
#     gross_calories
# ):
#     try:        
#         st.session_state.menu_request = {
#             "activity_code": menu_code,
#             "activity_name": menu_activity,
#             "met_value": menu_met,
#             "duration_minutes": menu_minutes,
#             "weight_kg": menu_weight,
#             "estimated_calories_burned": gross_calories,
#         }

#         # Execute the SQL recommendation service
#         menu_df = db_generate_food_menu(
#             db_path=db_file,
#             met_value=menu_met,
#             weight_kg=menu_weight,
#             duration_minutes=menu_minutes,
#             baseline_kcal=gross_calories
#         )

#         # Store the result in Streamlit session state
#         st.session_state.menu_recommendations = menu_df

#     except duckdb.Error:   
#         logger.exception("Problems generating menu")     
#         st.error("Unable to generate menu")
#         st.stop()
#     except Exception:
#         logger.exception("An unexpected error occurred")
#         st.error("An unexpected error occurred")
#         st.stop()  

#     request = st.session_state.get("menu_request")
#     menu_df = st.session_state.get("menu_recommendations")

#     if request is not None:

#         st.divider()
#         st.subheader("Your daily nutrition targets")

#         st.write(f"**Exercise:** {request['activity_name']}")
#         st.write(f"**Duration:** {request['duration_minutes']} minutes")
#         st.write(f"**Weight:** {request['weight_kg']} kg")

#     if menu_df is not None:
#         st.dataframe(
#             menu_df,
#             hide_index=True,
#             width='stretch'
#         )  
      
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
            db_path=duckdb_path(env),
            activity_code=selected_code,
            activity_date=selected_date,
            duration_minutes=duration_minutes,
            weight_kg=weight_kg,
            calories_burned=calories
        )

        logger.debug(f"Activity saved successfully {activity_id}")
        st.session_state.save_message = ("Activity saved successfully")

        # Refresh calendar and monthly metrics.
        st.rerun()

    except duckdb.Error:
        logger.exception("Unable to save activity")
        st.error("Unable to save activity")
        st.stop()
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()  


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

    with nav_right:
        if st.button(
            "Next ▶",
            width='stretch'
        ):
            change_month(1)
            st.rerun()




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
# Calendar: This method provides data to the central calendar, monthly activity chart 
# and daily details summary
# --------------------------------------------------
def get_activity_summary(
    db_file,
    year: int,
    month: int
) -> dict:
    """
    Retrieve daily and monthly activity summaries.
    Executes one DuckDB query for the selected month.
    """

    first_day = date(year, month, 1)
    days_in_month = monthrange(year, month)[1]

    if month == 12:
        last_day = date(year + 1, 1, 1)
    else:
        last_day = date(year, month + 1, 1)

    # Initialise daily summary with zero values.
    daily = {
        date(year, month, day): {
            "count": 0,
            "minutes": 0,
            "calories": 0.0
        }
        for day in range(1, days_in_month + 1)
    }

    # Initialise monthly totals.
    monthly = {
        "count": 0,
        "activities": 0,
        "active_days": 0,
        "minutes": 0,
        "calories": 0.0
    }

    try:
        conn = duckdb.connect(
            str(db_file),
            read_only=True
        )
    except duckdb.Error:
        logger.exception("There are problems retrieving activity info")
        st.error("There are problems retrieving activity info")
        st.stop()
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()  

    try:
        rows = conn.execute(
            GET_MONTHLY_ACTIVITY_SUMMARY,
            [first_day, last_day]
        ).fetchall()
    finally:
        conn.close()

    for row in rows:
        activity_date = row[0]
        count = int(row[1] or 0)
        active_days = int(row[2] or 0)
        minutes = int(row[3] or 0)
        calories = float(row[4] or 0)

        # Daily information
        daily[activity_date] = {
            "count": count,
            "minutes": minutes,
            "calories": calories
        }

        # Monthly totals
        monthly["count"] += count
        monthly["activities"] += count
        monthly["active_days"] += active_days
        monthly["minutes"] += minutes
        monthly["calories"] += calories

    monthly["calories"] = round(monthly["calories"], 1)

    logger.debug(
        "Activity summary: %s-%02d - %s",
        year,
        month,
        monthly
    )

    return {
        "daily": daily,
        "monthly": monthly
    }

#-------------------------------------------------
# To select a day in the calendar
#-------------------------------------------------
def select_day(selected_day: date):
    """Select a calendar day."""
    st.session_state.selected_date = selected_day

#----------------------------------------------------------
# Calendar: It sets up the calendar data for fill_in_calendar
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


#------------------------------------------------------------
#  Calendar: It fills the days, activities and calories in each day box
#------------------------------------------------------------
def fill_in_calendar(
        is_today,
        current_date,
        is_selected,
        day_number,
        count,
        calories
):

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
# Top panel with monthly activity details summary
# --------------------------------------------------

def monthly_activity_summary(monthly_totals):
    st.subheader("Monthly activity summary")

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
# Daily activity summary
# --------------------------------------------------

#def get_selected_month_exercise(db_path, selected_date):
#    get_selected_month_exercise_service(db_path, selected_date)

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


# --------------------------------------------------
# Dialog 1: Record an activity for the selected day
# --------------------------------------------------

@st.dialog("Record an activity", width="large")
def generate_menu_dialog(
    env,
    activities
):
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
        except duckdb.Error:
            logger.exception("Unable to save activity")
            st.error("Unable to save activity")
            st.stop()
        except Exception:
            logger.exception("An unexpected error occurred")
            st.error("An unexpected error occurred")
            st.stop()  
        else:
            logger.debug(f"Activity saved for {selected_date:%d %B %Y}")
            st.session_state.save_message = (
                f"Activity saved for {selected_date:%d %B %Y}"
            )
            # Full rerun closes the dialog and reloads calendar and chart data.
            st.rerun()


# --------------------------------------------------
# Dialog 2: Generate a menu from ALL saved activities
# --------------------------------------------------

# @st.dialog("Daily nutrition menu", width="large")
# def daily_menu_dialog(db_path):
#     selected_date = st.session_state.selected_date

#     # Retrieve activities for the selected day
#     activities = load_daily_activities(
#         db_path,
#         selected_date
#     )

#     st.subheader(
#         f"Activities for {selected_date.strftime('%d %B %Y')}"
#     )

#     if activities.empty:
#         st.info("No activities recorded for this date.")
#         return

#     total_calories = activities["calories_burned"].sum()
#     total_minutes = activities["duration_minutes"].sum()

#     st.metric(
#         "Total daily exercise calories",
#         f"{total_calories:,.1f} kcal"
#     )

#     st.metric(
#         "Total exercise duration",
#         f"{total_minutes:,.0f} min"
#     )

#     #Rename the columns
#     st.dataframe(
#         activities,
#         column_config={
#             "activity_log_id": None,
#             "activity_date": None,
#             "major_heading": "Activity Category",
#             "activity_description": "Activity",
#             "duration_minutes": "Duration (min)",
#             "weight_kg": "Weight (kg)",
#             "met_value": "MET",
#             "calories_burned": "Calories (kcal)"
#         },
#         hide_index=True,
#         width="stretch"
#     )


# --------------------------------------------------
# Dialog 3: User profile
# --------------------------------------------------
@st.dialog("User Profile", width="large")
def user_profile_dialog(
    db_file
    ):

    user_id = 1

    # Retrieve saved profile from DuckDB
    profile = get_user_profile_service(db_file, user_id)

    logger.debug(f"from controller user profile: {len(profile)}")

    if profile is None:
        profile = {
            "nick_name": "Enter your nickname",
            "sex": "Male",
            "birth_date": date(1980, 1, 1),
            "height_cm": 175.0,
            "weight_kg": 75.0
        }

    st.write("Enter your details to calculate daily calorie requirements.")

    sex_options = ["Male", "Female"]
    with st.form("user_profile_form"):

        nick_name = st.text_input(
            "Nickname",
            placeholder=profile["nick_name"],
            max_chars=50
        )

        sex = st.selectbox(
            "Sex",
            sex_options,
            index=sex_options.index(profile["sex"])
            if profile["sex"] in sex_options else 0
        )

        birth_date = st.date_input(
            "Date of birth",
            value=profile["birth_date"],
            min_value=date(1900, 1, 1),
            max_value=date.today(),
            format="DD/MM/YYYY"
        )

        height_cm = st.number_input(
            "Height (cm)", 
            value=profile["height_cm"],
            min_value=100.0,
            max_value=250.0,
            step=1.0
        )

        weight_kg = st.number_input(
            "Weight (kg)",
            value=profile["weight_kg"],
            min_value=20.0,
            max_value=300.0,
            step=0.5
        )

        submitted = st.form_submit_button(
            "Save Profile",
            type="primary"
        )

    if submitted:
        try:
            save_user_profile(
                db_path=db_file,
                user_id=1,
                nick_name=nick_name,
                sex=sex,
                birth_date=birth_date,
                height_cm=height_cm,
                weight_kg=weight_kg
            )

            st.session_state.profile_saved = True
            st.rerun()

        except Exception as e:
            logger.exception("Unable to save profile")
            st.error("Unable to save profile")
            st.stop()
        except Exception:
            logger.exception("An unexpected error occurred")
            st.error("An unexpected error occurred")
            st.stop()  

def get_user_baseline(
    db_path,
    user_id,
    activity_factor
    ):
    baseline_kcal = get_user_baseline_service(
        db_path,
        user_id,
        activity_factor
    )

    if baseline_kcal is None:
        st.warning("Please complete your User Profile first.")
        st.stop()

    st.metric(
        "Daily baseline calories",
        f"{baseline_kcal:,.0f} kcal"
    )

    return baseline_kcal

# --------------------------------------------------
# Dialog 4: Shows meal suggestions based on monthly activity
# --------------------------------------------------
@st.dialog("Daily nutrition menu", width="large")
def generate_meal_recommendations_dialog(db_path, selected_date):
    # Retrieve activities for the selected day
    activities = load_daily_activities(
        db_path,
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

    # Calculate daily meal targets
    meal_targets = calculate_meal_targets(db_path)

    if meal_targets is None or meal_targets.empty:
        st.warning("No meal targets available.")
        return

    logger.debug("meal_targets type: %s", type(meal_targets))
    logger.debug("meal_targets value: %s", meal_targets)

    try:
        # Retrieve keyword-based food recommendations
        recommendations = get_meal_recommendations_service(
            db_path,
            meal_targets
        )

        st.session_state.daily_menu_result = recommendations
        st.session_state.daily_menu_date = selected_date
        st.session_state.daily_menu_target = meal_targets

    except duckdb.Error:
        logger.exception("Unable to generate recommendations")
        st.error("Unable to generate recommendations")
        st.stop()
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()  

    # Display meal recommendations
    breakfast_tab, lunch_tab, dinner_tab = st.tabs([
        "🥣 Breakfast (25%)",
        "🥗 Lunch (35%)",
        "🍽️ Dinner (40%)"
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

def calculate_meal_targets(db_path):
    # Load recorded activities for the selected date
    selected_date = st.session_state.selected_date

    #activities the user recorded for the selected date.
    daily_activities = get_activity_log(
        db_path,
        selected_date
    )

    total_activities = len(daily_activities)

    gross_calories = (
        float(daily_activities["calories_burned"].sum())
        if not daily_activities.empty else 0.0
    )

    # Exercise calories above resting expenditure.
    # Assumes calories_burned = MET * weight * hours.
    net_calories = (
        float(
            (
                (daily_activities["met_value"].clip(lower=1.0) - 1.0) #Any value below 1 becomes 1
                * daily_activities["weight_kg"]
                * daily_activities["duration_minutes"]
                / 60.0
            ).sum()
        )
        if not daily_activities.empty else 0.0
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Activities", total_activities)

    with col2:
        st.metric(
            "Exercise calories",
            f"{gross_calories:,.1f} kcal"
        )

    baseline_kcal = get_user_baseline(
        db_path=db_path,
        user_id=1,
        activity_factor=SEDENTARY_ACTIVITY_FACTOR
    )

    daily_target = baseline_kcal + net_calories
    logger.debug(f"Daily target: {daily_target} = {baseline_kcal} + {net_calories}")

    daily_target = baseline_kcal + net_calories

    st.metric(
        "Estimated daily calorie target",
        f"{daily_target:,.0f} kcal"
    )

    # Prototype meal distribution
    targets = pd.DataFrame([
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
    logger.debug(f"targets: {targets}")
    return targets
