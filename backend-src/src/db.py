import os
import psycopg2

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/volunteering"
)

def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)

    try:
        yield conn
    finally:
        conn.close()