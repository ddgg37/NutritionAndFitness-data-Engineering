
import logging
import argparse

from src.api.RunNutritionIngestion import run_nutrition_ingestion
from src.BuildDatabase import build_database
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment,PIPELINE_MODE

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def run_pipeline(
    env: str,
    category: str | None = None,
    page_size: int | None = None,
    max_pages: int | None = None
) -> None:
    """This is the main coordinator of your ETL process. 
    Its purpose is to automate the complete workflow, from 
    retrieving new data from Open Food Facts to updating your 
    DuckDB database."""

    logger.info("Starting pipeline: %s", env)

    config = load_environment(env)

    if category is None:
        category = config["category"]

    if page_size is None:
        page_size = int(config["page_size"])

    if max_pages is None:
        max_pages = int(config["max_pages"])

    if PIPELINE_MODE=="online":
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