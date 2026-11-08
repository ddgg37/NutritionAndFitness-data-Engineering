"""Centralised config file for constants"""

from pathlib import Path
from dotenv import dotenv_values

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Pipeline configuration online or offline
PIPELINE_MODE = "online" 

def load_environment(env: str) -> dict:
    """It will load the settngs fron dev/prod environments configuration."""

    if env not in ("dev", "prod"):
        raise ValueError("Environment must be 'dev' or 'prod'")

    env_file = PROJECT_ROOT / f".env.{env}"

    if not env_file.is_file():
        raise FileNotFoundError(
            f"Environment file not found: {env_file}"
        )

    config = dotenv_values(env_file)

    for key in ("API_URL", "API_USER_AGENT"):
        if not config.get(key):
            raise ValueError(f"Missing {key} in {env_file.name}")

    if env == "dev":
        for key in ("API_USERNAME", "API_PASSWORD"):
            if not config.get(key):
                raise ValueError(f"Missing {key} in {env_file.name}")

    return {
        "api_url": config["API_URL"],
        "api_user_agent": config["API_USER_AGENT"],
        "api_username": config.get("API_USERNAME"),
        "api_password": config.get("API_PASSWORD"),
        "ofoods_json_path": config.get("OFOODS_JSON_PATH"),
        "compendium_json_path": config.get("COMPENDIUM_JSON_PATH"),
        "category": config.get("CATEGORY"),
        "max_pages": config.get("MAX_PAGES"),
        "page_size": config.get("PAGE_SIZE"),
        "request_delay": config.get("REQUEST_DELAY"),
        "max_retries": config.get("MAX_RETRIES")
    }

SQL_FILES = [
    "01_raw.sql",
    "02_staging_nutrition.sql",
    "02_staging_fitness.sql",
    "03_marts.sql",
    "04_activity_log.sql"
]

DB_PATH = PROJECT_ROOT / "data/database"

"""Test constants"""
DB_PATH_TEST = PROJECT_ROOT / "data/database/nutrition_fitness_dev.duckdb"
FITNESS_JSON_PATH_TEST = PROJECT_ROOT / "tests/data/fitness"
OFOODS_JSON_PATH_TEST = PROJECT_ROOT / "tests/data/nutrition"
FITNESS_PDF_PATH_TEST = PROJECT_ROOT / "data/raw/1_2024-adult-compendium_1_2024.pdf"

"""Test constants"""

API_URL_TEST = "https://world.openfoodfacts.net/api/v2/search"
CATEGORY_TEST = "breakfast-cereals"
MAX_PAGES_TEST = 3
PAGE_SIZE_TEST = 100

FIELDS_TEST = [
    "code",
    "product_name",
    "brands",
    "categories",
    "quantity",
    "serving_size",
    "countries",
    "nutriments"
]

#category_code = activity_code[:2]
#major_heading = MAJOR_HEADINGS.get(category_code)
MAJOR_HEADINGS = {
    "01": "Bicycling",
    "02": "Conditioning exercises",
    "03": "Dancing",
    "04": "Fishing and hunting",
    "05": "Home activities",
    "06": "Home repair",
    "07": "Inactivity",
    "08": "Lawn and garden",
    "09": "Miscellaneous",
    "10": "Music playing",
    "11": "Occupation",
    "12": "Running",
    "13": "Self-care",
    "14": "Sexual activity",
    "15": "Sports",
    "16": "Transportation",
    "17": "Walking",
    "18": "Water activities",
    "19": "Winter activities",
    "20": "Religious activities",
    "21": "Volunteer activities",
    "22": "Video games"
}