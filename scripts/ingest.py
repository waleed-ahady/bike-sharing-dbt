"""Download the UCI files and load them without changing their values."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
URL = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
DB = DATA / "bike_sharing.duckdb"
COLUMNS = ["instant", "dteday", "season", "yr", "mnth", "holiday", "weekday",
           "workingday", "weathersit", "temp", "atemp", "hum", "windspeed",
           "casual", "registered", "cnt"]

def download(archive):
    if not archive.exists():
        print(f"Downloading {URL}")
        with urlopen(URL, timeout=60) as response:
            payload = response.read()
        with ZipFile(io.BytesIO(payload)) as z:
            if z.testzip() is not None:
                raise ValueError("Corrupt download")
        archive.write_bytes(payload)
    print("Archive SHA-256:", hashlib.sha256(archive.read_bytes()).hexdigest())
    folder = DATA / "source"
    folder.mkdir(exist_ok=True)
    with ZipFile(archive) as z:
        for filename in ("hour.csv", "day.csv"):
            matches = [n for n in z.namelist() if Path(n).name == filename]
            if len(matches) != 1:
                raise ValueError(f"Expected one {filename} in archive")
            (folder / filename).write_bytes(z.read(matches[0]))
    return folder

def validate(path, hourly):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        expected = COLUMNS.copy()
        if hourly:
            expected.insert(5, "hr")
        if header != expected:
            raise ValueError(f"Unexpected columns in {path}: {header}")
        count = sum(1 for _ in reader)
        if count == 0:
            raise ValueError(f"No rows in {path}")
        return count

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fixture", action="store_true", help="Use synthetic test data")
    group.add_argument("--archive", type=Path, help="Use a downloaded UCI ZIP")
    args = parser.parse_args()
    DATA.mkdir(exist_ok=True)
    folder = ROOT / "tests/fixtures" if args.fixture else download(args.archive or DATA / "bike_sharing.zip")
    counts = {name: validate(folder / f"{name}.csv", name == "hour") for name in ("hour", "day")}
    if not args.fixture and counts != {"hour": 17379, "day": 731}:
        raise ValueError(f"Unexpected source row counts: {counts}. Check the dataset version.")
    (DATA / "build.ok").unlink(missing_ok=True)
    with duckdb.connect(str(DB)) as con:
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute("CREATE SCHEMA IF NOT EXISTS raw")
            for name, count in counts.items():
                path = str(folder / f"{name}.csv")
                con.execute(f"CREATE OR REPLACE TABLE raw.{name} AS SELECT * FROM read_csv(?, header=true, all_varchar=true)", [path])
                loaded = con.execute(f"SELECT count(*) FROM raw.{name}").fetchone()[0]
                if loaded != count:
                    raise ValueError(f"Row count mismatch for {name}")
                print(f"raw.{name}: {loaded:,} rows")
            con.execute("CREATE OR REPLACE TABLE raw.load_info (dataset VARCHAR)")
            con.execute("INSERT INTO raw.load_info VALUES (?)", ["Synthetic fixture" if args.fixture else "UCI Bike Sharing (2011–2012)"])
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise

if __name__ == "__main__":
    main()
