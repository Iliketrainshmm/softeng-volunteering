from typing import Annotated

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth.schemas import JWTToken, User
from src.config import DependsConfig
from src.db import (
    DependsDB,
    HashedPassword,
    Password,
    UserModel,
    UserUUID,
    except_db_err,
)

_bearer = HTTPBearer()

type DependsUser = Annotated[User, Depends(get_user)]
type DependsToken = Annotated[JWTToken, Depends(get_jwt)]


def verify_password(plain_password: Password, hashed_password: HashedPassword) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def hash_password(plain_password: Password) -> HashedPassword:
    return HashedPassword(
        bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()
    )


def get_jwt(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
    config: DependsConfig,
) -> JWTToken:
    """Extractor to get JWT token from request.
    :raises HTTPException: Unauthorized if expired/invalid.
    """
    try:
        return JWTToken.decode(credentials.credentials, config.jwt_secret_key)
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        ) from None
    except InvalidTokenError, ValidationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        ) from None


@except_db_err
async def get_user(db: DependsDB, token: DependsToken) -> User:
    """Extractor to get current user.
    :raises HTTPException: Unauthorized if not found.
    """
    if not (user_model := await get_user_from_uuid(db, token.uuid)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return User.new(token, user_model)


@except_db_err
async def get_user_from_uuid(db: AsyncSession, user_uuid: UserUUID) -> UserModel | None:
    return (
        (await db.execute(select(UserModel).where(UserModel.uuid == user_uuid)))
        .scalars()
        .first()
    )


@except_db_err
async def get_user_from_username(db: AsyncSession, username: str) -> UserModel | None:
    return (
        (await db.execute(select(UserModel).where(UserModel.username == username)))
        .scalars()
        .first()
    )


@except_db_err
async def create_user(
    db: AsyncSession, username: str, password: HashedPassword
) -> UserModel:
    db_user = UserModel(username=username, password=password)
    db.add(db_user)
    await db.flush()
    await db.refresh(db_user)
    return db_user
