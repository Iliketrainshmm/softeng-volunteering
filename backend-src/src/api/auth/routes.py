from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from src.api.auth.auth import (
    DependsUser,
    create_user,
    get_user_from_username,
    hash_password,
    verify_password,
)
from src.api.auth.schemas import JWTToken, UserRequest, UserResponse
from src.config import DependsConfig
from src.db.core import DependsDB

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: UserRequest, db: DependsDB) -> UserResponse:
    hashed_password = hash_password(body.password)  # do not access raw password
    user = await create_user(db, body.username, hashed_password)
    return UserResponse.model_validate(user)


@router.post("/login")
async def login(
    body: UserRequest, db: DependsDB, config: DependsConfig
) -> JSONResponse:
    user = await get_user_from_username(db, body.username)
    if not user or not verify_password(body.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = JWTToken.create_token(user.uuid)
    return JSONResponse(
        content={
            "access_token": token.encode(config.jwt_secret_key),
            "token_type": "bearer",
            "user": UserResponse.model_validate(user).model_dump(mode="json"),
        },
        status_code=status.HTTP_200_OK,
    )


@router.get("/me")
async def get_current_user(user: DependsUser) -> UserResponse:
    return UserResponse.model_validate(user)
