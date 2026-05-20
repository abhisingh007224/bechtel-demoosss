"""
file.py
-------
Python script to connect to and read data from a SQL database.
Supports: SQLite, PostgreSQL, MySQL (via environment variables)

Dependencies:
    pip install sqlalchemy psycopg2-binary pymysql python-dotenv
"""

import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# ─────────────────────────────────────────────
# Load environment variables from .env file
# ─────────────────────────────────────────────
load_dotenv()

# ─────────────────────────────────────────────
# Logging Configuration
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Database Configuration (from environment variables)
# ─────────────────────────────────────────────
DB_TYPE = os.getenv("DB_TYPE", "sqlite")        # sqlite | postgresql | mysql
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "sample.db")
DB_USER = os.getenv("DB_USER", "")
DB_PASS = os.getenv("DB_PASS", "")


def get_connection_string() -> str:
    """
    Builds and returns the database connection string
    based on the DB_TYPE environment variable.

    Returns:
        str: SQLAlchemy-compatible connection string.
    """
    if DB_TYPE == "sqlite":
        return f"sqlite:///{DB_NAME}"
    elif DB_TYPE == "postgresql":
        return f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    elif DB_TYPE == "mysql":
        return f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        raise ValueError(f"Unsupported DB_TYPE: {DB_TYPE}")


def get_engine():
    """
    Creates and returns a SQLAlchemy engine.

    Returns:
        Engine: SQLAlchemy engine object.
    """
    connection_string = get_connection_string()
    logger.info(f"Connecting to database: {DB_TYPE.upper()} -> {DB_NAME}")
    engine = create_engine(connection_string, echo=False)
    return engine


def read_table(table_name: str, limit: int = 100) -> list[dict]:
    """
    Reads rows from a specified table in the SQL database.

    Args:
        table_name (str): The name of the table to read from.
        limit (int): Maximum number of rows to fetch (default: 100).

    Returns:
        list[dict]: A list of rows as dictionaries.
    """
    engine = get_engine()
    rows = []

    try:
        with engine.connect() as connection:
            query = text(f"SELECT * FROM {table_name} LIMIT :limit")
            result = connection.execute(query, {"limit": limit})
            columns = result.keys()
            rows = [dict(zip(columns, row)) for row in result.fetchall()]
            logger.info(f"Successfully fetched {len(rows)} rows from '{table_name}'.")
    except SQLAlchemyError as e:
        logger.error(f"Database error while reading '{table_name}': {e}")
    finally:
        engine.dispose()

    return rows


def execute_query(query: str, params: dict = {}) -> list[dict]:
    """
    Executes a custom SQL SELECT query.

    Args:
        query (str): The SQL query string to execute.
        params (dict): Optional parameters for parameterized queries.

    Returns:
        list[dict]: A list of result rows as dictionaries.
    """
    engine = get_engine()
    rows = []

    try:
        with engine.connect() as connection:
            result = connection.execute(text(query), params)
            columns = result.keys()
            rows = [dict(zip(columns, row)) for row in result.fetchall()]
            logger.info(f"Query executed successfully. Rows returned: {len(rows)}")
    except SQLAlchemyError as e:
        logger.error(f"Failed to execute query: {e}")
    finally:
        engine.dispose()

    return rows


# ─────────────────────────────────────────────
# Main Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # Example 1: Read all rows from a table
    TABLE_NAME = os.getenv("DB_TABLE", "users")
    logger.info(f"Reading table: {TABLE_NAME}")
    data = read_table(TABLE_NAME, limit=10)

    if data:
        logger.info(f"Sample Data from '{TABLE_NAME}':")
        for row in data:
            print(row)
    else:
        logger.warning(f"No data found in table '{TABLE_NAME}'.")

    # Example 2: Run a custom query
    custom_query = "SELECT * FROM users WHERE id = :id"
    result = execute_query(custom_query, params={"id": 1})
    if result:
        print("Custom Query Result:", result)
