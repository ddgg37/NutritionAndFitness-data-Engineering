import streamlit as st
import altair as alt

from pathlib import Path
from src.services.energy_balance_service import (
    get_monthly_energy_balance_service
)
from datetime import date


def show_monthly_energy_balance_dashboard(
    db_file: str | Path,
    selected_date: date,
    user_id: int
):

    st.subheader(
        f"Monthly energy balance — "
        f"{selected_date.strftime('%B %Y')}"
    )

    monthly_data = get_monthly_energy_balance_service(
        db_path=db_file,
        user_id=user_id,
        selected_date=selected_date
    )

    if monthly_data.empty:
        st.info("No records found for the selected month.")
        return

    # Display monthly summary
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Recorded food intake",
        f"{monthly_data['energy_intake'].sum(min_count=1):,.0f} kcal"
    )

    col2.metric(
        "Exercise energy burned",
        f"{monthly_data['energy_burned'].sum():,.0f} kcal"
    )

    col3.metric(
        "Energy difference (matched days)",
        f"{monthly_data['energy_difference'].sum(min_count=1):,.0f} kcal"
    )

    # Display chart
    chart = (
        alt.Chart(monthly_data)
        .transform_fold(
            [
                "energy_intake",
                "energy_burned",
                "energy_difference"
            ],
            as_=["energy_type", "calories"]
        )
        .mark_line(point=True)
        .encode(
            x=alt.X(
                "log_date:T",
                title="Date"
            ),
            y=alt.Y(
                "calories:Q",
                title="Energy (kcal)"
            ),
            color=alt.Color(
                "energy_type:N",
                title="Energy type"
            ),
            tooltip=[
                alt.Tooltip("log_date:T", title="Date"),
                alt.Tooltip("energy_type:N", title="Type"),
                alt.Tooltip("calories:Q", title="Calories")
            ]
        )
        .properties(height=350)
    )

    st.altair_chart(chart, width="stretch")

    #table bellow chart
    st.dataframe(
        monthly_data,
        column_config={
            "log_date": st.column_config.DateColumn(
                "Date",
                format="DD/MM/YYYY"
            ),
            "activity_description": st.column_config.TextColumn(
                "Activities",
                width="large"
            ),
            "total_activities": "Total activities",
            "meal_type": "Meal type",
            "energy_burned": st.column_config.NumberColumn(
                "Energy burned (kcal)",
                format="%.0f"
            ),
            "energy_intake": st.column_config.NumberColumn(
                "Food intake (kcal)",
                format="%.0f"
            ),
            "energy_difference": st.column_config.NumberColumn(
                "Difference (kcal)",
                format="%.0f"
            ),
            "energy_status": "Energy status",
        },
        column_order=[
            "log_date",
            "activity_description",
            "total_activities",
            "meal_type",
            "energy_burned",
            "energy_intake",
            "energy_difference",
            "energy_status"
        ],
        hide_index=True,
        width="stretch"
    )