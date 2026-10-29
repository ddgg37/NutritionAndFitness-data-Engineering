import logging
import time
import requests
import pandas as pd
from pathlib import Path
import base64
from config.LoggingConfig import LoggingConfig
from src.exceptions.ApiExceptions import ApiException
from src.CSVtoDuckdbExporter import CSVtoDuckdbExporter

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

# the API url is staging location
API_URL = "https://world.openfoodfacts.net/api/v2/search"
CATEGORY = "breakfast-cereals"
MAX_PAGES = 3
PAGE_SIZE = 100

#OUTPUT_PATH = Path("data/test/openfoodfacts_products.csv")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data/test/openfoodfacts_staging.duckdb"
TABLE_NAME = "food_products"


FIELDS = [
    "code",
    "product_name",
    "brands",
    "categories",
    "quantity",
    "serving_size",
    "countries",
    "nutriments",
]


def fetchProducts():
    """Retrieve food products from Open Food Facts."""

    products = []

    # Encode "off:off" to Base64
    credentials = base64.b64encode(b"off:off").decode("utf-8")

    headers = {
        "Authorization": f"Basic {credentials}"
    }

    with requests.Session() as session:
        session.headers.update(headers)

        for page in range(1, MAX_PAGES + 1):
            params = {
                "categories_tags_en": CATEGORY,
                "page": page,
                "page_size": PAGE_SIZE,
                "fields": ",".join(FIELDS),
            }

            logger.info("Requesting page %d", page)

            response = session.get(
                API_URL,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()
            page_products = data.get("products", [])

            if not page_products:
                logger.info("No more products found.")
                break

            for product in page_products:
                nutriments = product.get("nutriments") or {}

                products.append({
                    "product_code": product.get("code"),
                    "product_name": product.get("product_name"),
                    "brands": product.get("brands"),
                    "categories": product.get("categories"),
                    "quantity": product.get("quantity"),
                    "serving_size": product.get("serving_size"),
                    "countries": product.get("countries"),
                    "energy_kcal_100g": nutriments.get(
                        "energy-kcal_100g"
                    ),
                    "proteins_100g": nutriments.get("proteins_100g"),
                    "carbohydrates_100g": nutriments.get(
                        "carbohydrates_100g"
                    ),
                    "fat_100g": nutriments.get("fat_100g"),
                })

            logger.info(
                "Retrieved %d products from page %d",
                len(page_products),
                page
            )

            # Stay below the API search rate limit.
            if page < MAX_PAGES:
                time.sleep(6)

    return pd.DataFrame(products)


def main():
    """Run extraction and export the data to CSV."""

    try:
        df = fetchProducts()
    except requests.exceptions.RequestException as exc:
        ApiException.handleApiException(exc, "Test Open Food Facts")
        return None    

    if df.empty:
        logger.warning("No products retrieved.")
        return

    try:
        saved_count = CSVtoDuckdbExporter.saveProductsToDuckDB(df, DB_PATH)
        logger.info(
            "Processed %d product records into %s",
            saved_count,
            DB_PATH,
        )
    except Exception:
        logger.exception("Failed to save products to DuckDB.")
        raise



    #OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    #df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    logger.info("Exported %d products to %s", len(df), DB_PATH)


if __name__ == "__main__":
    main()