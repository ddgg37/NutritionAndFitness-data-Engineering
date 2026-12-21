import logging
import duckdb
import json 

from src.queries.sql_helper import (
    DELETE_MEAL_CATEGORY_MAPPING,
    INSERT_MEAL_CATEGORY_MAPPING
    )

logger = logging.getLogger(__name__)


def populate_meal_category_mapping(
    conn: duckdb.DuckDBPyConnection,
    meal_categories: dict
) -> None:

    if not meal_categories or not any(meal_categories.values()):
        raise ValueError("No meal categories configured")

    conn.execute(DELETE_MEAL_CATEGORY_MAPPING)

    conn.execute(
        INSERT_MEAL_CATEGORY_MAPPING,
        {
            "meal_categories": json.dumps(meal_categories)
        }
    )

    logger.info("Meal category mapping populated successfully")