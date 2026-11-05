
import argparse
import json
import logging
import requests

from datetime import datetime, timezone
from pathlib import Path
from config.settings import PROJECT_ROOT,load_environment
from config.LoggingConfig import LoggingConfig
from src.api.ConnectOpenFoodFactsAPI import fetch_products
from src.exceptions.ApiExceptions import ApiException

#python -m src.api.RunNutritionIngestion --env dev --category breakfast-cereals --page-size 100 --max-pages 5 --fields code product_name brands nutriments

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def run_nutrition_ingestion(
    env: str,
    category: str | None = None,
    page_size: int | None = None,
    max_pages: int | None = None
) -> Path | None:

    logger.info("Inside Run NutritionIngestion")

    config = load_environment(env)

    if category is None:
        category = config["category"]

    if page_size is None:
        page_size = int(config["page_size"])

    if max_pages is None:
        max_pages = int(config["max_pages"])

    products = fetch_products(
        env=env,
        category=category,
        page_size=page_size,
        max_pages=max_pages
    )

    if not products:
        return None

    return save_products_to_json(
        products=products,
        env=env,
        category=category
    )

def save_products_to_json(
    products: list[dict],
    env: str,
    category: str
) -> Path:
    """Save API products to a JSON file for Bronze ingestion."""

    logger.info(f"Environment: {env}")
    config = load_environment(env) 

    output_dir = PROJECT_ROOT / config["ofoods_json_path"]

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")

    filename = f"openfoodfacts_{env}_{category}_{timestamp}.json"
    output_path = output_dir / filename

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            products,
            file,
            ensure_ascii=False,
            indent=2
        )

    logger.info("Saved %s products to %s", len(products), output_path)

    return output_path


def main():

    logger.info("Accessing main")

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev"
    )

    parser.add_argument(
        "--category",
        default="breakfast-cereals"
    )

    parser.add_argument(
        "--page-size",
        type=int,
        default=100
    )

    parser.add_argument(
        "--max-pages",
        type=int,
        default=3
    )

    parser.add_argument(
        "--fields",
        nargs="+",
        default=[
            "code",
            "product_name",
            "brands",
            "nutriments"
        ]
    )

    args = parser.parse_args()

    logger.info(f"Starting main {args}")

    try:
        products = fetch_products(
            env=args.env,
            category=args.category,
            page_size=args.page_size,
            max_pages=args.max_pages,
            fields=args.fields
        )
    except requests.exceptions.RequestException as exc:
        ApiException.handleApiException(exc, "Open Food Facts API")
        return None    

    if not products:
        logger.warning("No products returned. No JSON file created.")
        return

    output_path = save_products_to_json(
        products=products,
        env=args.env,
        category=args.category
    )

    logger.info(f"Files path {output_path}")

if __name__ == "__main__":
    main()