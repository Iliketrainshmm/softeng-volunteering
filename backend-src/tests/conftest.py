from collections.abc import AsyncGenerator
from pathlib import Path

import asyncpg
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from testcontainers.postgres import PostgresContainer

from src.config import ServerConfig, get_config
from src.db import get_db
from src.main import app

SCHEMA_PATH = Path(__file__).parents[1] / "sql" / "schema.sql"

TEST_CONFIG = ServerConfig(
    database_url="postgresql://test:test@localhost/test", jwt_secret_key="test-secret"
)


@pytest.fixture(scope="session")
def postgres_url():
    """Spins up a disposable Postgres container for the test session."""
    with PostgresContainer("postgres:17") as pg:
        # testcontainers returns "postgresql+psycopg2://..." — asyncpg needs plain "postgresql://"
        _, rest = pg.get_connection_url().split("://", 1)
        yield f"postgresql://{rest}"


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def pool(postgres_url: str):
    """Creates a connection pool and applies the schema once per session."""
    pool = await asyncpg.create_pool(postgres_url)
    async with pool.acquire() as conn:
        await conn.execute(SCHEMA_PATH.read_text())
    yield pool
    await pool.close()


@pytest_asyncio.fixture(autouse=True, loop_scope="session")
async def client(pool: asyncpg.Pool) -> AsyncGenerator[AsyncClient]:
    """Creates an API client with a transactional DB connection that rolls back after each test."""
    db = await pool.acquire()
    transaction = db.transaction()
    await transaction.start()

    async def _override_get_db() -> AsyncGenerator:
        yield db

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_config] = lambda: TEST_CONFIG
    app.state.pool = pool

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as test_client:
        yield test_client

    await transaction.rollback()
    await pool.release(db)
    app.dependency_overrides.clear()
