from collections.abc import AsyncGenerator, Callable, Coroutine
from contextlib import asynccontextmanager
from functools import wraps

import asyncpg
from asyncpg import Connection, Pool
from fastapi import Request

from src.api.auth.schemas import CreateUser, User


class DBError(Exception):
    """Base database error"""


class DBUniqueError(DBError):
    """Database uniqueness violation error"""


def except_db_err[**P, R](
    func: Callable[P, Coroutine[None, None, R]],
) -> Callable[P, Coroutine[None, None, R]]:
    """Global exception handler for database operations"""

    @wraps(func)
    async def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except asyncpg.UniqueViolationError as err:
            raise DBUniqueError from err
        except DBError:
            raise

    return _wrapper


@asynccontextmanager
async def get_db_contextmanager(
    pool: Pool,
) -> AsyncGenerator[Connection]:
    """
    Gets db connection from the pool. Use `get_db()` with `Depends()` for
    routes etc where `Depends()` can be used.

    Note:
        This is an async context manager so use
        ```python
            async with get_db_contextmanager(pool) as db:
             ...
        ```
        to use the connection
    """
    async with pool.acquire() as conn:
        yield conn


async def get_db(
    request: Request,
) -> AsyncGenerator[Connection]:
    """
    Gets db connection via dependency injection.

    Note:
        Use this with db: ... = Depends(get_db)
        Otherwise `get_db_contextmanager`
    """
    async with request.app.state.pool.acquire() as conn:
        yield conn


@except_db_err
async def get_user_from_username(db: Connection, username: str) -> User | None:
    """
    Gets row from `users` table by unique username
    :param db: Active database connection
    :param username: Username of user
    :return: `User` model if found, `None` otherwise
    """
    row = await db.fetchrow(
        "SELECT id, username, password, created_at, updated_at FROM users WHERE username = $1",
        username,
    )

    return User.from_db(row) if row else None


@except_db_err
async def create_user(db: Connection, user: CreateUser) -> User:
    """
    Creates new user in the `users` table
    :param db: Active database connection
    :param user: `CreateUser` model
    :return: Created `User` model
    """
    row = await db.fetchrow(
        "INSERT INTO users (username, password) VALUES ($1, $2) RETURNING id, username, password, created_at, updated_at",
        user.username,
        user.password,
    )
    if not row:
        raise DBError("Failed to create user")

    return User.from_db(row)
