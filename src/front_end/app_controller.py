import streamlit as st
import logging
import time
import pandas as pd
import altair as alt
import base64

from pathlib import Path
from calendar import monthrange, month_name
from datetime import date, timedelta
from config.settings import (
    DB_PATH,
    SEDENTARY_ACTIVITY_FACTOR
    )
from src.services.activity_logger_service import get_activity_log
from src.services.food_logger_service import save_meal_products_service, get_monthly_food_intake
from src.services.user_profile_service import (
    get_user_profile_service,
    save_user_profile,
    get_user_baseline_service
)
from src.services.database_service import (
    initialise_database_service
)
from src.services.meal_recommendation_service import get_meal_recommendations_service
from src.services.activity_logger_service import (
    save_activity,
    get_all_activities,
    get_monthly_activities,
    calculate_calories,
    get_activity_log
)

logger = logging.getLogger(__name__)

#To get the dev or production duckdb database
def duckdb_path(env: str,
                deployment:str
                ) -> Path:     
    db_location = DB_PATH / f"nutrition_fitness_{env}.duckdb"
    if deployment != "cloud" and not db_location.is_file():
        raise FileNotFoundError(
            f"Database not found: {db_location}"
        )
    return db_location

#returns all Compendium activities
def get_all_compendium_activities(db_file: str | Path):
    try:
        #all available Compendium activities.
        return get_all_activities(db_file)

    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()    

    if not activities:
        logger.warning("No fitness activities found")
        st.warning("No fitness activities found")
        st.stop()

# loading spinner
def loading_message_title():

    display_banner("screenshots/nutrition_fitness.png") 
    left, center, right = st.columns([4, 3, 4])

    with center:        
        with st.spinner("Loading Nutrition & Fitness...", show_time=False):
            time.sleep(3)  # Simulates loading
      
# Save activity in DB
def save_activity_db(env,
    selected_code,
    selected_date,
    duration_minutes,
    weight_kg,
    calories
):

    try:
        activity_id = save_activity(
            db_path=duckdb_path(env, st.session_state.deployment),
            user_id=1,
            activity_date=selected_date,
            activity_code=selected_code,            
            duration_minutes=duration_minutes,
            weight_kg=weight_kg,
            calories_burned=calories
        )

        logger.debug(f"Activity saved successfully {activity_id}")
        st.session_state.save_message = ("Activity saved successfully")

        # Refresh calendar and monthly metrics.
        st.rerun()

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
                "user_id": None,
                "activity_log_id": None,
                "activity_date": None,
                "major_heading": "Category",
                "activity_description": "Activity",
                "duration_minutes": "Duration (min)",
                "weight_kg": None,
                "met_value": None,
                "calories_burned": None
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


# monthly activity chart 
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
        rows = get_monthly_activities(
            db_file,
            first_day, 
            last_day
        )
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()   
    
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

# Returns the 
def get_food_summary(
    db_file,
    year: int,
    month: int,
    user_id: int = 1
) -> dict:
    """
    Retrieve daily and monthly food intake summaries.
    Executes one DuckDB query for the selected month.
    """

    first_day = date(year, month, 1)
    days_in_month = monthrange(year, month)[1]

    if month == 12:
        last_day = date(year + 1, 1, 1)
    else:
        last_day = date(year, month + 1, 1)

    # Initialise daily summary.
    daily = {
        date(year, month, day): {
            "count": 0,
            "meals": 0,
            "grams": 0.0,
            "calories": 0.0
        }
        for day in range(1, days_in_month + 1)
    }

    # Initialise monthly totals.
    monthly = {
        "count": 0,
        "meals": 0,
        "recorded_days": 0,
        "grams": 0.0,
        "calories": 0.0,
        "calorie_recorded_days": 0
    }

    try:
        rows = get_monthly_food_intake(
            db_file,
            first_day,
            last_day,
            user_id
        )

    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()

    for row in rows:

        food_date = row[0]
        count = int(row[1] or 0)
        meals = int(row[2] or 0)
        grams = float(row[3] or 0)
        calories = float(row[4] or 0)

        # Daily information
        daily[food_date] = {
            "count": count,
            "meals": meals,
            "grams": grams,
            "calories": calories
        }

        # Monthly totals
        monthly["count"] += count
        monthly["meals"] += meals
        monthly["recorded_days"] += 1
        monthly["grams"] += grams
        monthly["calories"] += calories

    monthly["grams"] = round(monthly["grams"], 1)

    logger.debug(
        "Food summary: %s-%02d - %s",
        year,
        month,
        monthly
    )

    return {
        "daily": daily,
        "monthly": monthly
    }


# Add selected day to session
def select_day(selected_day: date):
    """Select a calendar day."""
    st.session_state.selected_date = selected_day


# Calendar: Sets up the calendar data for fill_in_calendar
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


#  Calendar: Fills the days, activities and calories in each calendar box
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
            <div style="font-size:17px; color:#16a34a;">
                {count} activities
            </div>
            <div style="font-size:17px; color:#888;">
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


# Top panel with monthly activity details summary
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

# To load all the activities in selected date
def load_daily_activities(db_path: str | Path, selected_date):
    """
    Load all activities for the selected date
    and store them in Streamlit session state.
    """

    activity_log = get_activity_log(
        db_path,
        selected_date
    )

    return activity_log


# --------------------------------------------------
# Dialog: Record an activity for the selected day
# --------------------------------------------------

@st.dialog("Record an activity", width="large")
def record_activity_dialog(
    db_path: str | Path,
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

    duration_col, met_col = st.columns(2)

   

    with duration_col:
        menu_minutes = st.number_input(
            "Duration (minutes)", min_value=1, max_value=1440,
            value=60, step=5, key="menu_duration",
        )
    with met_col:
        st.text_input(
            "MET (Metabolic Equivalent of Task)",
            value=f"{menu_met:.1f}",disabled=True
        )

    #We currently work only with one user, 1
    user_profile = get_user_profile_service(db_path,1)
    if user_profile is None:
        st.warning(
            "Please create a user profile before recording an activity."
        )
        return

    gross_calories = calculate_calories(menu_met, user_profile["weight_kg"], menu_minutes)
    st.metric("Estimated exercise energy expenditure", f"{gross_calories:,.1f} kcal")

    if st.button("Save activity", type="primary", key="save_menu_activity"):
        try:
            save_activity_db(
                env,
                menu_code,
                selected_date,
                menu_minutes,
                user_profile["weight_kg"],
                gross_calories,
            )
        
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
            st.rerun(scope="app")

# --------------------------------------------------
# Dialog: User profile
# --------------------------------------------------
@st.dialog("User Profile", width="large")
def user_profile_dialog(
    db_file
    ):
    
    # Retrieve saved profile from DuckDB
    profile = get_user_profile_service(db_file, 1)
    if profile is None:
        st.warning(
            "The user does not exist. Please create a user profile before recording an activity."
        )    

    if profile is None:
        profile = {
            "nick_name": "Enter your nickname",
            "sex": "Male",
            "birth_date": date(1980, 1, 1),
            "height_cm": 175.0,
            "weight_kg": 75.0
        }

    logger.debug(f"from controller user profile attr: {len(profile)}")
    st.write("Enter your details to calculate daily calorie requirements.")

    sex_options = ["Male", "Female"]
    with st.form("user_profile_form"):
        logger.debug(f"getting user {profile["nick_name"]}")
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
            step=1.0,
            format="%.2f"
        )

        weight_kg = st.number_input(
            "Weight (kg)",
            value=profile["weight_kg"],
            min_value=20.0,
            max_value=300.0,
            step=0.5,
            format="%.2f"
        )

        if height_cm is None:
            height_cm = 0

        if weight_kg is None:
            weight_kg = 0

        submitted = st.form_submit_button(
            "Save Profile",
            type="primary"
        )

    result_nick = nick_name if nick_name is not None or nick_name != "" else "profile1"
    logger.debug(f"user nick name {result_nick}")
    if submitted:
        try:
            
            save_user_profile(
                db_path=db_file,
                user_id=1,
                nick_name=result_nick,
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

    return baseline_kcal

# --------------------------------------------------
# Dialog: Shows meal suggestions based on selected date
# --------------------------------------------------
@st.dialog(" ", width="large", on_dismiss="rerun")
def generate_meal_recommendations_dialog(db_path, selected_date, env):
       
    st.header(
        f"Daily nutrition menu {selected_date.strftime('%d %B %Y')}"
    )

    # Retrieve activities for the selected day
    st.session_state.daily_activities = load_daily_activities(
        db_path,
        selected_date
    )

    user_profile = get_user_profile_service(db_path,1)
    if user_profile is None:
        st.warning(
            "Please create a user profile before recording an activity."
        )
        return

    baseline_kcal = get_user_baseline(
        db_path=db_path,
        user_id=1,
        activity_factor=SEDENTARY_ACTIVITY_FACTOR
    )
    
    logger.debug("Baseline value: %s", baseline_kcal)

    # Calculate daily meal targets
    meal_targets, daily_target = calculate_meal_targets(st.session_state.daily_activities,
                                          baseline_kcal
                                          )

    logger.debug("Daily nutrition dialog meal_targets value: %s", meal_targets)
    
    top_information(
        st.session_state.daily_activities,
        baseline_kcal,
        daily_target
    )

    #Rename the columns
    st.dataframe(
        st.session_state.daily_activities,
        column_config={
            "activity_log_id": None,
            "activity_date": None,
            "user_id": None,
            "major_heading": "Activity Category",
            "activity_description": "Activity",
            "duration_minutes": None,
            "weight_kg": "Weight (kg)",
            "met_value": "MET",
            "calories_burned": "Calories (kcal)"
        },
        hide_index=True,
        width="stretch"
    )


    try:
        # Retrieve keyword-based food recommendations
        recommendations = get_meal_recommendations_service(
            db_path,
            meal_targets,
            env
        )

        st.session_state.daily_menu_result = recommendations
        st.session_state.daily_menu_date = selected_date
        st.session_state.daily_menu_target = meal_targets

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
                #checkbox on the left side column
                meal_df.insert(0, "selected", False)
                
                edited_data = st.data_editor(
                    meal_df,
                    column_config={
                        "selected": st.column_config.CheckboxColumn(
                            "Select",
                            default=False,
                            width="small"
                        ),
                        "meal_type": None,
                        "product_name": st.column_config.TextColumn(
                            "Product",
                            width="large"
                        ),
                        "food_group": "Food group",
                        "product_code": None,
                        "portion_grams": "Portion (g)",
                        "portion_proteins": "Portion protein (g)",
                        "portion_carbohydrates": "Portion carbs (g)",
                        "portion_fat": "Portion fat (g)",
                        "portion_kcal": "Portion (kcal)",
                        "target_kcal": "Target (Kcal)",
                        "calorie_difference": "port - targ",
                        "food_group_rank": None
                    },
                    disabled=[
                        column for column in meal_df.columns
                        if column != "selected"
                    ],
                    num_rows="fixed",
                    hide_index=True,
                    width="stretch",
                    key=f"meal_editor_{selected_date}_{meal_type}"
                )

                #Save meal for selected date
                if st.button(
                    f"Save {meal_type}",
                    key=f"save_meal_{selected_date}_{meal_type}"
                ):

                    selected_products = edited_data.loc[
                        edited_data["selected"]
                    ]

                    if selected_products.empty:
                        st.warning("Please select at least one product.")

                    else:
                        try:

                            records = []

                            #interrows returns 2 values, we do not use index
                            for index, row in selected_products.iterrows():

                                records.append(
                                    (
                                        1,
                                        selected_date,
                                        meal_type,
                                        str(row["product_code"]),
                                        float(row["portion_grams"])
                                    )
                                )

                            save_meal_products_service(
                                db_path=db_path,
                                records=records
                            )


                            st.success(
                                f"{meal_type} selection saved successfully."
                            )

                        except Exception:
                            logger.exception("Error saving meal products")
                            st.error("Unable to save the selected products.")

# Shows main information about calories burned, baseline, calory target, 
# activity minutes and number activities
def top_information(daily_activities,
                    baseline_calories,
                    meal_targets
                    ):

    total_activities = len(daily_activities)
    total_calories = daily_activities["calories_burned"].sum()
    total_minutes = daily_activities["duration_minutes"].sum()

    (colIntroTopCalories, 
     colIntroTopBaselineCalories, 
     colIntroTopTargetCalories, 
     colIntroTopMinutes, 
     colIntroTopActivities) = st.columns(5)
    
    with colIntroTopCalories:
        st.metric(
            "Total daily exercise calories",
            f"{total_calories:,.1f} kcal"
        )

    with colIntroTopBaselineCalories:
        st.metric(
            "Baseline calories",
            f"{baseline_calories:,.1f} kcal"
        )

    with colIntroTopTargetCalories:
        st.metric(
            "Targets calories",
            f"{meal_targets:,.0f} kcal"
        )

    with colIntroTopMinutes:
        st.metric(
            "Total exercise duration",
            f"{total_minutes:,.0f} min"
        )

    with colIntroTopActivities:
        st.metric("Activities", total_activities)

  
def calculate_meal_targets(daily_activities,
                           baseline_kcal
                           ):

    # Exercise calories above resting expenditure.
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

    daily_target = baseline_kcal + net_calories
    logger.debug(f"Daily target: {daily_target} = {baseline_kcal} + {net_calories}")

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

    if targets is None or targets.empty:
        st.warning("No meal targets available.")
        st.stop
    
    logger.debug(f"targets: {targets}")
    return targets, daily_target


@st.dialog("Weekly nutrition menu", width="large")
def generate_weekly_meal_recommendations_dialog(
    db_path,
    selected_date,
    env
):

    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )

    week_end = week_start + timedelta(days=6)

    st.header(
        f"{week_start:%d %B %Y} - "
        f"{week_end:%d %B %Y}"
    )

    # Retrieve user profile
    user_profile = get_user_profile_service(db_path,1)

    if user_profile is None:
        st.warning(
            "Please create a user profile first."
        )
        return

    # Calculate baseline once
    baseline_kcal = get_user_baseline(
        db_path=db_path,
        user_id=1,
        activity_factor=SEDENTARY_ACTIVITY_FACTOR
    )

    # Calculate weekly nutrition targets
    weekly_targets, weekly_meal_targets = (
        calculate_weekly_meal_targets(
            db_path,
            selected_date,
            baseline_kcal
        )
    )

    # Weekly metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Weekly baseline",
        f"{weekly_targets['baseline_kcal'].sum():,.0f} kcal"
    )

    col2.metric(
        "Exercise calories",
        f"{weekly_targets['exercise_calories'].sum():,.0f} kcal"
    )

    col3.metric(
        "Recommended intake",
        f"{weekly_targets['daily_target_kcal'].sum():,.0f} kcal"
    )

    # Display weekly chart
    st.subheader("Daily meal targets")

    chart_data = weekly_targets.copy()

    chart_data["log_date"] = pd.to_datetime(
        chart_data["log_date"]
    ).dt.strftime("%a %d")

    chart = alt.Chart(chart_data).transform_fold(
        [
            "breakfast_target",
            "lunch_target",
            "dinner_target"
        ],
        as_=["meal", "calories"]
    ).mark_bar().encode(
        x=alt.X(
            "log_date:N",
            title="Day of the week",
            sort=None,
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y(
            "calories:Q",
            title="Recommended calories (kcal)",
            stack="zero"
        ),
        color=alt.Color(
            "meal:N",
            title="Meal"
        )
    )

    st.altair_chart(chart, width="stretch")

    # Display weekly table
    st.dataframe(
        weekly_targets,
        column_config={
            "log_date": st.column_config.DateColumn(
                "Date",
                format="ddd DD MMM"
            ),
            "baseline_kcal": st.column_config.NumberColumn(
                "Baseline",
                format="%.0f"
            ),
            "exercise_calories": st.column_config.NumberColumn(
                "Exercise (kcal)",
                format="%.0f"
            ),
            "breakfast_target": None,
            "lunch_target": None,
            "dinner_target": None,
            "daily_target_kcal": st.column_config.NumberColumn(
                "Daily target",
                format="%.0f"
            )
        },
        hide_index=True,
        width="content"
    )

    st.divider()

    # Select a day for food recommendations
    st.subheader("Weekly food recommendations")

    recommendation_date = st.selectbox(
        "Select a day",
        options=list(weekly_meal_targets.keys()),
        index=selected_date.weekday(),
        format_func=lambda d: d.strftime(
            "%A %d %B"
        ),
        key="weekly_recommendation_date"
    )

    meal_targets = weekly_meal_targets[
        recommendation_date
    ]

    try:

        recommendations = get_meal_recommendations_service(
            db_path,
            meal_targets,
            env
        )

    except Exception:
        logger.exception(
            "Error generating weekly meal recommendations"
        )
        st.error("An unexpected error occurred")
        return

    display_meal_recommendations(
        meal_targets,
        recommendations
    )

def display_meal_recommendations(
    meal_targets,
    recommendations
):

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
                        "product_name": st.column_config.TextColumn(
                            "Product",
                            width="large"
                        ),
                        "food_group": "Food group",
                        "product_code": None,
                        "portion_grams": "Portion (g)",
                        "portion_proteins": "Portion protein (g)",
                        "portion_carbohydrates": "Portion carbs (g)",
                        "portion_fat": "Portion fat (g)",
                        "portion_kcal": "Portion (kcal)",
                        "target_kcal": "Target (kcal)",
                        "calorie_difference": "port - targ",
                        "food_group_rank": None
                    },
                    hide_index=True,
                    width="stretch"
                )


def calculate_weekly_meal_targets(
    db_path: str | Path,
    selected_date,
    baseline_kcal
):
    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )

    weekly_targets = []
    weekly_meal_targets = {}

    for day_number in range(7):

        current_date = week_start + timedelta(
            days=day_number
        )

        daily_activities = load_daily_activities(
            db_path,
            current_date
        )

        meal_targets, daily_target = calculate_meal_targets(
            daily_activities,
            baseline_kcal
        )

        # Store the original meal targets for recommendations
        weekly_meal_targets[current_date] = meal_targets

        exercise_calories = (
            daily_activities["calories_burned"].sum()
            if not daily_activities.empty
            else 0.0
        )

        record = {
            "log_date": current_date,
            "baseline_kcal": baseline_kcal,
            "exercise_calories": exercise_calories,
            "daily_target_kcal": daily_target
        }

        # Add Breakfast, Lunch and Dinner targets
        for _, row in meal_targets.iterrows():

            column_name = (
                f"{row['meal_type'].lower()}_target"
            )

            record[column_name] = row["target_kcal"]

        weekly_targets.append(record)

    return (
        pd.DataFrame(weekly_targets),
        weekly_meal_targets
    )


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
                background-color: #545070;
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
                f"font-weight:700'>{weekday}</div>",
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

def daily_activity_summary(db_file: str | Path):

    st.subheader("Day activities summary")

    try:
        activity_log = get_activity_log(
            db_path=db_file,
            selected_date=st.session_state.selected_date
        )

        selected_day_activity_summary(activity_log)

    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()      

# Monthly calendar (left) and daily activities chart (right)
def right_hand_activities_chart(daily_activities_summary):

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
        for day, values in sorted(daily_activities_summary.items())
    ])

    logger.debug("Activity chart data:\n%s", chart_data)
    logger.debug("Total calories: %s", chart_data["calories"].sum())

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

# Monthly calendar (left) and daily food intake chart (right)
def right_hand_food_chart(daily_food_summary):

    #with chart_col:
    st.markdown("#### Monthly calories taken")

    # The daily summary includes all calendar dates, including zero-activity days.
    chart_data = pd.DataFrame([
        {
            "day": day.day,
            "date": day.strftime("%d %B %Y"),
            "calories": float(values["calories"] or 0.0),
            "activities": int(values["count"] or 0),
        }
        for day, values in sorted(daily_food_summary.items())
    ])

    logger.debug("Food chart data:\n%s", chart_data)
    logger.debug("Total calories: %s", chart_data["calories"].sum())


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


# Activity monthly totals and daily metrics
def monthly_daily_activity_summary(db_file: str | Path):

    try:
        logger.debug(f" monthly_activity_details - SELECTED DATE: {st.session_state.selected_date} ")

        activity_summary = get_activity_summary(
            db_file,
            st.session_state.calendar_year,
            st.session_state.calendar_month
        )

        daily_summary = activity_summary["daily"]
        monthly_summary = activity_summary["monthly"]

        return daily_summary,monthly_summary
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()

# Food intake monthly totals and daily metrics
def monthly_daily_food_summary(db_file: str | Path):

    try:
        logger.debug(f" monthly_food_details - SELECTED DATE: {st.session_state.selected_date} ")

        activity_summary = get_food_summary(
            db_file,
            st.session_state.calendar_year,
            st.session_state.calendar_month
        )

        daily_summary = activity_summary["daily"]
        monthly_summary = activity_summary["monthly"]

        return daily_summary,monthly_summary
    except Exception:
        logger.exception("An unexpected error occurred")
        st.error("An unexpected error occurred")
        st.stop()


def display_banner(image_path):

    encoded_image = base64.b64encode(
        Path(image_path).read_bytes()
    ).decode("utf-8")

    st.markdown(f"""
        <div style="
            background-image:
                linear-gradient(
                    rgba(0,0,0,0.45),
                    rgba(0,0,0,0.45)
                ),
                url('data:image/jpeg;base64,{encoded_image}');
            background-size: 80%;
            background-position: center 90%;
            height: 260px;
            border-radius: 12px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            margin-bottom: 20px;
        ">
            <h1 style="
                color: White;
                font-size: 52px;
                margin: 0;
            ">
                Nutrition & Fitness
            </h1>
            <p style="
                color: white;
                font-size: 18px;
            ">
                Track your activities. Balance your nutrition.
            </p>
        </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------
# Main screen buttons
# --------------------------------------------------

@st.fragment
def display_action_buttons(db_file, env, activities):
    _, record_col, menu_col, profile_col, _ = st.columns(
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
# Display saved confirmation
# --------------------------------------------------
def calendarChartAndSummaries(db_file: str | Path):
    if st.session_state.save_message:
        st.success(st.session_state.save_message)
        st.session_state.save_message = None

    daily_activities_summary,monthly_activities_summary = monthly_daily_activity_summary(db_file)

    # Activity history for the selected day, below the chart.
    st.info(
        f"#### Activities:  "
        f"{st.session_state.selected_date.strftime('%d %B %Y')}")

    month_activies_col, daily_activies_col = st.columns([4, 4], gap="large")

    with month_activies_col:
        with st.container(border=True):
            monthly_activity_summary(monthly_activities_summary)

    with daily_activies_col:
        with st.container(border=True):
            daily_activity_summary(db_file)

    calendar_col, chart_col = st.columns([5, 3], gap="large")

    with calendar_col:
        with st.container(border=True):
            calendar_navigation()
            render_calendar(
                st.session_state.calendar_year, 
                st.session_state.calendar_month, 
                daily_activities_summary
            )

    with chart_col:
        with st.container(border=True):
            right_hand_activities_chart(daily_activities_summary)            
        with st.container(border=True):
            daily_food_summary,monthly_food_summary = monthly_daily_food_summary(db_file)
            right_hand_food_chart(daily_food_summary)            

def select_environment(deployment) -> str:   

    if deployment == "cloud":
        return "prod"

    return st.sidebar.radio(
        "Environment",
        ["dev", "prod"]
    ) 


def initialise_database(
        env: str, 
        db_file: Path, 
        project_root: Path

):
    logger.info("Entering initialise_database controller")
    
    initialise_database_service(
            env, 
            db_file, 
            project_root
            )
    