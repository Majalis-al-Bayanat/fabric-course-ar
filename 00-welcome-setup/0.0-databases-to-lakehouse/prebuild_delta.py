# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb", "deltalake", "pyarrow"]
# ///
# Lesson 0.0 · one-off, off camera: build sales_delta with two commits
# Run from the demo folder, after step 2 of demo.sql has created sales.parquet:
#   uv run prebuild_delta.py
import duckdb
from deltalake import write_deltalake


def sales():
    # Fresh Arrow stream per write: a stream can only be read once
    return duckdb.sql("FROM 'sales.parquet'").to_arrow_reader()


write_deltalake("sales_delta", sales(), mode="overwrite")  # commit 0: create
write_deltalake("sales_delta", sales(), mode="overwrite")  # commit 1: new files; old ones stay until VACUUM
print("sales_delta ready")
