from collections.abc import AsyncGenerator, Callable, Coroutine
from contextlib import asynccontextmanager
from functools import wraps

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.db.models import UserModel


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
    """Create an async session factory bound to the given engine."""
    return async_sessionmaker(engine, expire_on_commit=False)


def except_db_err[**P, R](
    func: Callable[P, Coroutine[None, None, R]],
) -> Callable[P, Coroutine[None, None, R]]:
    """Global exception handler for database operations"""

    @wraps(func)
    async def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except IntegrityError as err:
            raise DBIntegrityError from err
        except DBError:
            raise

    return _wrapper


@asynccontextmanager
async def get_db_contextmanager(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession]:
    """
    Gets db session from the factory. Use `get_db()` with `Depends()` for
    routes etc where `Depends()` can be used.
    """
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_db(
    request: Request,
) -> AsyncGenerator[AsyncSession]:
    """
    Gets db session via dependency injection.

    Note:
        Use this with db: ... = Depends(get_db)
        Otherwise `get_db_contextmanager`
    """
    async with request.app.state.session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@except_db_err
async def get_user_from_username(db: AsyncSession, username: str):
    """
    Gets row from `users` table by unique username
    :param db: Active database session
    :param username: Username of user
    :return: `User` model if found, `None` otherwise
    """
    from src.api.auth.schemas import User

    result = await db.execute(
        select(UserModel).where(UserModel.username == username)
    )
    user = result.scalars().first()
    return User.model_validate(user) if user else None


@except_db_err
async def create_user(db: AsyncSession, user):
    """
    Creates new user in the `users` table
    :param db: Active database session
    :param user: `CreateUser` model
    :return: Created `User` model
    """
    from src.api.auth.schemas import User

    db_user = UserModel(username=user.username, password=user.password)
    db.add(db_user)
    await db.flush()
    await db.refresh(db_user)
    return User.model_validate(db_user)
