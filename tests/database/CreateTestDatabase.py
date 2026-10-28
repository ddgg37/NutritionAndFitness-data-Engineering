from pathlib import Path
import duckdb
import logging
from config.logging_config import setup_logging

setup_logging(logging.INFO)
logger = logging.getLogger(__name__)

# Create the test database in the current project directory
project_dir = Path(__file__).resolve().parent
logger.info("Database location path %s", project_dir)
db_path = project_dir / "test_nutrition_fitness.duckdb"

con = duckdb.connect(str(db_path))

logger.info(f"Database created/opened at: {db_path}")
logger.info(con.execute("SELECT version()").fetchone())

con.close()