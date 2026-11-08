
import json
import logging
import requests

from datetime import datetime, timezone
from pathlib import Path
from config.settings import PROJECT_ROOT,load_environment
from config.LoggingConfig import LoggingConfig
from src.api.ConnectOpenFoodFactsAPI import fetch_products
from src.exceptions.ApiExceptions import ApiException

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def run_nutrition_ingestion(
    env: str,
    category: str | None = None,
    page_size: int | None = None,
    max_pages: int | None = None
) -> Path | None:

    logger.info(f"Inside Run NutritionIngestion {env} - {category} - {page_size} - {max_pages}")

    try:
        products = fetch_products(
            env,
            category,
            page_size,
            max_pages            
        )
    except requests.exceptions.RequestException as exc:
        ApiException.handleApiException(exc, "Open Food Facts API")
        return None    

    if not products:
        logger.warning("No products returned. No JSON file created.")
        return

    output_path = save_products_to_json(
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
