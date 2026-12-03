"""Helper script to create database from schema"""

import os
from pathlib import Path

import psycopg


def init_db() -> None:
    """helper method to initialise the database"""
    schema_sql = (Path(__file__).parent / "sql" / "schema.sql").read_bytes()

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute(schema_sql)
        print("Schema applied")


if __name__ == "__main__":
    init_db()
