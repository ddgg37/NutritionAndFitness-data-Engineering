import logging
import duckdb

logger = logging.getLogger(__name__)

def get_user_profile_service(db_path, user_id: int):

    with duckdb.connect(str(db_path), read_only=True) as conn:
        result = conn.execute(
            """
            SELECT
                nick_name,
                sex,
                birth_date,
                height_cm,
                weight_kg
            FROM app.user_profile
            WHERE user_id = ?
            """,
            [user_id]
        ).fetchone()

    logger.debug(f"user profile {len(result)}")

    if result is None:
        return None

    return {
        "nick_name": result[0],
        "sex": result[1],
        "birth_date": result[2],
        "height_cm": result[3],
        "weight_kg": result[4]
    }