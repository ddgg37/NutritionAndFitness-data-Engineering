import logging
import duckdb
import argparse

from pathlib import Path
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment,PROJECT_ROOT,SQL_FILES,DB_PATH
from src.exceptions.DuckdbExceptions import DuckDBExceptionHandler

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def build_database(env: str) -> Path:
    """Creates the DuckDB database, nutrition and filtness, for the selected environment."""

    logger.info(f"Inside Build Database - environment {env}")

    if env not in ("dev", "prod"):
        raise ValueError("Environment must be 'dev' or 'prod'")

    config = load_environment(env)

    # Each environment has its own DuckDB database.
    full_db_path = DB_PATH / f"nutrition_fitness_{env}.duckdb"

    # Separate nutrition JSON files by environment.
    foods_raw_glob = (
        PROJECT_ROOT / config["ofoods_json_path"] /
        f"openfoodfacts_{env}_*.json"
    ).as_posix()

    # Compendium fitness data is shared between environments.
    fitness_raw_glob = (
        PROJECT_ROOT / config["compendium_json_path"] / "*.json"
    ).as_posix()

    replacements = {
        "__FOODS_RAW_GLOB__": foods_raw_glob,
        "__FITNESS_RAW_GLOB__": fitness_raw_glob,
    }

    logger.info("Environment: %s", env)
    logger.info("Database: %s", full_db_path)

    with duckdb.connect(str(full_db_path)) as conn:
        conn.execute("BEGIN TRANSACTION")

        try:
            for filename in SQL_FILES:
                sql_path = PROJECT_ROOT / "sql" / filename
                sql = sql_path.read_text(encoding="utf-8")

                for placeholder, value in replacements.items():
                    sql = sql.replace(placeholder, value)

                logger.info("Executing: %s", filename)
                conn.execute(sql)

            conn.execute("COMMIT")
            logger.info("Database successfully updated")

        except duckdb.Error as exc:            
            conn.execute("ROLLBACK")
            logger.exception("Database build failed")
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
