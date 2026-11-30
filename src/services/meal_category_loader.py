import logging
import duckdb

logger = logging.getLogger(__name__)


def populate_meal_category_mapping(
    conn: duckdb.DuckDBPyConnection,
    meal_categories: dict
) -> None:

    records = [
        (category, meal_type)
        for meal_type, categories in meal_categories.items()
        for category in categories
    ]

    if not records:
        raise ValueError("No meal categories configured")

    records = list(dict.fromkeys(records))

    conn.begin

    try:
        conn.execute("""
            DELETE FROM marts.meal_category_mapping
        """)

        conn.executemany("""
            INSERT INTO marts.meal_category_mapping (
                category,
                meal_type
            )
            VALUES (?, ?)
        """, records)

        conn.commit

    except Exception:
        conn.rollback
        raise

    logger.info(
        f"Meal category mapping populated: {len(records)} records"
    )