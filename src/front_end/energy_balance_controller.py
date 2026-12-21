import streamlit as st
import pandas as pd
import logging
import altair as alt

from pathlib import Path
from datetime import date, timedelta
from datetime import date
from src.front_end.app_controller import (generate_weekly_meal_recommendations_dialog, 
                                            get_first_user_service
                                        )
from src.services.energy_balance_service import (
    load_weekly_energy_balance
)

logger = logging.getLogger(__name__)

def show_energy_balance_dashboard(
    db_file: str | Path,
    user_id: int,
    env: str
):

    st.header("Weekly Nutrition & Exercise")

    col1, col2 = st.columns(
        [1, 3],
        vertical_alignment="bottom"
    )

    with col1:
        selected_date = st.date_input(
            "Select a week",
            value=date.today(),
            key="energy_balance_date"
        )


    user_profile = get_first_user_service(db_file)
    if user_profile is None:
        st.warning(
            "Please create a user profile before recording an activity."
        )
        return

    with col2:
        if st.button(
            "🥗 Generate weekly nutrition menu",
            width="content"
        ):
            generate_weekly_meal_recommendations_dialog(
                db_file,
                selected_date,
                env
            )

    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )

    week_end = week_start + timedelta(days=6)

    st.subheader(
        f"{week_start:%d %B} - "
        f"{week_end:%d %B %Y}"
    )

    st.caption(
        f"Week {week_start.isocalendar().week}"
    )

    logger.debug(f"week_start {week_start} - week_end {week_end} ")

    daily_data, weekly_data = load_weekly_energy_balance(
        db_file,
        user_id,
        selected_date
    )

    logger.debug(f"daily_data {daily_data}")
    logger.debug(f"weekly_data {weekly_data}")

    if weekly_data.empty:
        st.info("No records available for this week.")
        return

    weekly = weekly_data.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Calories consumed",
        f"{weekly['weekly_calories_consumed']:,.0f} kcal"
    )

    col2.metric(
        "Exercise calories",
        f"{weekly['weekly_exercise_calories']:,.0f} kcal"
    )

    col3.metric(
        "Calories after exercise",
        f"{weekly['weekly_calories_after_exercise']:,.0f} kcal"
    )

    col4.metric(
        "Recorded days",
        f"{weekly['recorded_days']} / 7"
    )

    st.divider()

    st.subheader("Weekly Nutrition & Exercise")

    chart_data = daily_data.copy()

    chart_data["log_date"] = pd.to_datetime(
        chart_data["log_date"]
    )
    
    calendar = pd.date_range(
        start=week_start,
        end=week_end,
        freq="D"
    )

    chart_data = (
        chart_data
        .set_index("log_date")
        .reindex(calendar)
    )

    chart_data.index = chart_data.index.strftime("%a %d")
    
    chart_data = chart_data[
        ["calories_consumed", "exercise_calories"]        
    ].rename(columns={
        "calories_consumed": "Food intake",
        "exercise_calories": "Exercise"
    })


    # Convert the index into a column
    chart_data = chart_data.rename_axis("log_date").reset_index()

    # Create Altair chart
    chart = alt.Chart(chart_data).transform_fold(
        ["Food intake", "Exercise"],
        as_=["category", "calories"]
    ).mark_bar().encode(
        x=alt.X(
            "log_date:N",
            title="Date",
            sort=chart_data["log_date"].tolist(),
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=12
            )
        ),
        y=alt.Y(
            "calories:Q",
            title="Calories (kcal)"
        ),
        color=alt.Color(
            "category:N",
            title="Category"
        ),
        xOffset="category:N",
        tooltip=[
            "log_date:N",
            "category:N",
            "calories:Q"
        ]
    )

    st.altair_chart(chart, width="stretch")

    #st.caption(
    #    "Values represent recorded consumption and "
    #    "exercise only. Missing food records do not "
    #    "necessarily indicate zero consumption."
    #)

