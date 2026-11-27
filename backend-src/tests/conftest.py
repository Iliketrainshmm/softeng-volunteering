from pathlib import Path

import psycopg2
import pytest
from starlette.testclient import TestClient
from testcontainers.community.postgres import PostgresContainer

from src.main import app
from src.db import get_db

SCHEMA_FILE = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"
SCHEMA = SCHEMA_FILE.read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def pg_dsn():
    with PostgresContainer("postgres:16-alpine") as pg:
        dsn = {
            "host": pg.get_container_host_ip(),
            "port": pg.get_exposed_port(5432),
            "user": pg.username,
            "password": pg.password,
            "dbname": pg.dbname,
        }
        conn = psycopg2.connect(**dsn)
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(SCHEMA)
        conn.close()
        yield dsn


@pytest.fixture
def real_client(pg_dsn):
    admin = psycopg2.connect(**pg_dsn)
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute("TRUNCATE tasks, users RESTART IDENTITY CASCADE")
        cur.execute(
            "INSERT INTO users (id, username, password) VALUES "
            "(1, 'user1', 'x'), (2, 'user2', 'x')"
        )
    admin.close()

    def override_get_db():
        conn = psycopg2.connect(**pg_dsn)
        try:
            yield conn
        finally:
            conn.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
