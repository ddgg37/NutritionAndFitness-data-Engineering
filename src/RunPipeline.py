
import logging
import argparse

from src.api.RunNutritionIngestion import run_nutrition_ingestion
from src.BuildDatabase import build_database
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def run_pipeline(
    env: str,
    category: str = "breakfast-cereals",
    page_size: int = 100, #load_environment["page_size"],
    max_pages: int = 3 #load_environment["max_pages"]
) -> None:
    """This is the main coordinator of your ETL process. 
    Its purpose is to automate the complete workflow, from 
    retrieving new data from Open Food Facts to updating your 
    DuckDB database."""

    logger.info("Starting pipeline: %s", env)

    # Step 1: Retrieve API data and save JSON
    json_path = run_nutrition_ingestion(
        env=env,
        category=category,
        page_size=page_size,
        max_pages=max_pages
    )

    if json_path is None:
        logger.warning("No JSON generated. Pipeline stopped.")
        return

    # Step 2: Update DuckDB
    build_database(env)

    logger.info("Pipeline completed successfully")

def main():
    parser = argparse.ArgumentParser(
        description="Build DuckDB for nutrition and Fitness in staging or production"
    )

    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev",
        help="Select staging (dev) or production (prod)"
    )

    args = parser.parse_args()

    run_pipeline(args.env)

if __name__ == "__main__":
    main()    