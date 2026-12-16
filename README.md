# Fantasy Premier League — Data Engineering Pipeline

An end-to-end data engineering project that extracts Fantasy Premier League (FPL) data, transforms it into analytical datasets, loads it into PostgreSQL, orchestrates the workflow with Apache Airflow, and visualizes player performance using Tableau Public.

## Project Overview

This project demonstrates a complete data engineering workflow, from API ingestion to analytics and visualization.

### Architecture

```text
             Fantasy Premier League API
                       |
                       v
                Python Extraction
                       |
                       v
                  Raw JSON Data
                       |
                       v
              Python Transformation
                       |
                       v
               Processed CSV Data
                       |
                       v
                   PostgreSQL
                       |
                       v
              Analytics Data Model
                       |
                       v
                Tableau Public

       Apache Airflow orchestrates the pipeline
```

## Technology Stack

- **Python** — API extraction and data transformation
- **Pandas** — data manipulation and processing
- **PostgreSQL** — relational database and analytics warehouse
- **Apache Airflow** — workflow orchestration and scheduling
- **SQL** — data modelling and analytics
- **Docker** — containerized infrastructure
- **Tableau Public** — interactive data visualization
- **pytest** — automated testing
- **GitHub Actions** — continuous integration (CI)
- **Git and GitHub** — version control and project hosting

## Pipeline Features

- Extracts player, team, position and fixture data from the FPL API.
- Stores timestamped raw JSON responses.
- Transforms API data into structured datasets using Pandas.
- Validates data integrity, including unique identifiers and foreign key relationships.
- Enriches player and fixture datasets with team and position information.
- Loads staging tables into PostgreSQL.
- Uses primary and foreign key constraints for data integrity.
- Maintains analytical dimensions and fact tables.
- Captures player performance snapshots over time.
- Orchestrates the daily workflow through an Apache Airflow DAG.
- Runs automated tests locally and through GitHub Actions.

## Testing and Continuous Integration

The project includes automated tests using **pytest** to verify transformation logic, data validation, fixture enrichment and the overall transformation workflow.

Run the tests locally from the project root:

```bash
source .venv/bin/activate
PYTHONPATH=src pytest -v --rootdir=.
```

GitHub Actions automatically runs the test suite when changes are pushed to the `main` branch or when a pull request targets `main`.

The workflow is defined in:

```text
.github/workflows/tests.yml
```

This helps detect regressions and ensures that changes are tested before being integrated.

## Tableau Dashboard

Explore the interactive dashboard:

[FPL Analytics — Player Performance Dashboard](https://public.tableau.com/app/profile/vasilis.kaminakis/viz/FPLAnalyticsPlayerPerformanceDashboard/FPLANALYTICSPLAYERPERFORMANCE)

### Dashboard Preview

![FPL Analytics Dashboard](images/tableau_dashboard.png)

The dashboard includes:

- Top 10 players by total points.
- Top 10 players by points per million.
- Player position filtering.
- Key performance indicators, including total players, highest points and average player price.

## Project Structure

```text
fpl-data-engineering/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── dags/
│   └── fpl_pipeline_dag.py
│
├── src/
│   └── fpl_pipeline/
│       ├── __init__.py
│       ├── extract.py
│       ├── transform.py
│       ├── database.py
│       └── load_data.py
│
├── sql/
├── tests/
│   └── test_transform.py
│
├── images/
│   └── tableau_dashboard.png
│
├── README.md
├── requirements.txt
├── docker-compose.yml
├── .gitignore
├── .env.example
└── LICENSE
```

## Future Improvements

- Expand historical player performance analysis.
- Implement incremental loading.
- Add more analytical Tableau visualizations.
- Introduce additional data quality and integration tests.
- Improve monitoring and error handling.

## Disclaimer

This project uses data from the Fantasy Premier League API. It is an independent educational portfolio project and is not affiliated with the Premier League or Fantasy Premier League.

## Author

**Vasilis Kaminakis**

[GitHub](https://github.com/vasiliskaminakis) | [Tableau Public](https://public.tableau.com/app/profile/vasilis.kaminakis)
