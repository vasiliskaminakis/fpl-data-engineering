import os
import logging

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

load_dotenv()

logger = logging.getLogger(__name__)


def get_database_engine() -> Engine:
    """
    Create and return a SQLAlchemy engine for PostgreSQL.
    """

    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    database = os.getenv("POSTGRES_DB")

    if not all([user, password, database]):
        raise ValueError(
            "Missing database credentials. Check your .env file."
        )

    connection_url = (
        f"postgresql+psycopg2://{user}:{password}"
        f"@{host}:{port}/{database}"
    )

    engine = create_engine(connection_url)

    return engine


def test_database_connection() -> None:
    """
    Test whether Python can connect to PostgreSQL.
    """

    engine = get_database_engine()

    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        version = result.scalar()

        logger.info("Successfully connected to PostgreSQL")
        print("Database connection successful!")
        print(version)

    engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_database_connection()