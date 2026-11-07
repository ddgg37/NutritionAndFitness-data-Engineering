import logging
import time
import requests
from config.LoggingConfig import LoggingConfig
from config.settings import load_environment

LoggingConfig.setupLogging(logging.INFO)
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

    logger.info("Starting API")

    config = load_environment(env)

    if category is None:
        category = config["category"]

    if page_size is None:
        page_size = int(config["page_size"])

    if max_pages is None:
        max_pages = int(config["max_pages"])

    max_retries = int(config["max_retries"])
    request_delay = int(config["request_delay"])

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
        #"countries_tags_en": "united-kingdom",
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

            try:
                for attempt in range(1, max_retries + 1):
                    response = session.get(
                        config["api_url"],
                        params=params,
                        timeout=30
                    )

                    logger.info(f"API response: {response.status_code}")
                    if response.status_code==200:
                        break
            except (requests.RequestException, ValueError) as exc:
                logger.warning(
                    "Page %s, attempt %s failed: %s",
                    page, attempt, exc
                )

                if attempt == max_retries:
                    raise

                time.sleep(request_delay * (2 ** (attempt - 1)))


            #Checking the https status 
            res = response.raise_for_status()
            
            data = response.json()
            page_products = data.get("products", [])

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




        logger.info(
            "Retrieved %s products from page %s",
            len(page_products), page
        )

        # Stop if the API returns no more products
        #if not page_products:
        #    break

        # Respect production search rate limits
        if env == "prod" and page < max_pages:
            time.sleep(7)

    return all_products