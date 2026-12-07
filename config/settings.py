import os
import logging

from pathlib import Path
from dotenv import dotenv_values

logger = logging.getLogger(__name__)

"""Centralised config file for constants"""

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEPLOYMENT="cloud" #local or cloud

# Pipeline configuration online or offline
PIPELINE_ONLINE_MODE = "online" 

#For basal metabolic rate
SEDENTARY_ACTIVITY_FACTOR = 1.2

def load_environment(env: str) -> dict:
    """It will load the settngs fron dev/prod environments configuration."""


    deployment = os.getenv("DEPLOYMENT", "local")

    logger.debug(f"Loading environment in settings: {env}")

    if env not in ("dev", "prod"):
        raise ValueError("Environment must be 'dev' or 'prod'")

    env_file = PROJECT_ROOT / f".env.{env}"

    if not env_file.is_file():
        raise FileNotFoundError(
            f"Environment file not found: {env_file}"
        )

    config = dotenv_values(env_file)
    

    if deployment == "local":
        env_secret_file = PROJECT_ROOT / f".env.{env}.secrets"

        if not env_secret_file.is_file():
            raise FileNotFoundError(
                f"Environment file not found: {env_secret_file}"
            )

        config_secret = dotenv_values(env_secret_file)

        if env == "dev":
            for key in ("API_USERNAME", "API_PASSWORD"):
                if not config_secret.get(key):
                    raise ValueError(f"Missing {key} in {env_file.name}")


    api_config = {}
    api_username_str = ""
    api_password_str = ""

    for key in ("API_URL", "API_USER_AGENT"):

        if deployment == "cloud":
            value = os.getenv(key)            
        else:
            value = config_secret.get(key)
    
        if not value:
            source = "Capi_usernameloud secrets" if deployment == "cloud" else env_file.name

            raise ValueError(f"Missing {key} in {source}")

        api_config[key] = value

    if deployment != "cloud" and env == "dev":
        api_username_str = config_secret.get("API_USERNAME")
        api_password_str = config_secret.get("API_PASSWORD")

    return {
        "api_url": api_config["API_URL"],
        "api_user_agent": api_config["API_USER_AGENT"],        
        "api_username": api_username_str,
        "api_password": api_password_str,
        "ofoods_json_path": config.get("OFOODS_JSON_PATH"),
        "compendium_json_path": config.get("COMPENDIUM_JSON_PATH"),
        "category": config.get("CATEGORY"),
        "max_pages": config.get("MAX_PAGES"),
        "page_size": config.get("PAGE_SIZE"),
        "request_delay": config.get("REQUEST_DELAY"),
        "max_retries": config.get("MAX_RETRIES"),
        "meal_categories": config.get("MEAL_CATEGORIES"),
        "max_products_per_meal": config.get("MAX_PRODUCTS_PER_MEAL"),
        "max_products_per_food_group": config.get("MAX_PRODUCTS_PER_FOOD_GROUP")                
    }

SQL_FILES = [
    "01_raw.sql",
    "02_staging_nutrition.sql",
    "02_staging_fitness.sql",
    "03_marts.sql",
    "04_activity_log.sql",
    "05_food_log.sql",    
    "06_energy_balance.sql",
    "07_weekly_energy_balance.sql"
]

DB_PATH = PROJECT_ROOT / "data/database"

LOG_FILE = PROJECT_ROOT / "logs/nutrition_fitness.log"
