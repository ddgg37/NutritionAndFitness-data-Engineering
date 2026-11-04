import logging
import time
import requests
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

def fetch_products(
    env: str,
    category: str,
    page_size: int = 100,
    max_pages: int = 3,
    fields: list[str] | None = None
) -> list[dict]:
    """
    Retrieve products from Open Food Facts.

    Supports development and production environments.
    Returns a list of product dictionaries.
    """

    logger.info("Starting API")

    if page_size < 1 or max_pages < 1:
        raise ValueError("page_size and max_pages must be positive")

    config = load_environment(env)

    if fields is None:
        fields = [
            "code",
            "product_name",
            "brands",
            "categories",
            "quantity",
            "serving_size",
            "countries",
            "nutriments"
        ]

    params = {
        "categories_tags_en": category,
        "page_size": page_size,
        "fields": ",".join(fields)
    }

    all_products = []

    with requests.Session() as session:

        session.headers.update({
            "User-Agent": config["api_user_agent"],
            "Accept": "application/json"
        })

        # Staging requires Basic Authentication
        if env == "dev":
            session.auth = (
                config["api_username"],
                config["api_password"]
            )

        for page in range(1, max_pages + 1):

            params["page"] = page

            logger.info(
                "Environment: %s | Category: %s | Page: %s",
                env, category, page
            )

            response = session.get(
                config["api_url"],
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()
            products = data.get("products", [])

            all_products.extend(products)

            logger.info(
                "Retrieved %s products from page %s",
                len(products), page
            )

            # Stop if the API returns no more products
            if not products:
                break

            # Respect production search rate limits
            if env == "prod" and page < max_pages:
                time.sleep(7)

    return all_products