import streamlit as st
import duckdb

from config.settings import DB_PATH
from src.meal_recommendation_service import db_generate_food_menu
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler
from src.ActivityLogger import (
    save_activity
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
