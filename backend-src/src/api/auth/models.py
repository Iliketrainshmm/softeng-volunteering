from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import ClassVar, Self

import jwt
from pydantic import AwareDatetime, BaseModel, ConfigDict, FutureDatetime


# todo! export this
class JWTToken(BaseModel):  # todo! rename generic
    ttl: ClassVar[timedelta] = timedelta(hours=24)

    username: str
    exp: FutureDatetime

    @classmethod
    def create_token(cls, username: str, issued_at: datetime | None = None) -> Self:
        """
        Helper method to create a JWT token
        :param username: Username of user
        :param issued_at: Time of issue, defaults to now
        :return: `JWTToken` model
        """
        return cls(username=username, exp=(issued_at or datetime.now(UTC)) + cls.ttl)

    def encode(self, key: str, algorithm: str = "HS256") -> str:
        """
        Encodes model into a JWT token
        :param key: Secret authentication key
        :param algorithm: Algorithm used for hashing
        :return: JWT token string
        """
        return jwt.encode(self.model_dump(), key, algorithm=algorithm)

    @classmethod
    def decode(
        cls, credentials: str | bytes, key: str, algorithms: Sequence[str] = ("HS256",)
    ) -> Self:
        """
        Decodes JWT token into a `JWTToken` model
        :param credentials: JWT token string
        :param key: Secret authentication key
        :param algorithms: Algorithms used for hashing
        :return: `JWTToken` model
        """
        return cls.model_validate(jwt.decode(credentials, key, algorithms=algorithms))


class UserRequest(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )
    username: str
    password: str


class UserResponse(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )
    id: int
    username: str
    created_at: AwareDatetime
    updated_at: AwareDatetime
