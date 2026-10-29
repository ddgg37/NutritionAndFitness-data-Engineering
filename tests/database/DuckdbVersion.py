import duckdb

con = duckdb.connect(
    "nutrition_fitness_compatible.duckdb",
    config={"storage_compatibility_version": "v1.5.0"}
)

print(duckdb.__version__)
con.close()