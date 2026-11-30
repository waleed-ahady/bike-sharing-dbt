"""Run a read-only SQL query against the local database."""
import sys
from pathlib import Path
import duckdb

DB = Path(__file__).resolve().parents[1] / "data/bike_sharing.duckdb"
if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "SHOW ALL TABLES"
    with duckdb.connect(str(DB), read_only=True) as con:
        print(con.execute(query).df().to_string(index=False))
