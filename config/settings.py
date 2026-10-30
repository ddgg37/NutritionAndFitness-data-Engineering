"""Centralised config file for constants"""

from pathlib import Path

#ROOT = Path(__file__).parent
PROJECT_ROOT = Path(__file__).resolve().parents[1]

"""Duckdb related constants"""
FITNESS_DUCKDB_PATH_STAGING = PROJECT_ROOT / "data/test/nutrition_fitness_staging.duckdb"
OFOODS_DB_PATH_STAGING = PROJECT_ROOT / "data/test/openfoodfacts_staging.duckdb"

"""Compendium constants"""

FITNESS_PDF_PATH = PROJECT_ROOT / "data/raw/1_2024-adult-compendium_1_2024.pdf"
CSV_PATH = PROJECT_ROOT / "data/processed/compendium_activities.csv"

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
    "22": "Video games",
}


"""Nutrition food facts constants"""

OFOODS_OUTPUT_PATH = PROJECT_ROOT / "data/processed/openfoodfacts_products.csv"


API_URL_LIVE = "https://world.openfoodfacts.org/api/v2/search"

API_URL_STAGING = "https://world.openfoodfacts.net/api/v2/search"
TABLE_NAME_STAGING = "food_products"
CATEGORY_STAGING = "breakfast-cereals"
MAX_PAGES_STAGING = 3
PAGE_SIZE_STAGING = 100

FIELDS_STAGING = [
    "code",
    "product_name",
    "brands",
    "categories",
    "quantity",
    "serving_size",
    "countries",
    "nutriments",
]