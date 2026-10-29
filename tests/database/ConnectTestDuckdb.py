from pathlib import Path
import duckdb
import logging
from config.logging_config import setup_logging

setup_logging(logging.INFO)
logger = logging.getLogger(__name__)

# Create or open a persistent database file
project_dir = Path(__file__).resolve().parent
logger.info("Database location path %s", project_dir)
con = duckdb.connect(project_dir / "test_nutrition_fitness.duckdb")

# Run a simple SQL query
result = con.execute("""
    SELECT
        'DuckDB is working!' AS message,
        100 AS test_value
""").fetchall()

logger.info(result)

con.close()
