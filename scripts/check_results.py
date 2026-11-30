"""Check totals across all reporting tables after dbt build."""
from pathlib import Path
import duckdb

DB = Path(__file__).resolve().parents[1] / "data/bike_sharing.duckdb"

def main():
    with duckdb.connect(str(DB), read_only=True) as con:
        dataset = con.execute("select dataset from raw.load_info").fetchone()[0]
        expected = (4, 2, 100) if dataset == "Synthetic fixture" else (17379, 731, 3292679)
        fact_count, fact_total = con.execute("select count(*), sum(total_rentals) from analytics.fct_hourly_rentals").fetchone()
        days, daily_total = con.execute("select count(*), sum(total_rentals) from analytics.mart_daily_rentals").fetchone()
        if (fact_count, days, fact_total) != expected:
            raise ValueError(f"Unexpected results: {(fact_count, days, fact_total)} != {expected}")
        for table in ("mart_hourly_patterns", "mart_weather_rentals"):
            total, hours = con.execute(f"select sum(total_rentals), sum(observed_hours) from analytics.{table}").fetchone()
            if (total, hours) != (fact_total, fact_count):
                raise ValueError(f"Totals do not match in {table}")
        if daily_total != fact_total:
            raise ValueError("Daily total does not match fact table")
        print(f"{dataset}: {fact_count:,} hours, {days:,} days, {fact_total:,} rentals")

if __name__ == "__main__":
    main()
