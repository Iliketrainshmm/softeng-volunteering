from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from typing import ClassVar, Self

import jwt
from asyncpg import Record
from pydantic import AwareDatetime, BaseModel, ConfigDict, FutureDatetime


class DbModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )

    @classmethod
    def from_db(cls, record: Record) -> Self:
        """
        Deserialise database row into model
        :param record: PG row
        :return: Model instance
        """
        return cls.model_validate(dict(record))


class CreateDbModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="forbid", frozen=True, from_attributes=True, populate_by_name=True
    )