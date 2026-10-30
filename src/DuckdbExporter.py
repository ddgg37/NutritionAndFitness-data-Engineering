
import logging
import pandas as pd
import duckdb
from pathlib import Path

from config.LoggingConfig import LoggingConfig

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

class DuckdbExporter:

    @staticmethod
    def saveNutritionProductsToDuckDB(df: pd.DataFrame, dbPath) -> int:
        """Insert new products and update products already in DuckDB."""

        if df.empty:
            logger.warning("No products to save.")
            return 0

        # A product code is required for identifying a product.
        df = df.dropna(subset=["product_code"]).copy()
        df["product_code"] = df["product_code"].astype(str)

        if df.empty:
            logger.warning("No products with valid product codes.")
            return 0

        # Convert nutritional values to numeric types.
        numeric_columns = [
            "energy_kcal_100g",
            "proteins_100g",
            "carbohydrates_100g",
            "fat_100g",
        ]

        for column in numeric_columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

        dbPath.parent.mkdir(parents=True, exist_ok=True)

        con = duckdb.connect(str(dbPath))

        try:
            con.execute("""
                CREATE TABLE IF NOT EXISTS food_products (
                    product_code VARCHAR PRIMARY KEY,
                    product_name VARCHAR,
                    brands VARCHAR,
                    categories VARCHAR,
                    quantity VARCHAR,
                    serving_size VARCHAR,
                    countries VARCHAR,
                    energy_kcal_100g DOUBLE,
                    proteins_100g DOUBLE,
                    carbohydrates_100g DOUBLE,
                    fat_100g DOUBLE
                )
            """)

            # Register the DataFrame temporarily for SQL insertion.
            con.register("products_df", df)

            try:
                con.execute("""
                    INSERT INTO food_products BY NAME
                    SELECT * FROM products_df
                    ON CONFLICT (product_code) DO UPDATE SET
                        product_name = excluded.product_name,
                        brands = excluded.brands,
                        categories = excluded.categories,
                        quantity = excluded.quantity,
                        serving_size = excluded.serving_size,
                        countries = excluded.countries,
                        energy_kcal_100g = excluded.energy_kcal_100g,
                        proteins_100g = excluded.proteins_100g,
                        carbohydrates_100g = excluded.carbohydrates_100g,
                        fat_100g = excluded.fat_100g
                """)
            finally:
                con.unregister("products_df")

            saved_count = con.execute(
                "SELECT COUNT(*) FROM food_products"
            ).fetchone()[0]

            logger.info(
                "Database contains %d products in total.",
                saved_count,
            )

            return len(df)

        finally:
            con.close()


    @staticmethod
    def saveFitnessDataToDuckDB(df: pd.DataFrame, dbPath) -> int:
        """Because Compendium allow us kust downloading the CSV file with all exercises, 
         I created this method to export CSV to Duckdb."""

        if df.empty:
            logger.warning("No products to save.")
            return 0

        # A product code is required for identifying a product.
        df = df.dropna(subset=["product_code"]).copy()
        df["product_code"] = df["product_code"].astype(str)

        if df.empty:
            logger.warning("No products with valid product codes.")
            return 0

        # Convert nutritional values to numeric types.
        numeric_columns = [
            "energy_kcal_100g",
            "proteins_100g",
            "carbohydrates_100g",
            "fat_100g",
        ]

        for column in numeric_columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

        dbPath.parent.mkdir(parents=True, exist_ok=True)

        con = duckdb.connect(str(dbPath))

        try:
            con.execute("""
                CREATE TABLE IF NOT EXISTS food_products (
                    product_code VARCHAR PRIMARY KEY,
                    product_name VARCHAR,
                    brands VARCHAR,
                    categories VARCHAR,
                    quantity VARCHAR,
                    serving_size VARCHAR,
                    countries VARCHAR,
                    energy_kcal_100g DOUBLE,
                    proteins_100g DOUBLE,
                    carbohydrates_100g DOUBLE,
                    fat_100g DOUBLE
                )
            """)

            # Register the DataFrame temporarily for SQL insertion.
            con.register("products_df", df)

            try:
                con.execute("""
                    INSERT INTO food_products BY NAME
                    SELECT * FROM products_df
                    ON CONFLICT (product_code) DO UPDATE SET
                        product_name = excluded.product_name,
                        brands = excluded.brands,
                        categories = excluded.categories,
                        quantity = excluded.quantity,
                        serving_size = excluded.serving_size,
                        countries = excluded.countries,
                        energy_kcal_100g = excluded.energy_kcal_100g,
                        proteins_100g = excluded.proteins_100g,
                        carbohydrates_100g = excluded.carbohydrates_100g,
                        fat_100g = excluded.fat_100g
                """)
            finally:
                con.unregister("products_df")

            saved_count = con.execute(
                "SELECT COUNT(*) FROM food_products"
            ).fetchone()[0]

            logger.info(
                "Database contains %d products in total.",
                saved_count,
            )

            return len(df)

        finally:
            con.close()
