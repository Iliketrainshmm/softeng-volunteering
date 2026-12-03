from collections.abc import AsyncGenerator, Callable, Coroutine
from functools import wraps
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

type DependsDB = Annotated[AsyncSession, Depends(get_db)]


class DBError(Exception):
    """Base database error"""


class DBIntegrityError(DBError):
    """Database integrity violation error"""


def create_engine(database_url: str) -> AsyncEngine:
    """Create an async SQLAlchemy engine, normalising the URL scheme."""
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return create_async_engine(database_url)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


def except_db_err[**P, R](
    func: Callable[P, Coroutine[None, None, R]],
) -> Callable[P, Coroutine[None, None, R]]:
    @wraps(func)
    async def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except IntegrityError as err:
            raise DBIntegrityError from err

    return _wrapper


async def get_db(request: Request) -> AsyncGenerator[AsyncSession]:
    async with request.app.state.session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
