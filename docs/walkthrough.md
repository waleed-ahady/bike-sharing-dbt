# Step-by-step walkthrough

Start in the repository root with the virtual environment activated and dependencies installed. The commands below show what happens inside the pipeline. If you have no network access after installing packages, add `--fixture` to the ingestion command to use the small test files instead. Stop Streamlit before changing the database.

## 1. Load the raw files

```bash
python scripts/ingest.py
python scripts/inspect_db.py "SELECT * FROM raw.hour LIMIT 5"
```

Open `scripts/ingest.py`. It downloads the ZIP once, extracts the two CSV files, checks their headers and row counts, and creates the raw tables. It uses a transaction so both tables are loaded together or neither change is committed.

The important SQL is:

```sql
CREATE OR REPLACE TABLE raw.hour AS
SELECT * FROM read_csv(?, header=true, all_varchar=true)
```

The question mark is replaced with the CSV path through a DuckDB parameter. All columns are loaded as text; dbt will set their types later. The public files have 17,379 hourly rows and 731 daily rows. The fixture has four hourly rows and two daily rows.

## 2. Connect dbt

```bash
dbt debug --profiles-dir .
```

`dbt_project.yml` tells dbt where the model and test files are and how to build them. `profiles.yml` points to the same DuckDB file used by Python. The `analytics` schema is where dbt creates its models. There is no password because the database is a local file.

## 3. Register sources and clean the data

Open `models/staging/sources.yml`. It registers the two raw tables. The `source()` function refers to an existing input table rather than creating one.

```bash
dbt run --select stg_hourly stg_daily --profiles-dir .
python scripts/inspect_db.py "SELECT * FROM analytics.stg_hourly LIMIT 5"
```

In `stg_hourly.sql`, the query converts identifiers and counts to integers, the date to a date type, and weather codes into labels. For example:

```sql
cast(dteday as date) as rental_date,
cast(hr as integer) as rental_hour,
cast(cnt as integer) as total_rentals
```

A model is a SELECT statement. dbt compiles the Jinja expression `{{ source('bike_raw', 'hour') }}` to a database relation and builds a view around the query. A view saves the query definition; it does not store another copy of the records.

## 4. Build the fact table

```bash
dbt run --select +fct_hourly_rentals --profiles-dir .
python scripts/inspect_db.py "SELECT * FROM analytics.fct_hourly_rentals LIMIT 5"
```

`fct_hourly_rentals.sql` uses `{{ ref('stg_hourly') }}`. That tells dbt to resolve the table name and record the dependency. The `+` in the command selects upstream models too. dbt builds them before the fact table.

The fact table adds a timestamp made from the date and hour. It still has one row per observed hour. Unlike the staging views, the fact table stores the result of the query physically.

## 5. Build the reporting tables

```bash
dbt run --select mart_daily_rentals mart_hourly_patterns mart_weather_rentals --profiles-dir .
python scripts/inspect_db.py "SELECT * FROM analytics.mart_daily_rentals ORDER BY rental_date LIMIT 5"
```

The daily model groups hourly records by date:

```sql
select rental_date,
       count(*) as observed_hours,
       sum(casual_rentals) as casual_rentals,
       sum(registered_rentals) as registered_rentals,
       sum(total_rentals) as total_rentals
from {{ ref('fct_hourly_rentals') }}
group by rental_date
```

In the fixture, January 1 has two observed hours with 20 and 30 rentals, so the daily model stores 50 rentals. January 3 has 40 and 10, also 50. The real data covers 731 days.

The hour and weather models keep the date as part of the grouping. This lets the dashboard apply a date filter before it calculates averages.

## 6. Test the data

```bash
dbt test --profiles-dir .
```

YAML tests check that key columns are unique and required values are present. SQL tests return rows that break a rule. For example, `tests/valid_hourly_values.sql` checks whether any hourly total differs from the sum of casual and registered rentals.

`tests/daily_totals_match_source.sql` joins the calculated daily mart to the original daily totals and returns dates with mismatches or missing records. It should return no rows. This checks the calculation against a separate source file.

To see a failing test, make a temporary copy of the fixture files, change the first hourly `cnt` from 20 to 21 without changing `casual` or `registered`, and run `python scripts/run_pipeline.py --fixture`. The test should fail. Restore the original fixture before continuing; don't commit the altered file.

## 7. Build everything in one command

```bash
python scripts/run_pipeline.py
```

For the fixture, use `python scripts/run_pipeline.py --fixture` instead. The script runs ingestion, `dbt build` and `scripts/check_results.py` in that order. The last check compares totals between the fact table and all three reporting tables. The fixture should report 100 rentals. The expected public-data total is 3,292,679 rentals; the script checks that value when it runs.

`dbt build` executes models and tests in dependency order. A failing test can stop dependent models from rebuilding. Previous database objects may still exist; the pipeline is not a database-wide transaction. A local success marker is removed before loading and recreated only when all checks pass. The dashboard checks for this marker.

## 8. View the lineage and generated SQL

```bash
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

Open the local documentation URL printed by dbt. Explore the lineage graph and model descriptions. You can inspect the compiled SQL under `target/compiled/` and the SQL used to create models under `target/run/`. Stop the documentation server with Ctrl+C when finished.

## 9. Open the dashboard

```bash
python -m streamlit run dashboard.py
```

Streamlit queries the three reporting tables with DuckDB and loads the results into Pandas. Changing the date range filters all three datasets. The KPI cards and charts are then calculated from the filtered results. The dashboard does not run dbt or write to the database.

In fixture mode, the total is 100, the average per observed day is 50, the registered rental share is 80%, and there are four observed hours. The real dataset will show its own results after a successful run.

## 10. Publish the project on GitHub

Create an empty GitHub repository, then run the following in this folder (replace the remote URL with yours):

```bash
git init
git add .
git commit -m "Add bike sharing analytics project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bike-sharing-dbt.git
git push -u origin main
```

GitHub renders the Mermaid diagram in the README. The workflow in `.github/workflows/ci.yml` installs dependencies, builds the fixture, generates dbt documentation and checks the dashboard metrics. Look in the Actions tab to see the results. The downloaded source files, database, virtual environment and dbt artifacts stay outside Git.

After you run the full public-data project, consider adding your own dashboard screenshot to the README and choosing a license for the repository code. The dataset attribution and its license are already recorded.
