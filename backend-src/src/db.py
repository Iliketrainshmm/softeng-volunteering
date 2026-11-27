from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

import asyncpg
from asyncpg import Connection
from fastapi import Depends

from src.config import ServerConfig, get_config
from src.models import CreateUser, User


@asynccontextmanager
async def get_db_contextmanager(
    config: ServerConfig,
) -> AsyncGenerator[Connection]:
    """
    Gets db connection. Use `get_db()` with `Depends()` for routes etc where
    `Depends()` can be used

    Note:
        This is an async context manager so use
        ```python
            async with get_db_contextmanager(config) as db:
             ...
        ```
        to use the connection
    """
    conn = await asyncpg.connect(config.database_url)
    try:
        yield conn
    finally:
        await conn.close()


async def get_db(
    config: Annotated[ServerConfig, Depends(get_config)],
) -> AsyncGenerator[Connection]:
    """
    Gets db connection via dependency injection

    Note:
        Use this with db: ... = Depends(get_db)
        Otherwise `get_db_contextmanager`
    """
    conn = await asyncpg.connect(config.database_url)
    try:
        yield conn
    finally:
        await conn.close()


async def get_user_from_username(db: Connection, username: str) -> User | None:
    """
    Gets row from `users` table by unique username
    :param db: Active database connection
    :param username: Username of user
    :return: `User` model
    """
    row = await db.fetchrow(
        "SELECT id, username, password, created_at, updated_at FROM users WHERE username = $1",
        username,
    )

    return User.model_validate(row) if row else None


async def create_user(db: Connection, user: CreateUser) -> User:
    """
    Creates new user in the `users` table
    :param db: Active database connection
    :param user: `CreateUser` model
    :return: `User` model
    """
    row = await db.fetchrow(
        "INSERT INTO users (username, password) VALUES ($1, $2) RETURNING id, username, password, created_at, updated_at",
        user.username,
        user.password,
    )
    return User.model_validate(row)
