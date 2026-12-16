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
     Apache Airflow
           |
           v
      Tableau Public
```

## Technology Stack

- Python — data extraction and transformation
- PostgreSQL — relational database and analytics warehouse
- Apache Airflow — workflow orchestration
- SQL — data modelling and analytics
- Docker — containerized infrastructure
- Tableau Public — interactive data visualization
- Git and GitHub — version control

## Pipeline Features

- Extracts player, team, position and fixture data from the FPL API.
- Stores timestamped raw JSON responses.
- Transforms API data into structured datasets using Pandas.
- Loads staging tables into PostgreSQL.
- Uses primary and foreign key constraints for data integrity.
- Maintains analytical dimensions and fact tables.
- Captures player performance snapshots.
- Orchestrates the workflow through an Airflow DAG.

## Tableau Dashboard

Explore the interactive dashboard:

[FPL Analytics — Player Performance Dashboard](https://public.tableau.com/app/profile/vasilis.kaminakis/viz/FPLAnalyticsPlayerPerformanceDashboard/FPLANALYTICSPLAYERPERFORMANCE)

The dashboard includes:
- Top 10 players by total points.
- Top 10 players by points per million.
- Player position filtering.
- Key performance indicators.

## Project Structure

```text
fpl-data-engineering/
│
├── dags/
│   └── fpl_pipeline_dag.py
│
├── src/
│   └── fpl_pipeline/
│       ├── extract.py
│       ├── transform.py
│       ├── database.py
│       └── load_data.py
│
├── sql/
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

## Dashboard Preview

![FPL Analytics Dashboard](images/tableau_dashboard.png)

## Future Improvements

- Add automated data quality tests.
- Expand historical player performance analysis.
- Implement incremental loading.
- Add more analytical Tableau visualizations.
- Introduce CI/CD workflows.

## Disclaimer

This project uses data from the Fantasy Premier League API. It is an independent educational portfolio project and is not affiliated with the Premier League or Fantasy Premier League.

## Author

**Vasilis Kaminakis**

[GitHub](https://github.com/vasiliskaminakis) | [Tableau Public](https://public.tableau.com/app/profile/vasilis.kaminakis)
