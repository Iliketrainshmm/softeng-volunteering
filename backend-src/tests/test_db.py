import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth.auth import (
    create_user,
    get_user_from_username,
    get_user_from_uuid,
    hash_password,
)
from src.db import DBIntegrityError, Password, UserUUID

TEST_USERNAME: str = "rem"
TEST_PASSWORD: Password = Password("password123")


async def test_create_user(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    user = await create_user(db, TEST_USERNAME, hashed)

    assert user.id is not None
    assert user.username == TEST_USERNAME
    assert user.uuid is not None


async def test_create_user_duplicate_username(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    await create_user(db, TEST_USERNAME, hashed)

    with pytest.raises(DBIntegrityError):
        await create_user(db, TEST_USERNAME, hashed)


async def test_get_user_from_username_found(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    await create_user(db, TEST_USERNAME, hashed)

    result = await get_user_from_username(db, TEST_USERNAME)
    assert result is not None
    assert result.username == TEST_USERNAME


async def test_get_user_from_username_not_found(db: AsyncSession):
    result = await get_user_from_username(db, "nonexistent")
    assert result is None


async def test_get_user_from_uuid_found(db: AsyncSession):
    hashed = hash_password(TEST_PASSWORD)
    user = await create_user(db, TEST_USERNAME, hashed)

    result = await get_user_from_uuid(db, user.uuid)
    assert result is not None
    assert result.username == TEST_USERNAME
    assert result.id == user.id


async def test_get_user_from_uuid_not_found(db: AsyncSession):
    result = await get_user_from_uuid(db, UserUUID(uuid.uuid4()))
    assert result is None


async def _make_user(db: AsyncSession, username: str = TEST_USERNAME):
    hashed = hash_password(TEST_PASSWORD)
    return await create_user(db, username, hashed)
