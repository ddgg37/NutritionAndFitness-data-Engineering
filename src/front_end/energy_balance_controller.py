import streamlit as st
import altair as alt
import pandas as pd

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
        .transform_calculate(
            energy_label="""
                datum.energy_type == 'energy_intake' ? 'Energy intake' :
                datum.energy_type == 'energy_burned' ? 'Energy burned' :
                'Energy difference'
            """
        )
        .mark_line(point=True)
        .encode(
            x=alt.X(
                "log_date:T",
                title="Date",
                axis=alt.Axis(
                    format="%d/%m/%Y",
                    tickMinStep=86400000,
                    labelAngle=0
                )
            ),
            y=alt.Y(
                "calories:Q",
                title="Energy (kcal)"
            ),
            color=alt.Color(
                "energy_label:N",
                title="Energy type"
            ),
            tooltip=[
                alt.Tooltip("log_date:T", title="Date"),
                alt.Tooltip("energy_label:N", title="Type"),
                alt.Tooltip("calories:Q", title="Calories")
            ]
        )
        .properties(height=350)
    )

    st.altair_chart(chart, width="stretch")

    #This part is to divide the table into activity rows and meals rows
    table_rows = []

    for _, row in monthly_data.iterrows():
        #collecting activity rows
        activity_details = (
            row["activity_description"]
            if pd.notna(row["activity_description"])
            else "No activities recorded"
        )

        #collecting meals rows
        meal_details = "\n".join([
            f"Breakfast: {row['breakfast']}"
            if pd.notna(row["breakfast"])
            else "Breakfast: Not recorded",

            f" | Lunch: {row['lunch']}"
            if pd.notna(row["lunch"])
            else " | Lunch: Not recorded",

            f" | Dinner: {row['dinner']}"
            if pd.notna(row["dinner"])
            else " | Dinner: Not recorded"
        ])

        # First level: Activities
        table_rows.append({
            "log_date": row["log_date"].strftime("%d/%m/%Y"),
            "type": "🏃 Activity",
            "total": f"Activities: {row['total_activities']}",
            "duration": f"{row['total_minutes']} min",
            "description": activity_details,
            "calories": (
                f"{row['energy_burned']:.2f}"
                if pd.notna(row["energy_burned"])
                else ""
            ),
            "energy_difference": "",
            "energy_status": ""
        })

        # Second level: Meal intake
        table_rows.append({
            "log_date": "",
            "type": "🍽️ Meal intake",            
            "description": meal_details,
            "total": "",
            "duration": "",
            "calories": (
                f"{row['energy_intake']:.2f}"
                if pd.notna(row["energy_intake"])
                else ""
            ),
            "energy_difference": (
                f"{row['energy_difference']:.2f}"
                if pd.notna(row["energy_difference"])
                else ""
            ),
            "energy_status": row["energy_status"]
        })

    energy_balance_table = pd.DataFrame(table_rows)

    def highlight_activity_row(row):
        if row["type"].startswith("🏃 Activity"):
            return ["background-color: #545070; color: #040117"] * len(row)
        
        return ["background-color: #403873; color: #040117"] * len(row)


    styled_table = energy_balance_table.style.apply(
        highlight_activity_row,
        axis=1
    )

    #table bellow chart
    st.dataframe(
        styled_table,
        column_config={
            "log_date": st.column_config.TextColumn(
                "Date",
                width="small",
                alignment="center"
            ),            
            "type": st.column_config.TextColumn(
                "Type",
                width="small",
                alignment="center"
            ),            
            "description": st.column_config.TextColumn(
                "Description",
                width="large",
                alignment="center"
            ),
            "total": st.column_config.TextColumn(
                "Total",
                width="small",
                alignment="center"
            ),
            "duration": st.column_config.TextColumn(
                "Duration",
                width="small",
                alignment="center"
            ),
            "calories": st.column_config.TextColumn(
                "Energy (kcal)",
                width="small",
                alignment="center"
            ),
            "energy_difference": st.column_config.TextColumn(
                "Difference (kcal)",                
                width="small",
                alignment="center"
            ),
            "energy_status": st.column_config.TextColumn(
                "Energy status",
                width="medium",
                alignment="center"
            )
        },
        column_order=[
            "log_date",
            "type",            
            "description",
            "total",
            "duration",
            "calories",
            "energy_difference",
            "energy_status"
        ],
        hide_index=True,
        row_height=110,
        height="content",
        width="stretch"
    )