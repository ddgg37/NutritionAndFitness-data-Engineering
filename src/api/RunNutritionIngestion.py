
import json
import logging
import requests

#from datetime import datetime, timezone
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
    """Save API products to a JSON file for Bronze ingestion.
    We are going to create a unique json file from each category"""

    config = load_environment(env)

    output_dir = PROJECT_ROOT / config["ofoods_json_path"]
    output_dir.mkdir(parents=True, exist_ok=True)

    # One file per environment and category
    output_path = output_dir / f"openfoodfacts_{env}_{category}.json"

    # Load existing products
    existing_products = []

    if output_path.exists():
        with output_path.open("r", encoding="utf-8") as file:
            existing_products = json.load(file)

    # Merge existing and new products, using barcode as unique identifier
    products_by_code = {
        product["product_code"]: product
        for product in existing_products
        if product.get("product_code")
    }

    for product in products:
        code = product.get("product_code")

        if code:
            products_by_code[code] = product

    # Convert dictionary back to a list
    merged_products = list(products_by_code.values())

    # Save updated JSON
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            merged_products,
            file,
            ensure_ascii=False,
            indent=2
        )

    logger.info(
        "Saved %s unique products to %s",
        len(merged_products),
        output_path
    )

    return output_path