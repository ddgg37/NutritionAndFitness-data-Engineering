import logging
import duckdb
import argparse
import json

from pathlib import Path
from config.settings import load_environment,PROJECT_ROOT,SQL_FILES,DB_PATH
from src.exceptions.duckdb_exceptions import DuckDBExceptionHandler
from src.services.meal_category_loader import populate_meal_category_mapping

logger = logging.getLogger(__name__)

def build_database(env: str) -> Path:
    """Creates the DuckDB database, nutrition and filtness, for the selected environment."""

    logger.debug(f"Inside Build Database - environment {env}")

    if env not in ("dev", "prod"):
        raise ValueError("Environment must be 'dev' or 'prod'")

    config = load_environment(env)

    # Each environment has its own DuckDB database.
    full_db_path = DB_PATH / f"nutrition_fitness_{env}.duckdb"

    # Nutrition JSON files location
    logger.debug("nutrition json from : %s", PROJECT_ROOT / config["ofoods_json_path"])
    foods_raw_glob = (
        PROJECT_ROOT / config["ofoods_json_path"] / "*.json"
    ).as_posix()

    # Compendium fitness json files location
    logger.debug("fitness json from : %s", PROJECT_ROOT / config["compendium_json_path"])
    fitness_raw_glob = (
        PROJECT_ROOT / config["compendium_json_path"] / "*.json"
    ).as_posix()

    replacements = {
        "__FOODS_RAW_GLOB__": foods_raw_glob,
        "__FITNESS_RAW_GLOB__": fitness_raw_glob,
    }

    logger.debug("Environment: %s", env)
    logger.debug("Database: %s", full_db_path)

    with duckdb.connect(full_db_path) as conn:
        conn.execute("BEGIN TRANSACTION")

        try:
            for filename in SQL_FILES: # will execute all the sql files inside sql folder

                sql_path = PROJECT_ROOT / "sql" / filename

                if not sql_path.is_file():
                    raise FileNotFoundError(
                        f"SQL file not found: {sql_path}"
                    )
                
                sql = sql_path.read_text(encoding="utf-8")

                for placeholder, value in replacements.items():
                    sql = sql.replace(placeholder, value)

                logger.debug("Executing: %s", filename)
                
                conn.execute(sql)

                if filename == "03_marts.sql":
                    populate_meal_category_mapping(
                        conn=conn,
                        meal_categories=json.loads(config["meal_categories"])
                    )

            conn.execute("COMMIT")
            logger.debug("Database successfully updated")

        except duckdb.Error as exc: 
            try:
                conn.execute("ROLLBACK")
            except duckdb.Error:
                logger.warning("Database rollback failed", exc_info=True)

            DuckDBExceptionHandler.handle_exception(exc)
            raise                       

    return full_db_path


def main():
    parser = argparse.ArgumentParser(
        description="Build DuckDB for staging or production"
    )

    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev",
        help="Select staging (dev) or production (prod)"
    )

    args = parser.parse_args()

    build_database(args.env)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
