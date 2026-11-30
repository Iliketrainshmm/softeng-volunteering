from typing import Annotated

import bcrypt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth.models import JWTToken, UserRequest, UserResponse
from src.api.auth.schemas import CreateUser
from src.config import ServerConfig, get_config
from src.db import DBIntegrityError, create_user, get_db, get_user_from_username

router = APIRouter()
_bearer = HTTPBearer()


def _verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def _hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: UserRequest, db: Annotated[AsyncSession, Depends(get_db)]
) -> UserResponse:
    """
    Creates a new user
    :param body:
    :param db:
    :return:
    """
    hashed_password = _hash_password(body.password)  # do not access raw password
    try:
        user = await create_user(
            db, CreateUser(username=body.username, password=hashed_password)
        )
    except DBIntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Username already taken"
        )
    return UserResponse.model_validate(user)


@router.post("/login")
async def login(
    body: UserRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    config: Annotated[ServerConfig, Depends(get_config)],
) -> JSONResponse:
    """
    Get JWT session token
    :param body: `UserRequest` model with username and password
    :param db: Active database connection
    :param config: Server configuration
    :return: JWT session token via 'access_token'
    """
    user = await get_user_from_username(db, body.username)
    if not user or not _verify_password(body.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = JWTToken.create_token(user.username)
    return JSONResponse(
        content={
            "access_token": token.encode(config.jwt_secret_key),
            "token_type": "bearer",
            "user": UserResponse.model_validate(user).model_dump(mode="json"),
        },
        status_code=status.HTTP_200_OK,
    )


@router.get("/me")
async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials, Depends(_bearer)
    ],  # todo! make depends extractor
    db: Annotated[AsyncSession, Depends(get_db)],
    config: Annotated[ServerConfig, Depends(get_config)],
) -> UserResponse:
    """
    Get user information
    :param credentials: # todo! fill
    :param db:
    :param config:
    :return:
    """
    try:
        payload = JWTToken.decode(credentials.credentials, config.jwt_secret_key)
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except InvalidTokenError, ValidationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    if not (user := await get_user_from_username(db, payload.username)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return UserResponse.model_validate(user)
