
from datetime import date

import duckdb
import streamlit as st

from config.settings import DB_PATH
from src.ActivityLogger import (
    get_activities,
    calculate_calories,
    save_activity,
    get_activity_log,
)


st.set_page_config(
    page_title="Nutrition & Fitness",
    page_icon="🏃",
    layout="wide"
)

st.title("Nutrition & Fitness")
st.subheader("Activity Logger")

# Select environment
env = st.sidebar.selectbox(
    "Environment",
    ["dev", "prod"]
)

DUCKDB_DB_PATH = DB_PATH / f"nutrition_fitness_{env}.duckdb"

if not DUCKDB_DB_PATH.is_file():
    st.error(f"Database not found: {DUCKDB_DB_PATH}")
    st.stop()

# Load Compendium activities
try:
    activities = get_activities(DUCKDB_DB_PATH)
except duckdb.Error as exc:
    st.error(f"Could not load activities: {exc}")
    st.stop()

if not activities:
    st.warning("No fitness activities found in DuckDB.")
    st.stop()

# Calendar date selection
selected_date = st.date_input(
    "Activity date",
    value=date.today()
)

st.divider()

st.subheader("Record an activity")

# Filter by Compendium major heading
categories = sorted({
    row[1] for row in activities if row[1]
})

category = st.selectbox(
    "Activity category",
    categories
)

filtered_activities = [
    row for row in activities
    if row[1] == category
]

# Use activity_code as the selection key
activity_lookup = {
    row[0]: row for row in filtered_activities
}

selected_code = st.selectbox(
    "Activity",
    options=list(activity_lookup),
    format_func=lambda code: activity_lookup[code][2]
)

selected_activity = activity_lookup[selected_code]

met_value = float(selected_activity[3])

col1, col2 = st.columns(2)

with col1:
    duration_minutes = st.number_input(
        "Duration (minutes)",
        min_value=1,
        max_value=1440,
        value=30,
        step=5
    )

with col2:
    weight_kg = st.number_input(
        "Body weight (kg)",
        min_value=1.0,
        max_value=500.0,
        value=70.0,
        step=0.5
    )

calories = calculate_calories(
    met_value,
    weight_kg,
    duration_minutes
)

st.metric("Estimated energy expenditure", f"{calories:.1f} kcal")
st.caption(f"Activity MET value: {met_value:g}")

if st.button("Save activity", type="primary"):
    try:
        activity_id = save_activity(
            db_path=DUCKDB_DB_PATH,
            activity_code=selected_code,
            activity_date=selected_date,
            duration_minutes=duration_minutes,
            weight_kg=weight_kg,
            calories_burned=calories,
        )
        st.success(f"Activity saved successfully (ID: {activity_id})")

    except (duckdb.Error, ValueError) as exc:
        st.error(f"Unable to save activity: {exc}")

st.divider()

st.subheader("Activities recorded for selected date")

try:
    activity_log = get_activity_log(
        DUCKDB_DB_PATH,
        selected_date
    )

    if activity_log.empty:
        st.info("No activities recorded for this date.")
    else:
        total_calories = activity_log["calories_burned"].sum()
        total_minutes = activity_log["duration_minutes"].sum()

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total duration",
                f"{total_minutes} min"
            )

        with col2:
            st.metric(
                "Total energy",
                f"{total_calories:.1f} kcal"
            )

        st.dataframe(
            activity_log,
            hide_index=True,
            use_container_width=True
        )

except duckdb.Error as exc:
    st.error(f"Unable to retrieve activity log: {exc}")
