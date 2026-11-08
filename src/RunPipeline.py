
import logging
import argparse
import json

from src.api.RunNutritionIngestion import run_nutrition_ingestion
from src.BuildDatabase import build_database
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment,PIPELINE_MODE

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def run_pipeline(
    env: str,
    #category: str | None = None,
    page_size: int | None = None,
    max_pages: int | None = None
) -> None:
    """This is the main coordinator of your ETL process. 
    Its purpose is to automate the complete workflow, from 
    retrieving new data from Open Food Facts to updating your 
    DuckDB database."""

    logger.info("Starting pipeline: %s", env)

    config = load_environment(env)

    #if category is None:
    #    category = config["category"]

    if page_size is None:
        page_size = int(config["page_size"])

    if max_pages is None:
        max_pages = int(config["max_pages"])

    logger.warning(f"Running mode {PIPELINE_MODE}")

    if PIPELINE_MODE=="online":
        meal_categories = config["meal_categories"]
        meal_categories_json =  json.loads(meal_categories)

        print(f"--- {type(meal_categories_json)}")
        for meal_type, categories in meal_categories_json.items():
            
            for category in categories:
                logger.info(f"Importing Meal type {meal_type} - {category}")
                # Step 1: Retrieve API data and save JSON
                json_path = run_nutrition_ingestion(
                    env,
                    category,
                    page_size,
                    max_pages
                )

                if json_path is None:
                    logger.warning("No JSON generated. Pipeline stopped.")
                    return

    # Step 2: Update DuckDB
    build_database(env)

    logger.info("Pipeline completed successfully")

def main():
    parser = argparse.ArgumentParser(
        description="Run Nutrition & Fitness ETL pipeline"
    )
    
    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev"
    )

    #parser.add_argument(
    #    "--category",
    #    type=str,
    #    default="breakfast-cereals",
    #    help="Open Food Facts product category"
    #)

    parser.add_argument(
        "--page-size",
        type=int,
        default=100,
        help="Number of products per API request"
    )

    parser.add_argument(
        "--max-pages",
        type=int,
        default=3,
        help="Maximum number of API pages to retrieve"
    )

    args = parser.parse_args()

    logger.info(f"Starting main {args}")

    run_pipeline(
        env=args.env,
        #category=args.category,
        page_size=args.page_size,
        max_pages=args.max_pages
    )

if __name__ == "__main__":
    main()    