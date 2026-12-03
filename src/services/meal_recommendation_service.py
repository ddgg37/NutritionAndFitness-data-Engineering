import duckdb
import logging

from pathlib import Path
from src.queries.sql_helper import (
    GET_MEAL_KEYWORDS, 
    GET_MATCHING_PRODUCTS, 
    GET_RANKED_RECOMMENDATIONS,
    CREATE_TEMP_TABLE
)
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from config.settings import load_environment

logger = logging.getLogger(__name__)

#------------------------------------------------
#     Get meal recommendations for the given calories
#------------------------------------------------

def get_meal_recommendations_service(db_path: str | Path, meal_targets, env):

    config = load_environment(env)
    
    try:
        targets = meal_targets.set_index("meal_type")["target_kcal"]

        with duckdb.connect(str(db_path), read_only=True) as conn:

            logger.debug("***CREATE_TEMP_TABLE***")
            conn.execute(CREATE_TEMP_TABLE, [
                float(targets["Breakfast"]),
                float(targets["Lunch"]),
                float(targets["Dinner"])
            ])

            # we will assign few meals specific for breakfast lunch and dinner
            conn.execute(
                "CREATE TEMP VIEW meal_keywords AS "
                + GET_MEAL_KEYWORDS
            )

            #We will search for the keywords in the meal_portions result
            conn.execute(
                "CREATE TEMP VIEW matching_products AS "
                + GET_MATCHING_PRODUCTS
            )

            # 4. Rank recommendations
            return conn.execute(
                GET_RANKED_RECOMMENDATIONS,
                {                     
                    "max_products_per_meal":
                        config["max_products_per_meal"],

                    "max_products_per_food_group":
                        config["max_products_per_food_group"]
                }
            ).fetchdf()
    except duckdb.Error as exc:
        DuckDBExceptionHandler.handle_exception(exc)
        raise  
