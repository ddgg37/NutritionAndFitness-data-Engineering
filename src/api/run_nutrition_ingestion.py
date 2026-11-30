
import json
import logging
import requests

#from datetime import datetime, timezone
from pathlib import Path    
from config.settings import load_environment,PROJECT_ROOT
from src.api.connect_open_food_facts_API import fetch_products
from src.exceptions.api_exceptions import ApiException

logger = logging.getLogger(__name__)

def run_nutrition_ingestion(
    env: str,    
    page_size: int | None = None,
    max_pages: int | None = None
) -> Path | None:

    logger.debug(f"Inside Run NutritionIngestion {env} - {page_size} - {max_pages}")

    config = load_environment(env)

    logger.debug(f"Meal categories {config["meal_categories"]} - type {type(config["meal_categories"])}")

    meal_categories = json.loads(config["meal_categories"])

    for meal_type, categories in meal_categories.items():

        logger.debug(f"Retrieving products for {meal_type} - categories {categories}")
        
        unique_categories = sorted({
            category
            for categories in meal_categories.values()
            for category in categories
        })

        for category in unique_categories:

            logger.debug(f"Retrieving category: {category}")

            try:
                products = fetch_products(
                    env,
                    category,
                    page_size,
                    max_pages,
                    None            
                )

                if not products:
                    logger.warning(f"No products returned for {category}")

                logger.debug(f"*** fetched {len(products)} products")

                new_json_file = save_products_to_json(
                        products=products,
                        env=env,
                        category=category
                    )
                
                logger.debug(f"*** new json file stored: {new_json_file}")
            except requests.exceptions.RequestException as exc:
                ApiException.handleApiException(exc, "Open Food Facts API")
                return None    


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

    logger.debug(f"***Storing json file: {output_path}")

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

    logger.debug(
        "***Saved %s unique products to %s",
        len(merged_products),
        output_path
    )

    return output_path