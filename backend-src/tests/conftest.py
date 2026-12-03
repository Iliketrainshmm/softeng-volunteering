import subprocess
from collections.abc import AsyncGenerator
from pathlib import Path
from subprocess import CalledProcessError, TimeoutExpired

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from testcontainers.community.postgres import PostgresContainer

from src.config import ServerConfig, get_config
from src.db import get_db
from src.main import app

SCHEMA_PATH = Path(__file__).parents[1] / "sql" / "schema.sql"

TEST_CONFIG = ServerConfig(
    database_url="postgresql://test:test@localhost/test", jwt_secret_key="test-secret"
)


def pytest_configure() -> None:
    """Fail fast if the Docker daemon is not running"""

    try:
        subprocess.run(["docker", "info"], capture_output=True, timeout=10, check=True)
    except CalledProcessError, TimeoutExpired, FileNotFoundError:
        pytest.exit(
            "Docker daemon is not running. Start Docker and try again.", returncode=1
        )


@pytest.fixture(scope="session")
def postgres_url():
    """Spins up a disposable Postgres container for the test session"""
    with PostgresContainer("postgres:17") as pg:
        _, rest = pg.get_connection_url().split("://", 1)
        yield f"postgresql+psycopg://{rest}"


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def engine(postgres_url: str):
    """Creates an async engine and applies the schema once per session"""
    eng = create_async_engine(postgres_url)
    async with eng.begin() as conn:
        schema_sql = SCHEMA_PATH.read_text()
        await conn.execute(text(schema_sql))
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Creates a session factory bound to the test engine"""
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest_asyncio.fixture(autouse=True, loop_scope="session")
async def client(
    engine: AsyncEngine, session_factory: async_sessionmaker[AsyncSession]
) -> AsyncGenerator[AsyncClient]:
    """Creates an API client with a transactional DB session that rolls back after each
    test
    """
    conn = await engine.connect()
    txn = await conn.begin()
    session = AsyncSession(bind=conn, expire_on_commit=False)

    async def _override_get_db() -> AsyncGenerator[AsyncSession]:
        yield session

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_config] = lambda: TEST_CONFIG
    app.state.engine = engine
    app.state.session_factory = session_factory

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as test_client:
        yield test_client

    await session.close()
    await txn.rollback()
    await conn.close()
    app.dependency_overrides.clear()


@pytest_asyncio.fixture(loop_scope="session")
async def db(engine: AsyncEngine) -> AsyncGenerator[AsyncSession]:
    """Provides an AsyncSession inside a transaction that is rolled back after the
    test
    """
    conn = await engine.connect()
    txn = await conn.begin()
    session = AsyncSession(bind=conn, expire_on_commit=False)

    yield session

    await session.close()
    await txn.rollback()
    await conn.close()
