import duckdb
from datetime import date

from src.queries.sql_helper import (
    GET_FOOD_NUTRITION,
    INSERT_FOOD_LOG,
    GET_DAILY_FOOD_LOG,
    DELETE_FOOD_LOG
)


def add_food_entry(
    conn: duckdb.DuckDBPyConnection,
    user_id: int,
    food_date: date,
    product_code: str,
    portion_grams: float,
    meal_type: str
) -> None:

    if portion_grams <= 0:
        raise ValueError("Portion must be greater than zero")

    nutrition = conn.execute(
        GET_FOOD_NUTRITION,[
            portion_grams,
            portion_grams,
            portion_grams,
            portion_grams,
            product_code
        ]).fetchone()

    if nutrition is None:
        raise ValueError("Food product not found")

    (
        code,
        product_name,
        calories,
        proteins,
        carbohydrates,
        fat
    ) = nutrition

    conn.execute(
        INSERT_FOOD_LOG,
        [
            user_id,
            food_date,
            code,
            product_name,
            portion_grams,
            calories,
            proteins,
            carbohydrates,
            fat,
            meal_type
        ]
    )


def get_daily_food_entries(
    conn: duckdb.DuckDBPyConnection,
    user_id: int,
    food_date: date
):
    return conn.execute(
        GET_DAILY_FOOD_LOG,
        [user_id, food_date]
    ).fetchdf()


def delete_food_entry(
    conn: duckdb.DuckDBPyConnection,
    user_id: int,
    food_log_id: int
) -> None:

    conn.execute(
        DELETE_FOOD_LOG,
        [food_log_id, user_id]
    )