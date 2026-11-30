# Bike sharing analytics with dbt

This project looks at bike rentals in Washington, DC, during 2011 and 2012. It uses Python to load public CSV files into DuckDB, dbt to prepare and test the data, and Streamlit to display the results.

The dashboard answers three questions:

- How did daily rental counts change over time?
- At what hours were bikes rented most often on working and non-working days?
- How did rental counts differ by weather conditions?

## Data

The [UCI Bike Sharing dataset](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset) contains historical counts from Capital Bikeshare. The original archive includes `hour.csv` (17,379 recorded hours) and `day.csv` (731 days). Each row contains counts, not individual trips or unique riders.

The hourly file is used to build the reporting tables. The daily file is kept separate so that calculated totals can be checked against the published daily totals. The script downloads the data directly from UCI; the original files are not committed to Git.

Source: Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. [DOI: 10.24432/C5W894](https://doi.org/10.24432/C5W894). Data license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## How the data moves

```mermaid
flowchart TD
    A[UCI ZIP archive] --> B[Python download and load]
    B --> C[raw.hour]
    B --> D[raw.day]
    C --> E[stg_hourly]
    D --> F[stg_daily]
    E --> G[fct_hourly_rentals]
    G --> H[mart_daily_rentals]
    G --> I[mart_hourly_patterns]
    G --> J[mart_weather_rentals]
    F --> K[Daily totals test]
    H --> K
    H --> L[Streamlit dashboard]
    I --> L
    J --> L
```

All raw tables and dbt models live in `data/bike_sharing.duckdb`. The dashboard reads the final tables, not the CSV files. See [the walkthrough](docs/walkthrough.md) for the commands, SQL and expected results at each step.

## Run locally

You need Python 3.11 and internet access to install packages and download the dataset. Open a terminal in the repository folder.

```bash
python -m venv .venv
```

Activate the environment (macOS/Linux):

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies and run the pipeline:

```bash
python -m pip install -r requirements.txt
python scripts/run_pipeline.py
```

The pipeline downloads the source files, loads both raw tables, runs `dbt build`, and checks the totals across the reporting tables. If a check fails, it stops and does not mark the dashboard data as ready.

Start the dashboard:

```bash
python -m streamlit run dashboard.py
```

Open <http://localhost:8501>. Choose a date range in the sidebar. You can also download the daily data as a CSV.

If the automatic download fails, download the ZIP from the UCI page and run:

```bash
python scripts/run_pipeline.py --archive /path/to/bike-sharing-dataset.zip
```

Stop the dashboard before rebuilding the database.

## dbt models

| Model | Materialization | What it contains |
| --- | --- | --- |
| `stg_hourly` | View | Typed hourly records and weather labels |
| `stg_daily` | View | Published daily counts |
| `fct_hourly_rentals` | Table | One row per observed hour |
| `mart_daily_rentals` | Table | Rental totals per date |
| `mart_hourly_patterns` | Table | Counts by date, hour and working-day flag |
| `mart_weather_rentals` | Table | Counts and observed hours by date and weather |

The tests check identifiers, missing values, rental counts and whether hourly totals agree with the daily source. Missing hours are not filled with zero. Hour and weather averages divide rental counts by the number of recorded hours. See [metric definitions](docs/metrics.md).

To inspect the database and open the dbt documentation:

```bash
python scripts/inspect_db.py "SELECT * FROM analytics.mart_daily_rentals LIMIT 5"
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

## Test without the public dataset

```bash
python scripts/run_pipeline.py --fixture
python scripts/check_dashboard.py
```

The fixture is made-up data with four hourly rows, two daily rows and 100 rentals. It replaces the local database contents, so run the regular pipeline again to restore the public dataset. GitHub Actions uses the fixture to test the pipeline and dashboard without downloading the source data.

## Repository layout

```text
bike-sharing-dbt/
├── .github/workflows/ci.yml
├── data/                   # downloaded files and database (ignored by Git)
├── docs/                   # walkthrough and metric definitions
├── models/
│   ├── staging/            # sources, cleaning and tests
│   └── marts/              # fact table and reporting tables
├── scripts/                # ingestion, execution and checks
├── tests/                  # SQL tests and small test CSVs
├── dashboard.py
├── dbt_project.yml
├── profiles.yml
└── requirements.txt
```

## Notes

This is a local batch project using a fixed historical dataset. Each run replaces the raw tables and rebuilds the reporting tables. There is no live feed or cloud deployment. Weather comparisons show associations, not the effect of weather on rental demand. Season codes are retained as numbers because versions of the source documentation use different labels.

The code has been checked locally for syntax and the transformation logic has been checked against the fixture with an independent SQL engine. The full dbt/Streamlit run and public-data download still need to be verified in an environment with package and network access. The included GitHub Actions workflow has not yet been run.
