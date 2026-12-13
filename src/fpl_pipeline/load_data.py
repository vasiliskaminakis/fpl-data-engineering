
import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.fpl_pipeline.database import get_database_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def load_csv_to_postgres(
    filename: str,
    table_name: str,
    connection: Connection,
    parse_dates: list[str] | None = None,
) -> None:
    """Append a processed CSV file to an existing PostgreSQL table."""

    file_path = PROCESSED_DIR / filename

    logger.info("Loading %s into %s", filename, table_name)

    df = pd.read_csv(file_path, parse_dates=parse_dates)

    df.to_sql(
        name=table_name,
        con=connection,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=500,
    )

    logger.info("Loaded %s rows into %s", len(df), table_name)


def run_data_load() -> None:
    engine = get_database_engine()

    try:
        with engine.begin() as connection:
            # Clear all staging tables together.
            # This preserves their existing primary and foreign keys.
            connection.execute(
                text("""
                    TRUNCATE TABLE
                        stg_players,
                        stg_fixtures,
                        stg_teams,
                        stg_positions
                """)
            )

            # Load parent tables before dependent tables.
            load_csv_to_postgres(
                "stg_teams.csv",
                "stg_teams",
                connection,
            )

            load_csv_to_postgres(
                "stg_positions.csv",
                "stg_positions",
                connection,
            )

            load_csv_to_postgres(
                "stg_players.csv",
                "stg_players",
                connection,
                parse_dates=["birth_date"],
            )

            load_csv_to_postgres(
                "stg_fixtures.csv",
                "stg_fixtures",
                connection,
                parse_dates=["kickoff_time"],
            )

        logger.info("All staging tables loaded successfully.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    run_data_load()
