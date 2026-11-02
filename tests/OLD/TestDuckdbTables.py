
import duckdb
from pathlib import Path

project_dir = Path(__file__).resolve().parent
db_path = project_dir / "test_nutrition_fitness15.duckdb"

print("DuckDB version:", duckdb.__version__)
print("Database path:", db_path)
print("Database exists:", db_path.exists())

try:
    con = duckdb.connect(str(db_path), read_only=True)
    print(con.execute("SHOW TABLES").fetchall())
    con.close()
except Exception as exc:
    print(f"Could not open database: {exc}")
