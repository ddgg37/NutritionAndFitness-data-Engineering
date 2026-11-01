import logging
import time
import requests
import pandas as pd
import base64
from config.LoggingConfig import LoggingConfig
from src.exceptions.ApiExceptions import ApiException
from config.settings import (
    API_URL_TEST,
    CATEGORY_TEST,
    MAX_PAGES_TEST,
    PAGE_SIZE_TEST,
    OFOODS_JSON_PATH_TEST,
    FIELDS_TEST
)

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def fetchProducts():
    """Retrieve food products from Open Food Facts."""

    credentials = base64.b64encode(b"off:off").decode("utf-8")

    headers = {
        "Authorization": f"Basic {credentials}"
    }

    OFOODS_JSON_PATH_STAGING.mkdir(parents=True, exist_ok=True)

    with requests.Session() as session:
        session.headers.update(headers)

        for page in range(1, MAX_PAGES_STAGING + 1):

            params = {
                "categories_tags_en": CATEGORY_STAGING,
                "page": page,
                "page_size": PAGE_SIZE_STAGING,
                "fields": ",".join(FIELDS_STAGING),
            }

            logger.info("Requesting page %d", page)

            response = session.get(
                API_URL_STAGING,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()
            page_products = data.get("products", [])

            if not page_products:
                logger.info("No more products found.")
                break

            products = []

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
                    "energy_kcal_100g": nutriments.get("energy-kcal_100g"),
                    "proteins_100g": nutriments.get("proteins_100g"),
                    "carbohydrates_100g": nutriments.get("carbohydrates_100g"),
                    "fat_100g": nutriments.get("fat_100g"),
                })

            df = pd.DataFrame(products)

            output_path = (
                OFOODS_JSON_PATH_STAGING /
                f"OfoodsPage_{page}.json"
            )

            df.to_json(
                output_path,
                orient="records",
                indent=4,
                force_ascii=False
            )

            logger.info(
                "Saved %d products to %s",
                len(df),
                output_path
            )

            # Stay below the API search rate limit.
            if page < MAX_PAGES_STAGING:
                time.sleep(6)
                

def main():
    """Run extraction and export the data to Duckdb."""

    try:
        fetchProducts()
    except requests.exceptions.RequestException as exc:
        ApiException.handleApiException(exc, "Test Open Food Facts")
        return None    

"""
    try:
        saved_count = DuckdbExporter.saveProductsToDuckDB(df, OFOODS_JSON_PATH_STAGING)
        logger.info(
            "Processed %d product records into %s",
            saved_count,
            OFOODS_JSON_PATH_STAGING,
        )
    except Exception:
        logger.exception("Failed to save products to DuckDB.")
        raise

    logger.info("Exported %d products to %s", len(df), OFOODS_JSON_PATH_STAGING)
"""

if __name__ == "__main__":
    main()