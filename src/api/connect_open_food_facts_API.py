import logging
import time
import requests

from config.settings import load_environment
from src.exceptions.api_exceptions import ApiException

logger = logging.getLogger(__name__)

def fetch_products(
    env: str,
    category: str | None = None,
    page_size: int | None = None,
    max_pages: int | None = None,
    fields: list[str] | None = None
) -> list[dict]:
    """
    Retrieve products from Open Food Facts.
    Supports development and production environments.
    Returns a list of product dictionaries.
    """

    logger.debug("Starting API")

    config = load_environment(env)

    max_retries = int(config["max_retries"])
    request_delay = int(config["request_delay"])

    logger.debug(f"API retries {max_retries} delay {request_delay}")

    if page_size < 1 or max_pages < 1:
        raise ValueError("page_size and max_pages must be positive")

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
        "countries_tags_en": "united-kingdom",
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

        page_products = []
        
        for page in range(1, max_pages + 1):

            params["page"] = page

            logger.debug(
                "Environment: %s | Category: %s | Page: %s",
                env, category, page
            )

            try:
                for attempt in range(1, max_retries + 1):
                    response = session.get(
                        config["api_url"],
                        params=params,
                        timeout=30
                    )

                    logger.debug(f"API response: {response.status_code}")
                    if response.status_code==200:
                        data = response.json()
                        page_products = page_products + data.get("products", [])
                        logger.debug(
                            "Retrieved %s products from page %s",
                            len(page_products), page
                        )
                        break
            except requests.exceptions.RequestException as exc:
                ApiException.handleApiException(exc, "Open Food Facts API")
                logger.warning(
                    "Page %s, attempt %s, delaying %s sec, failed: %s",
                    page, attempt, request_delay, exc
                )

                if attempt == max_retries:
                    raise

                time.sleep(request_delay * (2 ** (attempt - 1)))

            
        logger.debug(
            "Total product retrieved %s",
            len(page_products)
        )    

        # Transform the API response
        for product in page_products:

            nutriments = product.get("nutriments") or {}

            all_products.append({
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

        logger.debug(
            "Page %s, attempt %s, delaying %s sec",
            page, attempt, request_delay
        )

        # Respect production search rate limits
        time.sleep(request_delay * (2 ** (attempt - 1)))

    return all_products