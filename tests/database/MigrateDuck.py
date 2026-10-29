
from pathlib import Path
import duckdb

project_root = Path(__file__).resolve().parents[2]

#source_path = project_root / "nutrition_fitness.duckdb"
target_path = project_root / "test_nutrition_fitness15.duckdb"


def sql_string(value: str) -> str:
    """Escape a string for use as a SQL string literal."""
    return "'" + value.replace("'", "''") + "'"


if not source_path.exists():
    raise FileNotFoundError(f"Source database not found: {source_path}")

if target_path.exists():
    raise FileExistsError(
        f"Target already exists: {target_path}\n"
        "Rename or remove the target only after checking its contents."
    )

con = duckdb.connect(":memory:")

try:
    source_sql = sql_string(source_path.as_posix())
    target_sql = sql_string(target_path.as_posix())

    con.execute(
        f"ATTACH {source_sql} AS source (READ_ONLY)"
    )

    con.execute(
        f"ATTACH {target_sql} AS compatible "
        "(STORAGE_VERSION 'v1.5.0')"
    )

    con.execute(
        "COPY FROM DATABASE source TO compatible"
    )

    print("Migration completed.")
    print(f"Original database: {source_path}")
    print(f"Compatible copy: {target_path}")

finally:
    con.close()
