from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import ClassVar, Self

import jwt
from pydantic import AwareDatetime, BaseModel, ConfigDict, FutureDatetime

from src.db import Password, UserID, UserModel, UserUUID


class JWTToken(BaseModel):
    ttl: ClassVar[timedelta] = timedelta(hours=24)

    uuid: UserUUID
    exp: FutureDatetime

    @classmethod
    def create_token(cls, uuid: UserUUID, issued_at: datetime | None = None) -> Self:
        """Constructor to create a `JWTToken` from a JWT token"""
        return cls(uuid=uuid, exp=(issued_at or datetime.now(UTC)) + cls.ttl)

    def encode(self, key: str, algorithm: str = "HS256") -> str:
        """Encodes model into a JWT token"""
        payload = self.model_dump()
        payload["uuid"] = str(payload["uuid"])
        return jwt.encode(payload, key, algorithm=algorithm)

    @classmethod
    def decode(
        cls, credentials: str | bytes, key: str, algorithms: Sequence[str] = ("HS256",)
    ) -> Self:
        """Decodes JWT token into a `JWTToken` model"""
        return cls.model_validate(jwt.decode(credentials, key, algorithms=algorithms))


class User(BaseModel):
    id: UserID
    uuid: UserUUID
    username: str
    expires: FutureDatetime
    created_at: datetime
    updated_at: datetime

    @classmethod
    def new(cls, token: JWTToken, user_model: UserModel) -> Self:
        """Convenience method to create a new user"""
        if token.uuid != user_model.uuid:
            raise ValueError("Token UUID does not match user UUID")
        return cls(
            id=user_model.id,
            uuid=user_model.uuid,
            username=user_model.username,
            expires=token.exp,
            created_at=user_model.created_at,
            updated_at=user_model.updated_at,
        )


class UserRequest(BaseModel):
    model_config = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )
    username: str
    password: Password


class UserResponse(BaseModel):
    model_config = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )
    uuid: UserUUID
    username: str
    created_at: AwareDatetime
    updated_at: AwareDatetime
