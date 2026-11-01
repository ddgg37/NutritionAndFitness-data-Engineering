"""Centralised config file for constants"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

"""Json related constants"""
FITNESS_JSON_PATH_RAW = PROJECT_ROOT / "data/raw/fitness"
OFOODS_JSON_PATH_TEST = PROJECT_ROOT / "test/data/openfoodfacts"

"""Fitness constants"""

FITNESS_PDF_PATH = PROJECT_ROOT / "data/raw/1_2024-adult-compendium_1_2024.pdf"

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


"""Nutrition constants"""

API_URL_MART = "https://world.openfoodfacts.org/api/v2/search"

API_URL_TEST = "https://world.openfoodfacts.net/api/v2/search"
TABLE_NAME_TEST = "food_products"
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
    "nutriments",
]