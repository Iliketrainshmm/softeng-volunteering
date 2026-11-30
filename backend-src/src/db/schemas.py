from typing import ClassVar

from pydantic import BaseModel, ConfigDict


# todo! probably not needed
class DbModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="ignore", frozen=True, from_attributes=True, populate_by_name=True
    )


class CreateDbModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="forbid", frozen=True, from_attributes=True, populate_by_name=True
    )
